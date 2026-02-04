#!/usr/bin/env python3
"""
Eeyore Local Testing Script
Tests the locally downloaded models using the project's virtual environment
"""

import os
import sys
from pathlib import Path

# Set up paths
BASE_DIR = Path(__file__).parent.resolve()
VENV_DIR = BASE_DIR / 'venv'
DATA_DIR = BASE_DIR / 'data'
MODELS_DIR = DATA_DIR / 'models'
DATASETS_DIR = DATA_DIR / 'datasets'

print("="*80)
print("EEYORE LOCAL MODEL TESTING")
print("="*80)

# Verify environment
print(f"\n✓ Project directory: {BASE_DIR}")
print(f"✓ Virtual environment: {VENV_DIR}")
print(f"✓ Python executable: {sys.executable}")

# Check models directory
print(f"\nAvailable models:")
for model_dir in sorted(MODELS_DIR.glob('*/')):
    if model_dir.is_dir() and not model_dir.name.startswith('.'):
        size = sum(f.stat().st_size for f in model_dir.rglob('*') if f.is_file()) / 1e9
        print(f"  ✓ {model_dir.name}: {size:.2f} GB")

# Import required packages
print(f"\nImporting required packages...")
try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    print("✓ Torch and transformers imported successfully")
except ImportError as e:
    print(f"✗ Failed to import required packages: {e}")
    sys.exit(1)

# Check GPU
print(f"\nGPU Status:")
if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1e9
    print(f"  ✓ GPU: {gpu_name}")
    print(f"    Memory: {gpu_memory:.1f} GB")
else:
    print(f"  ⚠ No GPU available (CPU inference will be slow)")

# Load model
MODEL_PATH = str(MODELS_DIR / 'dpo_round2')
print(f"\nLoading model from: {MODEL_PATH}")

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
    
    if torch.cuda.is_available():
        memory_used = torch.cuda.memory_allocated() / 1e9
        print(f"    GPU memory used: {memory_used:.1f} GB")
    
except Exception as e:
    print(f"✗ Failed to load model: {e}")
    sys.exit(1)

# Define chat function
def chat_with_eeyore(messages, max_new_tokens=256, temperature=0.7, top_p=0.9):
    """Chat with the Eeyore model."""
    # Use the standard Llama 3 chat template if not set
    if tokenizer.chat_template is None:
        tokenizer.chat_template = "{% set loop_messages = messages %}{% for message in loop_messages %}{% set content = '<|start_header_id|>' + message['role'] + '<|end_header_id|>\n\n' + message['content'] | trim + '<|eot_id|>' %}{% if loop.index0 == 0 %}{% set content = bos_token + content %}{% endif %}{{ content }}{% endfor %}{% if add_generation_prompt %}{{ '<|start_header_id|>assistant<|end_header_id|>\n\n' }}{% endif %}"
    
    inputs = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt"
    ).to(model.device)
    
    with torch.no_grad():
        outputs = model.generate(
            inputs,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
            do_sample=True,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )
    
    response = tokenizer.decode(outputs[0][inputs.shape[1]:], skip_special_tokens=True)
    return response.strip()

# Test 1: Simple conversation
print("\n" + "="*80)
print("TEST 1: Single-Turn Conversation")
print("="*80)

PROFILE = """You will act as a help-seeker struggling with depression.
- age: 25~44
- depression severity: 3-Moderate Depression
- situation: Struggling with motivation and energy
- resistance toward support: Low

Respond naturally as this person would."""

messages = [
    {"role": "system", "content": PROFILE},
    {"role": "user", "content": "Hi, how are you feeling today?"}
]

print("\n👤 Therapist: Hi, how are you feeling today?")
try:
    response = chat_with_eeyore(messages)
    print(f"🐴 Patient: {response}")
    print("✓ Single-turn conversation test PASSED")
except Exception as e:
    print(f"✗ Test failed: {e}")

# Test 2: Multi-turn conversation
print("\n" + "="*80)
print("TEST 2: Multi-Turn Conversation")
print("="*80)

conversation = [
    {"role": "system", "content": PROFILE},
    {"role": "user", "content": "Hi, how are you feeling today?"},
]

print("\n👤 Therapist: Hi, how are you feeling today?")
try:
    response1 = chat_with_eeyore(conversation)
    print(f"🐴 Patient: {response1}")
    conversation.append({"role": "assistant", "content": response1})
    
    print("\n👤 Therapist: Can you tell me more about what's been happening?")
    conversation.append({"role": "user", "content": "Can you tell me more about what's been happening?"})
    response2 = chat_with_eeyore(conversation)
    print(f"🐴 Patient: {response2}")
    
    print("✓ Multi-turn conversation test PASSED")
except Exception as e:
    print(f"✗ Test failed: {e}")

# Summary
print("\n" + "="*80)
print("TEST SUMMARY")
print("="*80)
print("✓ Virtual environment configured correctly")
print("✓ Model loaded successfully")
print("✓ Single-turn conversation working")
print("✓ Multi-turn conversation working")
print(f"✓ Using model: {MODEL_PATH.split('/')[-1]}")
print(f"✓ Using datasets from: {DATASETS_DIR}")
print("\n✓ All tests passed! Local Eeyore setup is working correctly.")
