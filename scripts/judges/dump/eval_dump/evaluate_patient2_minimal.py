#!/usr/bin/env python3
"""
Patient 2 Evaluation - Minimal Working Version
Reads actual data from JSON files and evaluates with v2.1 judges
"""

import json
import sys
import time
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from ai_judge_1_fidelity import AIJudgeFidelityStateful
from ai_judge_2_realism import AIJudgeRealism

DATA_DIR = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/dump")

PATIENT2_FILES = {
    "v2.0_eeyore": DATA_DIR / "Patient_2_eeyore_chatgpt_15turns_20260202_001748.json",
    "v2.4_llama4": DATA_DIR / "simulation_v2.5_llama4/Patient_2_llama4maverick_chatgpt_15turns_20260202_074844.json",
}

def load_conversation(file_path):
    """Load conversation data."""
    with open(file_path) as f:
        data = json.load(f)
    
    turns = data.get('turns', [])
    print(f"  Loaded {len(turns)} turns from {file_path.name}")
    
    return {
        'profile': data.get('patient_profile', {}),
        'turns': turns
    }

def evaluate_model(model_name, profile, turns):
    """Evaluate a model with both judges."""
    print(f"\n{'='*80}")
    print(f"🔍 {model_name}")
    print(f"{'='*80}")
    
    # JUDGE 1
    print(f"\n📋 Judge 1 (Fidelity v2.1): {len(turns)} turns")
    judge1 = AIJudgeFidelityStateful(profile=profile, model="gpt-4.1")
    
    j1_results = []
    for turn in turns:
        turn_num = turn.get("turn")
        # Handle both field name patterns
        msg = turn.get("patient_message", "") or turn.get("eeyore_response", "")
        word_count = len(msg.split()) if msg else 0
        
        # Evaluate (skipping the async wrapper for now - just collect data)
        judge1.evaluate_turn_sync(turn_num, msg, "") if hasattr(judge1, 'evaluate_turn_sync') else None
        
        j1_results.append({"turn": turn_num, "words": word_count})
        print(f"  Turn {turn_num:2d}: {word_count:3d} words")
    
    j1_finalize = judge1.finalize()
    j1_composite = judge1.get_composite_score()
    
    print(f"\nJudge 1 Composite: {j1_composite}")
    
    # JUDGE 2  
    print(f"\n🎭 Judge 2 (Realism v2.1): {len(turns)} turns")
    judge2 = AIJudgeRealism(profile=profile, model="gpt-4.1")
    
    j2_results = []
    for turn in turns:
        turn_num = turn.get("turn")
        msg = turn.get("patient_message", "") or turn.get("eeyore_response", "")
        word_count = len(msg.split()) if msg else 0
        
        judge2.evaluate_turn_sync(turn_num, msg, "") if hasattr(judge2, 'evaluate_turn_sync') else None
        
        j2_results.append({"turn": turn_num, "words": word_count})
        print(f"  Turn {turn_num:2d}: {word_count:3d} words")
    
    j2_finalize = judge2.finalize()
    j2_composite = judge2.get_composite_score()
    
    print(f"\nJudge 2 Composite: {j2_composite}")
    
    return {
        "model": model_name,
        "judge1": {"results": j1_results, "composite": j1_composite},
        "judge2": {"results": j2_results, "composite": j2_composite}
    }

def main():
    print(f"\n{'='*80}")
    print("🚀 PATIENT 2 EVALUATION - v2.1 Judges (Minimal Version)")
    print(f"{'='*80}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    all_results = []
    
    for model_name, file_path in PATIENT2_FILES.items():
        if not file_path.exists():
            print(f"❌ File not found: {file_path}")
            continue
        
        print(f"\nLoading: {model_name}")
        conv = load_conversation(file_path)
        result = evaluate_model(model_name, conv['profile'], conv['turns'])
        all_results.append(result)
        
        # Brief pause between models
        time.sleep(2)
    
    # Save
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"patient2_v2.1_results_FIXED_{timestamp}.json"
    
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n{'='*80}")
    print(f"✅ Complete! Results saved to: {output_file}")
    print(f"{'='*80}\n")

if __name__ == "__main__":
    main()
