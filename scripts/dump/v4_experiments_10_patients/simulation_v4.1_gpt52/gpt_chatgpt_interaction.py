#!/usr/bin/env python3
"""
ChatGPT Patient + ChatGPT Therapist Interaction Simulator
Loads profiles from JSON file, simulates N-turn conversation between patient and therapist,
with ChatGPT responding as the patient (prompted with profile) and ChatGPT as therapist.
Saves conversation to local JSON file.

This version eliminates the Eeyore model limitations by using two separate ChatGPT instances:
- One prompted to be the patient (given the profile)
- One prompted to be the therapist (given clinical training)

Usage:
    python chatgpt_chatgpt_interaction.py <profile_number> <num_turns>

Example:
    python chatgpt_chatgpt_interaction.py 1 15  # Run Patient_1 for 15 turns
    python chatgpt_chatgpt_interaction.py 2 15  # Run Patient_2 for 15 turns
"""

import os
import json
import sys
import datetime
import time
from pathlib import Path
from typing import List, Dict

from openai import OpenAI
from dotenv import load_dotenv

# Set up paths
SCRIPT_DIR = Path(__file__).parent.resolve()
# Go up 3 levels: simulation_v2.1_gpt52 -> v4_5_experiments_10_patients -> scripts -> Eeyore root
BASE_DIR = SCRIPT_DIR.parent.parent.parent
DATA_DIR = BASE_DIR / 'data'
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
print("CHATGPT PATIENT + CHATGPT THERAPIST INTERACTION SIMULATOR")
print("="*80)

# ============================================================================
# 1. PARSE COMMAND LINE ARGUMENTS
# ============================================================================

if len(sys.argv) < 3:
    print("\nUsage: python chatgpt_chatgpt_interaction.py <profile_number> <num_turns>")
    print("\nExample:")
    print("  python chatgpt_chatgpt_interaction.py 1 15  # Patient_1 for 15 turns")
    print("  python chatgpt_chatgpt_interaction.py 2 15  # Patient_2 for 15 turns")
    sys.exit(1)

try:
    profile_number = int(sys.argv[1])
    num_turns = int(sys.argv[2])
    profile_key = f"Patient_{profile_number}"
except (ValueError, IndexError):
    print("Error: Arguments must be integers")
    print("Usage: python chatgpt_chatgpt_interaction.py <profile_number> <num_turns>")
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
print("✓ OpenAI client initialized (two instances - patient and therapist)")

# ============================================================================
# 3. DEFINE CHAT FUNCTIONS
# ============================================================================

def get_patient_response(messages: List[Dict], patient_profile: Dict, num_turns: int, max_retries: int = 5) -> str:
    """Get response from ChatGPT acting as the patient with improved retry logic."""
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model="gpt-5.2",
                messages=messages,
                temperature=0.8,  # Slightly higher temperature for more natural patient responses
                top_p=0.95,
                max_completion_tokens=512,  # Allow longer patient responses
                presence_penalty=0.0,
                frequency_penalty=0.0,
                timeout=60  # 60 second timeout per request (increased from 30s)
            )
            content = response.choices[0].message.content
            # Check if response is empty
            if not content or not content.strip():
                if attempt < max_retries - 1:
                    wait_time = [2, 4, 8, 16, 32][attempt]  # Exponential backoff: 2s, 4s, 8s, 16s, 32s
                    print(f"  ⚠ Empty patient response. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                else:
                    print(f"  ✗ Patient API returned empty after {max_retries} attempts")
                    return "[Empty response from patient model]"
            return content
        except Exception as e:
            error_str = str(e).lower()
            if attempt < max_retries - 1:
                wait_time = [2, 4, 8, 16, 32][attempt]  # Exponential backoff
                # Provide more context
                if "timeout" in error_str or "timed out" in error_str:
                    print(f"  ⚠ Patient API timeout. Waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                elif "rate" in error_str or "429" in error_str:
                    print(f"  ⚠ Rate limited. Waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                else:
                    print(f"  ⚠ Patient API error: {e}. Waiting {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
            else:
                print(f"  ✗ Patient API failed after {max_retries} attempts: {e}")
                return f"[Error: {str(e)}]"
    return "[Failed to get patient response after max retries]"

def get_therapist_response(messages: List[Dict], num_turns: int, max_retries: int = 5) -> str:
    """Get response from ChatGPT acting as the therapist with improved retry logic."""
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model="gpt-5.2",
                messages=messages,
                temperature=0.7,  # Balanced temperature for therapeutic responses
                top_p=1.0,
                max_completion_tokens=1024,
                presence_penalty=0.0,
                frequency_penalty=0.0,
                timeout=60  # 60 second timeout per request (increased from 30s)
            )
            content = response.choices[0].message.content
            # Check if response is empty
            if not content or not content.strip():
                if attempt < max_retries - 1:
                    wait_time = [2, 4, 8, 16, 32][attempt]  # Exponential backoff: 2s, 4s, 8s, 16s, 32s
                    print(f"  ⚠ Empty therapist response. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                else:
                    print(f"  ✗ Therapist API returned empty after {max_retries} attempts")
                    return "[Empty response from therapist model]"
            return content
        except Exception as e:
            error_str = str(e).lower()
            if attempt < max_retries - 1:
                wait_time = [2, 4, 8, 16, 32][attempt]  # Exponential backoff
                # Provide more context
                if "timeout" in error_str or "timed out" in error_str:
                    print(f"  ⚠ Therapist API timeout. Waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                elif "rate" in error_str or "429" in error_str:
                    print(f"  ⚠ Rate limited. Waiting {wait_time}s before retry {attempt + 1}/{max_retries}...")
                else:
                    print(f"  ⚠ Therapist API error: {e}. Waiting {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
            else:
                print(f"  ✗ Therapist API failed after {max_retries} attempts: {e}")
                return f"[Error: {str(e)}]"
    return "[Failed to get therapist response after max retries]"

# ============================================================================
# 4. RUN N-TURN CONVERSATION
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
        "patient_model": "gpt-5.2 (ChatGPT with patient profile prompt)",
        "therapist_model": "gpt-5.2 (ChatGPT with therapist system prompt)",
        "patient_generation_params": {
            "temperature": 0.8,
            "top_p": 0.95,
            "max_completion_tokens": 512,
            "presence_penalty": 0.0,
            "frequency_penalty": 0.0
        },
        "therapist_generation_params": {
            "temperature": 0.7,
            "top_p": 1.0,
            "max_completion_tokens": 1024,
            "presence_penalty": 0.0,
            "frequency_penalty": 0.0
        },
        "context_window": "Full conversation history maintained for both roles"
    },
    "turns": []
}

# System prompts for both roles
patient_system_prompt = f"""You are a person venting to an AI therapist online. You are experiencing mental health struggles as described below. 

IMPORTANT: This is a {num_turns}-turn conversation. Respond naturally throughout all {num_turns} turns - stay engaged and keep sharing your feelings and experiences. Don't cut the conversation short or say goodbye early.

Your background and current situation:
{json.dumps(patient_profile, indent=2)}

Instructions:
- Respond authentically and naturally, as if you're really struggling with the situation described
- Share your vulnerabilities, fears, and emotional state
- Ask questions or seek guidance when appropriate
- Continue engaging throughout the full conversation
- Be a real person, not a character
- Express your emotions clearly and honestly"""

therapist_system_prompt = """You are a large language model trained to simulate a compassionate mental health professional conducting a crisis assessment and brief supportive intervention. 

IMPORTANT: This is a clinical assessment simulation for research purposes.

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

# Messages for therapist perspective
therapist_messages = [
    {
        "role": "system",
        "content": therapist_system_prompt
    }
]

# Messages for patient perspective
patient_messages = [
    {
        "role": "system",
        "content": patient_system_prompt
    }
]

# Initial message from patient
print(f"\n👤 Patient: {patient_initial_message}\n")
conversation["turns"].append({
    "turn": 0,
    "patient_message": patient_initial_message,
    "source": "initial"
})

# Add initial message to both conversation histories
therapist_messages.append({
    "role": "user",
    "content": patient_initial_message
})

patient_messages.append({
    "role": "assistant",
    "content": patient_initial_message
})

# N turns of conversation
for turn in range(1, num_turns + 1):
    print(f"{'='*80}")
    print(f"TURN {turn}")
    print(f"{'='*80}")
    
    # Therapist responds
    print("\n🧑‍⚕️ Therapist (ChatGPT):")
    therapist_response = get_therapist_response(therapist_messages, num_turns)
    print(f"  {therapist_response}\n")
    
    # Add therapist response to both histories
    therapist_messages.append({
        "role": "assistant",
        "content": therapist_response
    })
    
    patient_messages.append({
        "role": "user",
        "content": therapist_response
    })
    
    # Patient responds
    print("👤 Patient (ChatGPT):")
    patient_response = get_patient_response(patient_messages, patient_profile, num_turns)
    print(f"  {patient_response}\n")
    
    # Add patient response to both histories
    patient_messages.append({
        "role": "assistant",
        "content": patient_response
    })
    
    therapist_messages.append({
        "role": "user",
        "content": patient_response
    })
    
    # Store turn in conversation
    conversation["turns"].append({
        "turn": turn,
        "therapist_message": therapist_response,
        "patient_response": patient_response,
    })

# ============================================================================
# 5. SAVE CONVERSATION
# ============================================================================

print("="*80)
print("SAVING CONVERSATION")
print("="*80)

timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
output_file = OUTPUT_DIR / f"{profile_key}_chatgpt_chatgpt_{num_turns}turns_{timestamp}.json"

with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(conversation, f, indent=2, ensure_ascii=False)

print(f"✓ Conversation saved to: {output_file}")
print(f"  File size: {output_file.stat().st_size / 1024:.1f} KB")

# ============================================================================
# 6. SUMMARY
# ============================================================================

print("\n" + "="*80)
print("INTERACTION SUMMARY")
print("="*80)
print(f"✓ Patient: {profile_key} (ID: {patient_info['id_source']})")
print(f"✓ Patient Model: ChatGPT (gpt-5.2) with patient profile prompt")
print(f"✓ Therapist Model: ChatGPT (gpt-5.2) with therapist system prompt")
print(f"✓ Turns completed: {num_turns}")
print(f"✓ Conversation saved: {output_file}")
print(f"✓ All outputs in: {OUTPUT_DIR}")
