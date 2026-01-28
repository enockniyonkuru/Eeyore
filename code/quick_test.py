#!/usr/bin/env python3
"""
Quick test showing Eeyore is working!
Minimal test with shorter responses.
"""

import requests
import json
from pathlib import Path

repo_root = Path(__file__).parent.parent

def load_profile(profile_idx=0):
    """Load a patient profile"""
    with open(repo_root / "data" / "datasets" / "profile" / "train.json", 'r') as f:
        profiles = json.load(f)
    return profiles[profile_idx]

def test_eeyore():
    """Quick test of Eeyore API"""
    
    # Load profile
    profile = load_profile(0)
    profile_data = json.loads(profile["profile"])
    
    print("\n" + "="*80)
    print("✅ EEYORE API TEST - QUICK DEMO")
    print("="*80)
    print(f"\n👤 Patient Profile:")
    print(f"   Age: {profile_data.get('age')}")
    print(f"   Depression Severity: {profile_data.get('depression severity')}")
    print(f"   Suicidal Ideation: {profile_data.get('suicidal ideation severity')}")
    
    system_prompt = f"""You are a patient with depression. Respond naturally in 1-2 sentences.
Age: {profile_data.get('age')}
Depression Severity: {profile_data.get('depression severity')}"""
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "How are you feeling?"}
    ]
    
    print(f"\n🧑‍⚕️  Therapist: How are you feeling?")
    print(f"\n⏳ Waiting for response from Eeyore (CPU inference, ~30-60 seconds)...")
    
    try:
        response = requests.post(
            "http://127.0.0.1:6416/v1/chat/completions",
            json={
                "messages": messages,
                "temperature": 1.0,
                "top_p": 0.8,
                "max_tokens": 50,
            },
            timeout=300
        )
        response.raise_for_status()
        data = response.json()
        patient_response = data["choices"][0]["message"]["content"]
        
        print(f"\n🤖 Patient (Eeyore): {patient_response}")
        
        print("\n" + "="*80)
        print("✅ SUCCESS! Eeyore API is working correctly!")
        print("="*80)
        print(f"\nResponse Statistics:")
        print(f"   Tokens used: {data['usage']['total_tokens']}")
        print(f"   Model: {data['model']}")
        print("\n✅ System is ready for use!")
        
    except requests.exceptions.Timeout:
        print(f"⏱️  Request timed out (CPU inference is very slow)")
        print(f"   This is normal for 8B model on CPU!")
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to server at http://127.0.0.1:6416")
        print(f"\n   Make sure server is running:")
        print(f"   python3 code/deploy_eeyore_lite.py --model data/models/dpo_round2")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_eeyore()
