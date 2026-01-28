#!/usr/bin/env python3
"""
Test Eeyore using the OpenAI-compatible API server.
This approach is recommended for real usage.

Usage:
1. In one terminal, start the server:
   python code/deploy_eeyore.py --model data/models/dpo_round2 --host 127.0.0.1 --port 6416

2. In another terminal, run this test:
   python code/test_eeyore_api.py
"""

import json
import requests
import sys
from pathlib import Path

repo_root = Path(__file__).parent.parent

def load_profile(profile_idx=0):
    """Load a patient profile"""
    profile_path = repo_root / "data" / "datasets" / "profile" / "train.json"
    with open(profile_path, 'r') as f:
        profiles = json.load(f)
    return profiles[profile_idx]

def create_system_prompt_from_profile(profile):
    """Create a system prompt from the patient profile"""
    profile_data = json.loads(profile)
    
    prompt = f"""You are a patient in a therapy session. Based on this profile, respond authentically:

Age: {profile_data.get('age', 'Unknown')}
Situation: {profile_data.get('situation of the client', 'Unknown')}
Depression Severity: {profile_data.get('depression severity', 'Unknown')}
Suicidal Ideation: {profile_data.get('suicidal ideation severity', 'None')}

Respond naturally as this patient would, maintaining consistency with this profile and speaking as a first-person patient."""
    
    return prompt

def simulate_conversation_via_api(base_url="http://127.0.0.1:6416/v1", profile_idx=0, num_turns=3):
    """Simulate a therapy conversation using the API"""
    
    # Load profile
    profile = load_profile(profile_idx)
    profile_data = json.loads(profile["profile"])
    system_prompt = create_system_prompt_from_profile(profile["profile"])
    
    print("\n" + "="*80)
    print("🧠 EEYORE PATIENT SIMULATION (via API)")
    print("="*80)
    print(f"\n📋 Patient Profile:")
    print(f"  Age: {profile_data.get('age')}")
    print(f"  Situation: {profile_data.get('situation of the client')[:100]}...")
    print(f"  Depression Severity: {profile_data.get('depression severity')}")
    print(f"  Suicidal Ideation: {profile_data.get('suicidal ideation severity')}")
    print("\n" + "-"*80)
    
    # Sample therapy prompts
    therapy_prompts = [
        "How are you feeling today?",
        "Can you tell me more about what's been bothering you?",
        "What do you think would help you feel better?",
    ]
    
    messages = [
        {"role": "system", "content": system_prompt}
    ]
    
    for turn, prompt in enumerate(therapy_prompts[:num_turns], 1):
        print(f"\n🧑‍⚕️  Therapist (Turn {turn}): {prompt}")
        
        # Add user message
        messages.append({"role": "user", "content": prompt})
        
        # Call API
        try:
            response = requests.post(
                f"{base_url}/chat/completions",
                json={
                    "messages": messages,
                    "temperature": 1.0,
                    "top_p": 0.8,
                    "max_tokens": 100,
                },
                timeout=300
            )
            response.raise_for_status()
        except requests.exceptions.ConnectionError:
            print(f"❌ Error: Cannot connect to server at {base_url}")
            print(f"   Make sure the server is running:")
            print(f"   python code/deploy_eeyore.py --model data/models/dpo_round2 --host 127.0.0.1 --port 6416")
            return
        except Exception as e:
            print(f"❌ API Error: {e}")
            return
        
        # Parse response
        try:
            data = response.json()
            patient_response = data["choices"][0]["message"]["content"]
        except (KeyError, json.JSONDecodeError) as e:
            print(f"❌ Error parsing response: {e}")
            print(f"   Response: {response.text}")
            return
        
        print(f"🤖 Patient (Eeyore): {patient_response}")
        
        # Add to messages for next turn
        messages.append({"role": "assistant", "content": patient_response})
    
    print("\n" + "="*80)
    print("✅ Simulation complete!")

def main():
    base_url = "http://127.0.0.1:6416/v1"
    
    print("🚀 Eeyore Patient Simulation Test (API)")
    print("="*80)
    print(f"\nConnecting to: {base_url}")
    print("\n⚠️  Make sure the server is running in another terminal:")
    print("   python code/deploy_eeyore.py --model data/models/dpo_round2 --host 127.0.0.1 --port 6416")
    
    simulate_conversation_via_api(base_url=base_url, profile_idx=0, num_turns=3)

if __name__ == "__main__":
    main()
