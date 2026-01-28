#!/usr/bin/env python3
"""
Interactive therapy session with Eeyore patient.
You are the therapist - type your responses and chat with the simulated patient.

Usage:
1. Start the server:
   python code/deploy_eeyore.py --model data/models/dpo_round2 --host 127.0.0.1 --port 6416

2. Run this script:
   python code/interact_with_patient.py

Then type your prompts and press Enter to get patient responses.
Type 'exit' to quit, 'profile' to see the patient info.
"""

import json
import requests
import sys
from pathlib import Path
from typing import Optional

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
    
    prompt = f"""You are a patient in a therapy session. Based on this profile, respond authentically and naturally:

📋 PATIENT PROFILE:
- Age: {profile_data.get('age', 'Unknown')}
- Situation: {profile_data.get('situation of the client', 'Unknown')}
- Depression Severity: {profile_data.get('depression severity', 'Unknown')}
- Suicidal Ideation: {profile_data.get('suicidal ideation severity', 'None')}
- Resistance to Support: {profile_data.get('resistance toward the support', 'Unknown')}
- Counseling History: {profile_data.get('counseling history', 'N/A')}

Key Symptoms:
{json.dumps(profile_data.get('symptom severity', {}), indent=2)}

Cognitive Distortions:
{json.dumps(profile_data.get('cognition distortion exhibition', {}), indent=2)}

IMPORTANT: 
- Respond as a first-person patient, not as a therapist
- Maintain consistency with the profile
- Show appropriate emotional responses
- Be authentic and realistic in your struggles"""
    
    return prompt

def print_profile_info(profile):
    """Print patient profile information"""
    profile_data = json.loads(profile["profile"])
    
    print("\n" + "="*80)
    print("📋 PATIENT PROFILE")
    print("="*80)
    print(f"\n👤 Demographics:")
    print(f"   Age: {profile_data.get('age')}")
    print(f"   Gender: {profile_data.get('gender', 'Not specified')}")
    print(f"   Occupation: {profile_data.get('occupation', 'Not specified')}")
    print(f"   Marital Status: {profile_data.get('marital status', 'Not specified')}")
    
    print(f"\n🏥 Mental Health Status:")
    print(f"   Depression Severity: {profile_data.get('depression severity')}")
    print(f"   Suicidal Ideation: {profile_data.get('suicidal ideation severity')}")
    print(f"   Homicidal Ideation: {profile_data.get('homicidal ideation severity')}")
    
    print(f"\n📍 Situation:")
    print(f"   {profile_data.get('situation of the client')}")
    
    print(f"\n💪 Resistance to Support: {profile_data.get('resistance toward the support')}")
    
    print(f"\n📊 Key Symptoms:")
    for symptom, severity in profile_data.get('symptom severity', {}).items():
        print(f"   • {symptom}: {severity}")
    
    print(f"\n🧠 Cognitive Distortions:")
    for distortion, level in profile_data.get('cognition distortion exhibition', {}).items():
        print(f"   • {distortion}: {level}")
    
    print("\n" + "="*80 + "\n")

def chat_with_patient(base_url="http://127.0.0.1:6416/v1", profile_idx=0):
    """Interactive chat with a patient"""
    
    # Load profile
    profile = load_profile(profile_idx)
    profile_data = json.loads(profile["profile"])
    system_prompt = create_system_prompt_from_profile(profile["profile"])
    
    print("\n" + "🧠" * 40)
    print("EEYORE - INTERACTIVE PATIENT SIMULATION")
    print("🧠" * 40)
    print(f"\n✅ Connected to: {base_url}")
    print(f"👤 Patient Profile Loaded (Profile #{profile_idx})")
    print(f"📝 Depression Level: {profile_data.get('depression severity')}")
    
    messages = [
        {"role": "system", "content": system_prompt}
    ]
    
    # Initial greeting
    print("\n" + "-"*80)
    print("💬 STARTING SESSION")
    print("-"*80)
    
    initial_message = "Tell me a bit about what's been going on with you lately."
    messages.append({"role": "user", "content": initial_message})
    
    print(f"\n🧑‍⚕️  Therapist: {initial_message}")
    
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            json={
                "messages": messages,
                "temperature": 1.0,
                "top_p": 0.8,
                "max_tokens": 512,
            },
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        patient_response = data["choices"][0]["message"]["content"]
        print(f"🤖 Patient: {patient_response}\n")
        messages.append({"role": "assistant", "content": patient_response})
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to server at {base_url}")
        print(f"Start the server with:")
        print(f"python code/deploy_eeyore.py --model data/models/dpo_round2 --host 127.0.0.1 --port 6416")
        return
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    # Interactive loop
    print("-"*80)
    print("📝 Commands: 'profile' (show patient info), 'clear' (reset chat), 'exit' (quit)")
    print("-"*80 + "\n")
    
    turn = 1
    while True:
        try:
            therapist_input = input(f"\n🧑‍⚕️  Therapist (Turn {turn}): ").strip()
            
            if not therapist_input:
                print("   (Please enter something)")
                continue
            
            if therapist_input.lower() == "exit":
                print("\n✋ Session ended. Thank you!")
                break
            
            if therapist_input.lower() == "profile":
                print_profile_info(profile)
                continue
            
            if therapist_input.lower() == "clear":
                messages = [{"role": "system", "content": system_prompt}]
                print("\n🔄 Chat history cleared. Starting fresh.")
                continue
            
            # Add therapist message
            messages.append({"role": "user", "content": therapist_input})
            
            # Get patient response
            try:
                response = requests.post(
                    f"{base_url}/chat/completions",
                    json={
                        "messages": messages,
                        "temperature": 1.0,
                        "top_p": 0.8,
                        "max_tokens": 512,
                    },
                    timeout=60
                )
                response.raise_for_status()
                data = response.json()
                patient_response = data["choices"][0]["message"]["content"]
                
                print(f"\n🤖 Patient: {patient_response}")
                
                # Add to message history
                messages.append({"role": "assistant", "content": patient_response})
                turn += 1
                
            except requests.exceptions.Timeout:
                print("⏱️  Response timed out. Try again.")
                messages.pop()  # Remove the message that timed out
            except Exception as e:
                print(f"❌ Error getting response: {e}")
                messages.pop()  # Remove the message that failed
        
        except KeyboardInterrupt:
            print("\n\n✋ Session ended.")
            break
        except EOFError:
            print("\n\n✋ Session ended.")
            break

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Interactive therapy session with Eeyore patient")
    parser.add_argument("--profile", type=int, default=0, help="Profile index to load (default: 0)")
    parser.add_argument("--host", default="127.0.0.1", help="Server host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=6416, help="Server port (default: 6416)")
    
    args = parser.parse_args()
    
    base_url = f"http://{args.host}:{args.port}/v1"
    
    print("\n" + "="*80)
    print("🚀 EEYORE - Interactive Patient Simulation")
    print("="*80)
    print(f"\nServer: {base_url}")
    print(f"Profile: #{args.profile}")
    
    print("\n⚠️  Make sure the server is running:")
    print("   python code/deploy_eeyore.py --model data/models/dpo_round2 --host 127.0.0.1 --port 6416")
    
    chat_with_patient(base_url=base_url, profile_idx=args.profile)

if __name__ == "__main__":
    main()
