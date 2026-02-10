"""
Standardize all conversation files across v2.0-2.4 models for Patient 1 and Patient 2.

This script ensures all conversations follow a consistent JSON structure:
{
  "patient_profile": {...},
  "turns": [
    {
      "turn": 0,
      "patient_message": "...",
      "therapist_message": "...",
      "patient_response": "..." (optional, if same turn)
    }
  ]
}

This prevents extraction logic issues and ensures all judges can process the data uniformly.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any

BASE_DIR = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/v2_5_experiments_2_patients")

MODELS = ["v2.0_eeyore", "v2.1_gpt52", "v2.2_qwen", "v2.3_llama31_70b", "v2.4_llama33"]
PATIENTS = ["Patient_1", "Patient_2"]


def get_conversation_files():
    """Find all conversation files across models."""
    files = {}
    for model in MODELS:
        model_dir = BASE_DIR / f"simulation_{model}"
        if not model_dir.exists():
            print(f"⚠️  Model dir not found: {model_dir}")
            continue
        
        for patient in PATIENTS:
            # Find patient files in this model directory
            pattern = f"{patient}_*_15turns_*.json"
            matching_files = list(model_dir.glob(pattern))
            
            if matching_files:
                file_path = matching_files[0]  # Take first match
                key = f"{model}/{patient}"
                files[key] = file_path
                print(f"✓ Found: {key} → {file_path.name}")
            else:
                print(f"✗ Missing: {model}/{patient}")
    
    return files


def standardize_conversation(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Standardize conversation format to consistent structure.
    
    Handles multiple input formats:
    1. Already standardized (has "patient_profile" and "turns")
    2. Old format with "eeyore_response" instead of "patient_response"
    3. Other variations
    """
    
    # Already in standard format
    if "patient_profile" in data and "turns" in data:
        standardized_turns = []
        for turn in data["turns"]:
            std_turn = {
                "turn": turn.get("turn", -1),
                "patient_message": turn.get("patient_message", ""),
                "therapist_message": turn.get("therapist_message") or turn.get("chatgpt_message", ""),
                "patient_response": turn.get("patient_response") or turn.get("eeyore_response", "")
            }
            # Remove empty fields to keep structure clean
            std_turn = {k: v for k, v in std_turn.items() if v or k == "turn"}
            standardized_turns.append(std_turn)
        
        return {
            "patient_profile": data["patient_profile"],
            "patient_id": data.get("patient_id", ""),
            "profile_key": data.get("profile_key", ""),
            "num_turns": data.get("num_turns", len(standardized_turns)),
            "timestamp": data.get("timestamp", ""),
            "model_info": data.get("model_info", {}),
            "turns": standardized_turns
        }
    
    return data


def process_all_files():
    """Process and standardize all conversation files."""
    files = get_conversation_files()
    
    print(f"\n{'='*80}")
    print(f"STANDARDIZING {len(files)} CONVERSATION FILES")
    print(f"{'='*80}\n")
    
    stats = {
        "processed": 0,
        "modified": 0,
        "skipped": 0,
        "errors": 0
    }
    
    for key, file_path in sorted(files.items()):
        try:
            # Load original
            with open(file_path, 'r', encoding='utf-8') as f:
                original_data = json.load(f)
            
            # Standardize
            standardized_data = standardize_conversation(original_data)
            
            # Check if modified
            modified = json.dumps(original_data, sort_keys=True) != json.dumps(standardized_data, sort_keys=True)
            
            if modified:
                # Write back
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(standardized_data, f, indent=2, ensure_ascii=False)
                print(f"✏️  MODIFIED: {key}")
                stats["modified"] += 1
            else:
                print(f"✓ OK: {key}")
            
            # Verify turns were extracted
            turns_count = len(standardized_data.get("turns", []))
            patient_turns = len([t for t in standardized_data.get("turns", []) if t.get("patient_message") or t.get("patient_response")])
            print(f"     └─ {turns_count} total turns, {patient_turns} patient messages")
            
            stats["processed"] += 1
            
        except Exception as e:
            print(f"❌ ERROR: {key}")
            print(f"   {str(e)}")
            stats["errors"] += 1
    
    # Print summary
    print(f"\n{'='*80}")
    print(f"SUMMARY")
    print(f"{'='*80}")
    print(f"Total processed: {stats['processed']}")
    print(f"Modified:       {stats['modified']}")
    print(f"Already OK:     {stats['processed'] - stats['modified']}")
    print(f"Errors:         {stats['errors']}")
    print(f"\n✅ All files standardized and ready for evaluation!")


if __name__ == "__main__":
    process_all_files()
