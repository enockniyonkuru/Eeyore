#!/usr/bin/env python3
"""
Simple test script to simulate a patient conversation with Eeyore.
This loads a profile and demonstrates how to use the model.
"""

import json
import sys
from pathlib import Path

# Add repo root to path
repo_root = Path(__file__).parent.parent
sys.path.insert(0, str(repo_root))

from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

def load_profile(profile_idx=0):
    """Load a patient profile"""
    profile_path = repo_root / "data" / "datasets" / "profile" / "train.json"
    with open(profile_path, 'r') as f:
        profiles = json.load(f)
    return profiles[profile_idx]

def load_eeyore_model(model_name="data/models/dpo_round2"):
    """Load the Eeyore model (DPO Round 2 - best version)"""
    print(f"Loading model from: {model_name}")
    
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True
    )
    
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    return model, tokenizer

def create_system_prompt_from_profile(profile):
    """Create a system prompt from the patient profile"""
    profile_data = json.loads(profile)
    
    prompt = f"""You are a patient in a therapy session. Based on this profile, respond authentically:

Age: {profile_data.get('age', 'Unknown')}
Situation: {profile_data.get('situation of the client', 'Unknown')}
Depression Severity: {profile_data.get('depression severity', 'Unknown')}
Suicidal Ideation: {profile_data.get('suicidal ideation severity', 'None')}
Symptoms: {json.dumps(profile_data.get('symptom severity', {}), indent=2)}
Cognitive Distortions: {json.dumps(profile_data.get('cognition distortion exhibition', {}), indent=2)}

Respond naturally as this patient would, maintaining consistency with the profile."""
    
    return prompt

def simulate_conversation(model, tokenizer, profile, num_turns=3):
    """Simulate a therapy conversation"""
    profile_data = json.loads(profile)
    system_prompt = create_system_prompt_from_profile(profile)
    
    print("\n" + "="*80)
    print("🧠 EEYORE PATIENT SIMULATION")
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
        print(f"\n🧑‍⚕️  Therapist: {prompt}")
        
        # Add user message
        messages.append({"role": "user", "content": prompt})
        
        # Format messages for the model
        formatted_input = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )
        
        # Generate response
        inputs = tokenizer(formatted_input, return_tensors="pt").to(model.device)
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=256,
                temperature=1.0,
                top_p=0.8,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id,
            )
        
        # Decode response (skip the input part)
        response = tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True).strip()
        
        print(f"🤖 Patient (Eeyore): {response}")
        
        # Add to messages
        messages.append({"role": "assistant", "content": response})
    
    print("\n" + "="*80)

def main():
    print("🚀 Eeyore Patient Simulation Test")
    print("="*80)
    
    # Load profile
    print("\n1️⃣  Loading patient profile...")
    profile = load_profile(profile_idx=0)
    profile_data = json.loads(profile["profile"])
    
    # Load model
    print("\n2️⃣  Loading Eeyore model (DPO Round 2)...")
    try:
        model, tokenizer = load_eeyore_model()
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        print("\nMake sure you have:")
        print("  - PyTorch with GPU support")
        print("  - Transformers library installed")
        print("  - Models downloaded to data/models/")
        return
    
    # Simulate conversation
    print("\n3️⃣  Starting simulation...")
    simulate_conversation(model, tokenizer, profile["profile"], num_turns=3)
    
    print("\n✅ Simulation complete!")

if __name__ == "__main__":
    main()
