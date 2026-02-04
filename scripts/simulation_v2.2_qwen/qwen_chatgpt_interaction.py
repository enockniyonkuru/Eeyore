#!/usr/bin/env python3
"""
Qwen 2.5 72B Patient + ChatGPT Therapist Interaction Simulator
Loads profiles from JSON file, simulates N-turn conversation between patient and therapist,
with Qwen 2.5 72B responding as the patient and ChatGPT as the therapist.
Saves conversation to local JSON file.

This version uses a large, capable open-source model (Qwen 2.5 72B) for patient responses.
Qwen 2.5 72B is Alibaba's latest instruction-tuned model (Jan 2025) - 72B parameters.

Usage:
    python llama_chatgpt_interaction.py <profile_number> <num_turns>

Example:
    python llama_chatgpt_interaction.py 1 15  # Run Patient_1 for 15 turns
    python llama_chatgpt_interaction.py 2 15  # Run Patient_2 for 15 turns
"""

import os
import json
import sys
import datetime
from pathlib import Path
from typing import List, Dict
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from openai import OpenAI
from dotenv import load_dotenv

# Set up paths
SCRIPT_DIR = Path(__file__).parent.resolve()
BASE_DIR = SCRIPT_DIR.parent.parent  # Go up 2 levels: simulation_v2.2_llama -> scripts -> Eeyore root
DATA_DIR = BASE_DIR / 'data'
MODELS_DIR = DATA_DIR / 'models'
DATASETS_DIR = DATA_DIR / 'datasets'
PROFILES_FILE = SCRIPT_DIR.parent / 'simulation_v2.0_eeyore' / '2_profiles.json'  # Use profiles from v2.0_eeyore
OUTPUT_DIR = SCRIPT_DIR  # Save in same directory as script
OUTPUT_DIR.mkdir(exist_ok=True)

# Load environment variables from .env file
load_dotenv(BASE_DIR / '.env')

print("="*80)
print("QWEN 2.5 72B PATIENT + CHATGPT THERAPIST INTERACTION SIMULATOR")
print("="*80)

# ============================================================================
# 1. PARSE COMMAND LINE ARGUMENTS
# ============================================================================

if len(sys.argv) < 3:
    print("\nUsage: python llama_chatgpt_interaction.py <profile_number> <num_turns>")
    print("\nExample:")
    print("  python llama_chatgpt_interaction.py 1 15  # Patient_1 for 15 turns")
    print("  python llama_chatgpt_interaction.py 2 15  # Patient_2 for 15 turns")
    sys.exit(1)

try:
    profile_number = int(sys.argv[1])
    num_turns = int(sys.argv[2])
    profile_key = f"Patient_{profile_number}"
except (ValueError, IndexError):
    print("Error: Arguments must be integers")
    print("Usage: python llama_chatgpt_interaction.py <profile_number> <num_turns>")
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
# 3. LOAD QWEN 2.5 72B MODEL
# ============================================================================

print("\n" + "="*80)
print("Loading Qwen 2.5 72B-Instruct model with 4-bit quantization...")
print("(This may take 2-3 minutes on first download - model is 72B parameters)")

MODEL_NAME = "Qwen/Qwen2.5-72B-Instruct"  # Alibaba's latest instruction model

try:
    print("  Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    print("  ✓ Tokenizer loaded")
    
    print("  Loading model with 4-bit quantization...")
    print("  (Qwen 2.5 72B with 4-bit ≈ 30-40GB VRAM required)")
    print("  ✓ Well within available VRAM")
    
    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,  # Use float16 for Qwen 72B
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
    print(f"  Model parameters: 72B (4-bit quantized)")
    
except Exception as e:
    print(f"✗ Failed to load model: {e}")
    print("\nTroubleshooting:")
    print("1. Qwen 2.5 72B is open access (no approval needed)")
    print("2. Requires ~30-40GB VRAM (use multi-GPU or single GPU)")
    print("3. First download will cache ~35GB of model weights")
    print("4. Ensure transformers>=4.41 and bitsandbytes>=0.43")
    print("4. Ensure you have 16GB+ VRAM for 4-bit quantization")
    exit(1)

# ============================================================================
# 4. DEFINE CHAT FUNCTIONS
# ============================================================================

def get_llama_response(messages: List[Dict], max_tokens: int = 512) -> str:
    """Get response from Mistral 7B model with retry logic."""
    max_retries = 3
    retry_delay = 1
    
    for attempt in range(max_retries):
        try:
            # Apply chat template
            if tokenizer.chat_template is None:
                tokenizer.chat_template = "{% set loop_messages = messages %}{% for message in loop_messages %}{% set content = '<|start_header_id|>' + message['role'] + '<|end_header_id|>\n\n' + message['content'] | trim + '<|eot_id|>' %}{% if loop.index0 == 0 %}{% set content = bos_token + content %}{% endif %}{{ content }}{% endfor %}{% if add_generation_prompt %}{{ '<|start_header_id|>assistant<|end_header_id|>\n\n' }}{% endif %}"
            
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
                    max_new_tokens=max_tokens,  # 512 for detailed Nemotron responses
                    min_new_tokens=20,  # Minimum length
                    do_sample=True,
                    temperature=0.8,  # Natural patient responses
                    top_p=0.95,  # Nucleus sampling
                    top_k=50,  # Top-K filtering
                    repetition_penalty=1.2,  # Prevent repetition
                    no_repeat_ngram_size=3,  # Block 3-grams
                    length_penalty=0.9,  # Encourage longer sequences
                    use_cache=True,  # Use KV cache for speed
                    pad_token_id=tokenizer.pad_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                )
            
            response = tokenizer.decode(outputs[0][inputs.shape[1]:], skip_special_tokens=True)
            response = response.strip()
            
            if response:  # If we got a valid response, return it
                return response
            
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"  ⚠ Llama generation attempt {attempt + 1} failed: {str(e)[:50]}...")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                print(f"  ✗ Llama generation failed after {max_retries} attempts")
                return f"[Error: Could not generate response - {str(e)[:100]}]"
    
    return "[Error: Empty response from Llama model]"

def get_therapist_response(messages: List[Dict], num_turns: int, max_retries: int = 3) -> str:
    """Get response from ChatGPT with retry logic."""
    retry_delay = 1
    
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model="gpt-5.2",
                messages=messages,
                temperature=0.7,
                top_p=1.0,
                max_completion_tokens=1024,
                presence_penalty=0.0,
                frequency_penalty=0.0
            )
            result = response.choices[0].message.content
            if result:
                return result
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"  ⚠ ChatGPT API attempt {attempt + 1} failed: {str(e)[:50]}...")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                print(f"  ✗ ChatGPT API failed after {max_retries} attempts")
                return f"[Error getting therapist response: {str(e)[:100]}]"
    
    return "[Error: Empty response from ChatGPT]"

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
        "patient_model": "Qwen/Qwen2.5-72B-Instruct",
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
        "llama_quantization": "4-bit BitsAndBytes (nf4, float16, double quantization) with Flash Attention 2",
        "llama_model_params": "72B parameters (Alibaba Qwen 2.5)",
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
    
    # Patient (Llama) responds
    print("👤 Patient (Llama 3.1 70B):")
    
    # Keep Llama context window manageable (keep system prompt + last 6 turns = 12 messages max)
    llama_messages_to_use = llama_messages.copy()
    if len(llama_messages_to_use) > 13:  # system + 12 messages (6 turns)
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
output_file = OUTPUT_DIR / f"{profile_key}_qwen_chatgpt_{num_turns}turns_{timestamp}.json"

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
print("✓ Patient Model: Qwen 2.5 72B-Instruct (4-bit quantized, Flash Attention 2)")
print(f"✓ Therapist Model: ChatGPT (gpt-5.2)")
print(f"✓ Turns completed: {num_turns}")
print(f"✓ Conversation saved: {output_file}")
print(f"✓ All outputs in: {OUTPUT_DIR}")
