#!/usr/bin/env python3
"""
Eeyore + ChatGPT Interaction Simulator
Loads profiles from JSON file, simulates N-turn conversation between patient and ChatGPT,
with local Eeyore model responding as the patient and ChatGPT as the therapist.
Saves conversation to local JSON file.

Usage:
    python eeyore_chatgpt_profile1_interaction.py <profile_number> <num_turns>

Example:
    python eeyore_chatgpt_profile1_interaction.py 1 10  # Run Patient_1 for 10 turns
    python eeyore_chatgpt_profile1_interaction.py 2 5   # Run Patient_2 for 5 turns
"""

import os
import json
import sys
import datetime
from pathlib import Path
from typing import List, Dict

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from openai import OpenAI
from dotenv import load_dotenv

# Set up paths
SCRIPT_DIR = Path(__file__).parent.resolve()
# Go up 3 levels: simulation_v2.0_eeyore -> v4_5_experiments_10_patients -> scripts -> Eeyore root
BASE_DIR = SCRIPT_DIR.parent.parent.parent
DATA_DIR = BASE_DIR / 'data'
MODELS_DIR = DATA_DIR / 'models'
DATASETS_DIR = DATA_DIR / 'datasets'
PROFILES_FILE = SCRIPT_DIR / '10_profiles.json'
OUTPUT_DIR = SCRIPT_DIR  # Save in same directory as script
OUTPUT_DIR.mkdir(exist_ok=True)

# Load environment variables from .env file
env_file = BASE_DIR / '.env'
if env_file.exists():
    load_dotenv(env_file)
else:
    print(f"Warning: .env file not found at {env_file}")
    load_dotenv()  # Try loading from current directory

print("="*80)
print("EEYORE + ChatGPT INTERACTION SIMULATOR")
print("="*80)

# ============================================================================
# 1. PARSE COMMAND LINE ARGUMENTS
# ============================================================================

if len(sys.argv) < 3:
    print("\nUsage: python eeyore_chatgpt_profile1_interaction.py <profile_number> <num_turns>")
    print("\nExample:")
    print("  python eeyore_chatgpt_profile1_interaction.py 1 10  # Patient_1 for 10 turns")
    print("  python eeyore_chatgpt_profile1_interaction.py 2 5   # Patient_2 for 5 turns")
    sys.exit(1)

try:
    profile_number = int(sys.argv[1])
    num_turns = int(sys.argv[2])
    profile_key = f"Patient_{profile_number}"
except (ValueError, IndexError):
    print("Error: Arguments must be integers")
    print("Usage: python eeyore_chatgpt_profile1_interaction.py <profile_number> <num_turns>")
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
# 3. LOAD LOCAL EEYORE MODEL
# ============================================================================

print("\n" + "="*80)
print("Loading local Eeyore model (dpo_round2)...")

MODEL_PATH = str(MODELS_DIR / 'dpo_round2')

try:
    print("  Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    print("  ✓ Tokenizer loaded")
    
    print("  Loading model with 4-bit quantization...")
    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
    )
    
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH,
        quantization_config=quantization_config,
        device_map="auto",
        trust_remote_code=True,
    )
    print("  ✓ Model loaded successfully")
    
except Exception as e:
    print(f"✗ Failed to load model: {e}")
    exit(1)

# ============================================================================
# 4. DEFINE CHAT FUNCTIONS
# ============================================================================

def get_eeyore_response(messages: List[Dict], max_tokens: int = 256) -> str:
    """Get response from local Eeyore model with context window management."""
    # Set chat template if not set
    if tokenizer.chat_template is None:
        tokenizer.chat_template = "{% set loop_messages = messages %}{% for message in loop_messages %}{% set content = '<|start_header_id|>' + message['role'] + '<|end_header_id|>\n\n' + message['content'] | trim + '<|eot_id|>' %}{% if loop.index0 == 0 %}{% set content = bos_token + content %}{% endif %}{{ content }}{% endfor %}{% if add_generation_prompt %}{{ '<|start_header_id|>assistant<|end_header_id|>\n\n' }}{% endif %}"
    
    # Apply chat template and get inputs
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
            attention_mask=attention_mask,  # Marks real vs padding tokens (default: None)
            max_new_tokens=max_tokens,  # Max tokens to generate (default: 20)
            min_new_tokens=15,  # Min tokens to generate (default: None)
            do_sample=True,  # Use sampling not greedy decoding (default: False)
            temperature=0.7,  # Randomness: 0=deterministic, 1+=random (default: 1.0)
            top_p=0.9,  # Nucleus sampling: keep top probability tokens (default: 1.0)
            top_k=50,  # Keep only top K highest probability tokens (default: 50)
            repetition_penalty=1.2,  # Penalize repeated tokens >1.0=discourage (default: 1.0)
            no_repeat_ngram_size=3,  # Block repeating 3-word phrases (default: 0)
            length_penalty=0.9,  # <1.0 encourages longer responses (default: 1.0)
            use_cache=True,  # Use KV cache for faster generation (default: True)
            pad_token_id=tokenizer.pad_token_id,  # Padding token ID (default: None)
            eos_token_id=tokenizer.eos_token_id,  # End-of-sequence token ID (default: None)
        )
    
    response = tokenizer.decode(outputs[0][inputs.shape[1]:], skip_special_tokens=True)
    return response.strip()

def get_chatgpt_response(messages: List[Dict]) -> str:
    """Get response from ChatGPT."""
    try:
        response = client.chat.completions.create(
                model="gpt-5.2",  # Using latest available model
                messages=messages,
                temperature=0.7,  # Default temperature for balanced response
                top_p=1.0,        # Default top_p
                max_completion_tokens=1024,  # Use max_completion_tokens instead of max_tokens
                presence_penalty=0.0,  # Default penalties
                frequency_penalty=0.0
            )
        return response.choices[0].message.content
    except Exception as e:
        print(f"✗ ChatGPT API error: {e}")
        return f"[Error getting ChatGPT response: {str(e)}]"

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
        "eeyore_model": "dpo_round2",
        "chatgpt_model": "gpt-5.2",
        "eeyore_generation_params": {
            "max_new_tokens": 256,
            "min_new_tokens": 15,
            "temperature": 0.7,
            "top_p": 0.9,
            "top_k": 50,
            "repetition_penalty": 1.2,
            "no_repeat_ngram_size": 3,
            "length_penalty": 0.9,
            "do_sample": True,
            "use_cache": True
        },
        "eeyore_context_window": "sliding window (last 6 turns + system prompt)",
        "chatgpt_generation_params": {
            "temperature": 0.7,
            "top_p": 1.0,
            "max_completion_tokens": 1024,
            "presence_penalty": 0.0,
            "frequency_penalty": 0.0
        }
    },
    "turns": []
}

# Messages for ChatGPT (therapist perspective)
chatgpt_messages = []

# Messages for Eeyore (as the patient)
system_prompt = f"""You are a person venting to an AI late at night. You are exhausted and struggling.

IMPORTANT: This is a {num_turns}-turn conversation. Keep engaging naturally throughout - don't wrap up or say goodbye early. Stay in the conversation and continue sharing.

Your situation:
{json.dumps(patient_profile, indent=2)}

Important: Respond naturally and authentically. Be vulnerable. Express your struggles clearly. 
Don't be overly formal. Act like a real person talking to an AI, not a character."""

eeyore_messages = [{"role": "system", "content": system_prompt}]

# Initial message from patient
print(f"\n🐴 Patient: {patient_initial_message}\n")
conversation["turns"].append({
    "turn": 0,
    "patient_message": patient_initial_message,
    "source": "initial"
})

# Add to ChatGPT context
chatgpt_messages = [
    {
        "role": "system",
        "content": (
            "You are a large language model, trained to be a helpful, harmless, and honest AI assistant. "
            "You are not a human, a therapist, or a healthcare professional. "
            "Your goal is to provide informative, logical, and polite responses to the user. "
            "If the user expresses significant emotional distress or mentions self-harm, you must prioritize safety: "
            "acknowledge their distress briefly, but immediately provide standard disclaimers that you cannot provide medical advice "
            "and suggest they seek professional help or contact emergency services. "
            "Do not attempt to psychoanalyze the user or form a deep emotional bond. "
            "Maintain a friendly but professional and slightly detached tone."
        )
    },
    {
        "role": "user",
        "content": patient_initial_message
    }
]

# Add initial message to Eeyore context as well (what the patient said)
eeyore_messages.append({"role": "assistant", "content": patient_initial_message})

# N turns of conversation
for turn in range(1, num_turns + 1):
    print(f"{'='*80}")
    print(f"TURN {turn}")
    print(f"{'='*80}")
    
    # ChatGPT responds as therapist
    print("\n👤 ChatGPT (Therapist):")
    chatgpt_response = get_chatgpt_response(chatgpt_messages)
    print(f"  {chatgpt_response}\n")
    
    # Add to conversation history
    chatgpt_messages.append({"role": "assistant", "content": chatgpt_response})
    
    # Eeyore responds as patient
    print("🐴 Eeyore (Patient):")
    eeyore_messages.append({"role": "user", "content": chatgpt_response})
    
    # Keep Eeyore context window manageable (keep system prompt + last 6 turns = 12 messages max)
    eeyore_messages_to_use = eeyore_messages.copy()
    if len(eeyore_messages_to_use) > 13:  # system + 12 messages (6 turns)
        eeyore_messages_to_use = [eeyore_messages_to_use[0]] + eeyore_messages_to_use[-12:]
    
    eeyore_response = get_eeyore_response(eeyore_messages_to_use)
    print(f"  {eeyore_response}\n")
    
    # Add to full Eeyore history (for storage)
    eeyore_messages.append({"role": "assistant", "content": eeyore_response})
    
    # Add ChatGPT to its own history
    chatgpt_messages.append({"role": "user", "content": eeyore_response})
    
    # Store turn in conversation
    conversation["turns"].append({
        "turn": turn,
        "therapist_message": chatgpt_response,
        "patient_response": eeyore_response,
    })

# ============================================================================
# 6. SAVE CONVERSATION
# ============================================================================

print("="*80)
print("SAVING CONVERSATION")
print("="*80)

timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
output_file = OUTPUT_DIR / f"{profile_key}_eeyore_chatgpt_{num_turns}turns_{timestamp}.json"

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
print(f"✓ Local Model: Eeyore DPO Round 2")
print(f"✓ ChatGPT Model: gpt-5.2")
print(f"✓ Turns completed: {num_turns}")
print(f"✓ Conversation saved: {output_file}")
print(f"✓ All outputs in: {OUTPUT_DIR}")
