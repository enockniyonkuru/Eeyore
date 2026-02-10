#!/usr/bin/env python3
"""
Test script to verify Patient 2 data is being read correctly
"""

import json
from pathlib import Path

DATA_DIR = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/dump")

# Patient 2 model conversation files
PATIENT2_FILES = {
    "v2.0_eeyore": DATA_DIR / "Patient_2_eeyore_chatgpt_15turns_20260202_001748.json",
    "v2.4_llama4": DATA_DIR / "simulation_v2.5_llama4/Patient_2_llama4maverick_chatgpt_15turns_20260202_074844.json",
}

for model_name, file_path in PATIENT2_FILES.items():
    print(f"\n{'='*70}")
    print(f"Model: {model_name}")
    print(f"File: {file_path.name}")
    print(f"Exists: {file_path.exists()}")
    print('='*70)
    
    if not file_path.exists():
        print(f"❌ File not found!")
        continue
    
    with open(file_path) as f:
        data = json.load(f)
    
    turns = data.get('turns', [])
    print(f"\nTotal turns: {len(turns)}")
    
    total_words = 0
    for idx, turn in enumerate(turns):
        turn_num = turn.get("turn", idx)
        
        # Handle different field names
        patient_msg = turn.get("patient_message", "") or turn.get("eeyore_response", "")
        word_count = len(patient_msg.split()) if patient_msg else 0
        total_words += word_count
        
        # Truncate for display
        msg_preview = patient_msg[:70].replace('\n', ' ') if patient_msg else "[EMPTY]"
        
        print(f"  Turn {turn_num:2d}: {word_count:3d} words - {msg_preview}...")
    
    print(f"\nTotal words across all {len(turns)} turns: {total_words}")
    print(f"Average words per turn: {total_words / len(turns):.1f}")
