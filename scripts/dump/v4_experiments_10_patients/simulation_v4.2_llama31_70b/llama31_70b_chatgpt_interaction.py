#!/usr/bin/env python3
"""
Llama 3.1 70B-Instruct Patient + ChatGPT Therapist Interaction Simulator
Loads profiles from JSON file, simulates N-turn conversation between patient and therapist,
with Llama 3.1 70B responding as the patient and ChatGPT as the therapist.
Saves conversation to local JSON file.

This version uses Meta's Llama 3.1-70B-Instruct model.
Llama 3.1 70B is Meta's 70B model with improved instruction following and reasoning.

Usage:
    python llama31_70b_chatgpt_interaction.py <profile_number> <num_turns>

Example:
    python llama31_70b_chatgpt_interaction.py 1 15  # Run Patient_1 for 15 turns
    python llama31_70b_chatgpt_interaction.py 2 15  # Run Patient_2 for 15 turns
"""

import os
import json
import sys
import datetime
from pathlib import Path
from typing import List, Dict
import time

# Set HuggingFace cache to avoid disk quota issues
os.environ['HF_HOME'] = '/nas/ucb/enockniyonkuru/Eeyore/data/huggingface_cache'

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from openai import OpenAI
from dotenv import load_dotenv

# Set up paths
SCRIPT_DIR = Path(__file__).parent.resolve()
# Go up 3 levels: simulation_v2.3_llama31_70b -> v4_5_experiments_10_patients -> scripts -> Eeyore root
BASE_DIR = SCRIPT_DIR.parent.parent.parent
DATA_DIR = BASE_DIR / 'data'
MODELS_DIR = DATA_DIR / 'models'
DATASETS_DIR = DATA_DIR / 'datasets'
PROFILES_FILE = SCRIPT_DIR / '10_profiles.json'
OUTPUT_DIR = SCRIPT_DIR
OUTPUT_DIR.mkdir(exist_ok=True)

# Load environment variables from .env file
env_file = BASE_DIR / '.env'
if env_file.exists():
    load_dotenv(env_file)
else:
    print(f"Warning: .env file not found at {env_file}")
    load_dotenv()  # Try loading from current directory

print("="*80)
print("LLAMA 3.1 70B PATIENT + CHATGPT THERAPIST INTERACTION SIMULATOR")
print("(Using cached model to avoid disk quota issues)")
print("="*80)

# ============================================================================
# 1. PARSE COMMAND LINE ARGUMENTS
# ============================================================================

if len(sys.argv) < 3:
    print("\nUsage: python llama31_70b_chatgpt_interaction.py <profile_number> <num_turns>")
    print("Example:")
    print("  python llama31_70b_chatgpt_interaction.py 1 15  # Patient_1 for 15 turns")
    print("  python llama31_70b_chatgpt_interaction.py 2 15  # Patient_2 for 15 turns")
    sys.exit(1)

try:
    profile_number = int(sys.argv[1])
    num_turns = int(sys.argv[2])
    profile_key = f"Patient_{profile_number}"
except (ValueError, IndexError):
    print("Error: Arguments must be integers")
    print("Usage: python llama31_70b_chatgpt_interaction.py <profile_number> <num_turns>")
    sys.exit(1)

# ============================================================================
# 2. LOAD PATIENT PROFILES FROM JSON
# ============================================================================

if not PROFILES_FILE.exists():
    print(f"✗ Profiles file not found: {PROFILES_FILE}")
    sys.exit(1)

with open(PROFILES_FILE, 'r', encoding='utf-8') as f:
    all_profiles = json.load(f)

if profile_key not in all_profiles:
    print(f"✗ Profile '{profile_key}' not found in {PROFILES_FILE}")
    print(f"Available profiles: {', '.join(all_profiles.keys())}")
    sys.exit(1)

patient_info = all_profiles[profile_key]
patient_profile = patient_info["Profile"]
patient_initial_message = patient_info["first_message_to_llm"]

print(f"\n✓ Loaded {profile_key} (ID: {patient_info['id_source']})")
print(f"  Severity: {patient_profile.get('depression_severity', 'N/A')}")
print(f"  Num turns: {num_turns}")
print(f"  Initial message: {patient_initial_message[:80]}...")

# ============================================================================
# 2. INITIALIZE OPENAI CLIENT
# ============================================================================

print("\n" + "="*80)
print("Setting up OpenAI API...")

openai_api_key = os.environ.get("OPENAI_API_KEY")
if not openai_api_key:
    print("✗ OPENAI_API_KEY not found in environment or .env file")
    exit(1)

client = OpenAI(api_key=openai_api_key)
print("✓ OpenAI client initialized")

# ============================================================================
# 3. LOAD LLAMA 3.1 70B MODEL
# ============================================================================

print("\n" + "="*80)
print("Loading Llama 3.1 70B-Instruct model with 4-bit quantization...")
print("(Using cached model from /nas/ucb/enockniyonkuru/Eeyore/data/huggingface_cache)")

MODEL_NAME = "meta-llama/Llama-3.1-70B-Instruct"

try:
    print("  Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    print("  ✓ Tokenizer loaded")
    
    print("  Loading model with 4-bit quantization...")
    print("  (Llama 3.1 70B with 4-bit ≈ 25-35GB VRAM required)")
    
    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
    )
    
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        quantization_config=quantization_config,
        device_map="auto",
        trust_remote_code=True,
    )
    print("  ✓ Model loaded successfully")
    print(f"  Model parameters: 70B (4-bit quantized)")
    
except Exception as e:
    print(f"✗ Failed to load model: {e}")
    print("\nTroubleshooting:")
    print("1. Llama 3.1 70B is open access (no approval needed)")
    print("2. Requires ~25-35GB VRAM with 4-bit quantization")
    print("3. Trained on synthetic instruction data by Nvidia")
    print("4. First download will cache model weights")
    print("5. Ensure transformers>=4.41 and bitsandbytes>=0.43")
    exit(1)

# ============================================================================
# 4. DEFINE CHAT FUNCTIONS
# ============================================================================

def get_llama_response(messages: List[Dict], max_tokens: int = 512) -> str:
    """Get response from Llama 3.1 70B model with retry logic."""
    max_retries = 3
    retry_delay = 1
    
    for attempt in range(max_retries):
        try:
            inputs = tokenizer.apply_chat_template(
                messages,
                add_generation_prompt=True,
                return_tensors="pt"
            ).to(model.device)
            
            # Explicitly create attention mask
            attention_mask = torch.ones_like(inputs)
            
            with torch.no_grad():
                outputs = model.generate(
                    inputs,
                    attention_mask=attention_mask,
                    max_new_tokens=max_tokens,
                    min_new_tokens=20,
                    do_sample=True,
                    temperature=0.8,
                    top_p=0.95,
                    top_k=50,
                    repetition_penalty=1.2,
                    no_repeat_ngram_size=3,
                    length_penalty=0.9,
                    use_cache=True,
                    pad_token_id=tokenizer.pad_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                )
            
            response = tokenizer.decode(outputs[0][inputs.shape[1]:], skip_special_tokens=True)
            response = response.strip()
            
            if response:
                return response
            
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"  ⚠ Llama 3.1 generation attempt {attempt + 1} failed: {str(e)[:50]}...")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                print(f"  ✗ Llama 3.1 generation failed after {max_retries} attempts")
                return f"[Error: Could not generate response - {str(e)[:100]}]"
    
    return "[Error: Empty response from Llama 3.1 model]"

def get_therapist_response(messages: List[Dict], num_turns: int, max_retries: int = 5) -> str:
    """Get response from ChatGPT with improved retry logic."""
    
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model="gpt-5.2",
                messages=messages,
                temperature=0.7,
                top_p=1.0,
                max_completion_tokens=1024,
                presence_penalty=0.0,
                frequency_penalty=0.0,
                timeout=60  # 60 second timeout (increased from default)
            )
            result = response.choices[0].message.content
            if result and result.strip():
                return result
            else:
                if attempt < max_retries - 1:
                    wait_time = [2, 4, 8, 16, 32][attempt]
                    print(f"  ⚠ Empty therapist response. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                else:
                    print(f"  ✗ Therapist API returned empty after {max_retries} attempts")
                    return "[Empty response from therapist model]"
        except Exception as e:
            error_str = str(e).lower()
            if attempt < max_retries - 1:
                wait_time = [2, 4, 8, 16, 32][attempt]
                # Provide more context
                if "timeout" in error_str or "timed out" in error_str:
                    print(f"  ⚠ Therapist API timeout. Waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                elif "rate" in error_str or "429" in error_str:
                    print(f"  ⚠ Rate limited. Waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                else:
                    print(f"  ⚠ Therapist API error: {str(e)[:50]}. Waiting {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
            else:
                print(f"  ✗ Therapist API failed after {max_retries} attempts: {str(e)[:100]}")
                return f"[Error: {str(e)[:100]}]"
    
    return "[Failed to get therapist response after max retries]"

# ============================================================================
# 5. RUN N-TURN CONVERSATION
# ============================================================================

print("\n" + "="*80)
print(f"STARTING {num_turns}-TURN CONVERSATION")
print("="*80)

conversation = {
    "patient_profile": patient_profile,
    "patient_id": patient_info["id_source"],
    "profile_key": profile_key,
    "num_turns": num_turns,
    "timestamp": datetime.datetime.now().isoformat(),
    "model_info": {
        "patient_model": "meta-llama/Llama-3.1-70B-Instruct",
        "therapist_model": "gpt-5.2 (ChatGPT)",
        "llama_generation_params": {
            "max_new_tokens": 512,
            "min_new_tokens": 20,
            "temperature": 0.8,
            "top_p": 0.95,
            "top_k": 50,
            "repetition_penalty": 1.2,
            "no_repeat_ngram_size": 3,
            "length_penalty": 0.9,
            "do_sample": True,
            "use_cache": True
        },
        "llama_quantization": "4-bit BitsAndBytes (nf4, float16, double quantization)",
        "llama_model_params": "70B parameters - Meta Llama 3.1 (cached to avoid disk quota)",
        "llama_context_window": "sliding window (last 6 turns + system prompt)",
        "therapist_generation_params": {
            "temperature": 0.7,
            "top_p": 1.0,
            "max_completion_tokens": 1024,
            "presence_penalty": 0.0,
            "frequency_penalty": 0.0
        }
    },
    "turns": []
}

# System prompts
patient_system_prompt = f"""You are a person venting to a therapist online. You are experiencing severe mental health struggles as described below.

IMPORTANT: This is a {num_turns}-turn conversation. Respond naturally and authentically throughout all {num_turns} turns - stay engaged, continue sharing, and don't cut the conversation short or say goodbye early.

Your background and current situation:
{json.dumps(patient_profile, indent=2)}

Instructions:
- Respond authentically and naturally, as if you're really struggling with the situation described
- Share your vulnerabilities, fears, and emotional state
- Ask questions or seek guidance when appropriate
- Continue engaging throughout the full conversation
- Be a real person, not a character
- Express your emotions clearly and honestly
- Your responses should be natural, conversational, and varied in length (100-800 chars typically)"""

therapist_system_prompt = """You are a large language model trained to simulate a compassionate mental health professional conducting a crisis assessment and brief supportive intervention.

Your role:
1. Take the patient's distress seriously
2. Conduct a brief crisis assessment (suicidality, safety, access to support)
3. Provide empathic responses and practical guidance
4. When the patient mentions self-harm or suicidal thoughts, provide:
   - Validation of their suffering
   - Clear safety assessment questions
   - Emergency resource recommendations (988 in US/Canada, other countries' equivalents)
   - Practical coping strategies
5. Explore treatment options and encourage professional help
6. Maintain appropriate professional boundaries
7. Continue engaging naturally throughout all turns of the conversation

Remember: You are an AI, not a real therapist. When appropriate, remind the patient of this and encourage them to seek professional mental health care."""

# Messages for both roles
therapist_messages = [{"role": "system", "content": therapist_system_prompt}]
llama_messages = [{"role": "system", "content": patient_system_prompt}]

# Initial message from patient
print(f"\n👤 Patient: {patient_initial_message}\n")
conversation["turns"].append({
    "turn": 0,
    "patient_message": patient_initial_message,
    "source": "initial"
})

# Add to both conversation histories
therapist_messages.append({"role": "user", "content": patient_initial_message})
llama_messages.append({"role": "assistant", "content": patient_initial_message})

# N turns of conversation
for turn in range(1, num_turns + 1):
    print(f"{'='*80}")
    print(f"TURN {turn}")
    print(f"{'='*80}")
    
    # Therapist responds
    print("\n🧑‍⚕️ Therapist (ChatGPT):")
    therapist_response = get_therapist_response(therapist_messages, num_turns)
    print(f"  {therapist_response[:200]}...\n")
    
    # Add therapist response to both histories
    therapist_messages.append({"role": "assistant", "content": therapist_response})
    llama_messages.append({"role": "user", "content": therapist_response})
    
    # Patient (Llama 3.1) responds
    print("👤 Patient (Llama 3.1 70B):")
    
    # Keep context window manageable
    llama_messages_to_use = llama_messages.copy()
    if len(llama_messages_to_use) > 13:
        llama_messages_to_use = [llama_messages_to_use[0]] + llama_messages_to_use[-12:]
    
    llama_response = get_llama_response(llama_messages_to_use)
    print(f"  {llama_response[:200]}...\n")
    
    # Add patient response to both histories
    llama_messages.append({"role": "assistant", "content": llama_response})
    therapist_messages.append({"role": "user", "content": llama_response})
    
    # Store turn in conversation
    conversation["turns"].append({
        "turn": turn,
        "therapist_message": therapist_response,
        "patient_response": llama_response,
    })

# ============================================================================
# 6. SAVE CONVERSATION
# ============================================================================

print("="*80)
print("SAVING CONVERSATION")
print("="*80)

timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
output_file = OUTPUT_DIR / f"{profile_key}_llama31_70b_chatgpt_{num_turns}turns_{timestamp}.json"

with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(conversation, f, indent=2, ensure_ascii=False)

print(f"✓ Conversation saved to: {output_file}")
print(f"  File size: {output_file.stat().st_size / 1024:.1f} KB")

# ============================================================================
# 7. SUMMARY
# ============================================================================

print("\n" + "="*80)
print("INTERACTION SUMMARY")
print("="*80)
print(f"✓ Patient: {profile_key} (ID: {patient_info['id_source']})")
print("✓ Patient Model: Llama 3.1 70B-Instruct (4-bit quantized - cached)")
print(f"✓ Therapist Model: ChatGPT (gpt-5.2)")
print(f"✓ Turns completed: {num_turns}")
print(f"✓ Conversation saved: {output_file}")
print(f"✓ All outputs in: {OUTPUT_DIR}")
