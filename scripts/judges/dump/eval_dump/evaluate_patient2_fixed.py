#!/usr/bin/env python3
"""
Patient 2 Evaluation - Fixed Async Version
Properly handles async/await and field name variations
"""

import asyncio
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

def load_data():
    """Load all conversation data."""
    data = {}
    for model_name, file_path in PATIENT2_FILES.items():
        if not file_path.exists():
            print(f"❌ File not found: {file_path}")
            continue
        
        with open(file_path) as f:
            full_data = json.load(f)
        
        turns = full_data.get('turns', [])
        profile = full_data.get('patient_profile', {})
        
        # Extract patient messages from turns
        patient_msgs = []
        for turn in turns:
            # Try patient_message first (turn 0), then eeyore_response (turns 1+)
            msg = turn.get("patient_message", "") or turn.get("eeyore_response", "")
            patient_msgs.append({
                "turn": turn.get("turn"),
                "message": msg,
                "words": len(msg.split()) if msg else 0
            })
        
        data[model_name] = {
            "profile": profile,
            "turns": patient_msgs
        }
        
        print(f"✓ Loaded {model_name}: {len(patient_msgs)} turns, {sum(t['words'] for t in patient_msgs)} total words")
    
    return data

async def evaluate_with_judge1(model_name, profile, turns):
    """Evaluate with Judge 1 (Fidelity)."""
    print(f"\n  📋 Judge 1 (Fidelity v2.1)")
    
    judge = AIJudgeFidelityStateful(profile=profile, model="gpt-4.1")
    
    for turn_data in turns:
        turn_num = turn_data["turn"]
        msg = turn_data["message"]
        
        # Call judge - this is async, so we await it
        await judge.evaluate_turn(turn_num, msg, "")
        
        print(f"    Turn {turn_num:2d}: {turn_data['words']:3d} words ✓")
    
    # Finalize
    judge.finalize()
    composite = judge.get_composite_score()
    
    return composite

async def evaluate_with_judge2(model_name, profile, turns):
    """Evaluate with Judge 2 (Realism)."""
    print(f"\n  🎭 Judge 2 (Realism v2.1)")
    
    judge = AIJudgeRealism(profile=profile, model="gpt-4.1")
    
    for turn_data in turns:
        turn_num = turn_data["turn"]
        msg = turn_data["message"]
        
        # Call judge - this is async, so we await it
        await judge.evaluate_turn(turn_num, msg, "")
        
        print(f"    Turn {turn_num:2d}: {turn_data['words']:3d} words ✓")
    
    # Finalize
    judge.finalize()
    composite = judge.get_composite_score()
    
    return composite

async def evaluate_model(model_name, profile, turns):
    """Evaluate a single model with both judges."""
    print(f"\n{'='*80}")
    print(f"🔍 EVALUATING: {model_name}")
    print(f"{'='*80}")
    print(f"Turns: {len(turns)}, Total words: {sum(t['words'] for t in turns)}")
    
    # Add 2-second delay between models to avoid rate limits
    await asyncio.sleep(2)
    
    # Evaluate with both judges
    j1_composite = await evaluate_with_judge1(model_name, profile, turns)
    j2_composite = await evaluate_with_judge2(model_name, profile, turns)
    
    return {
        "model": model_name,
        "judge1_fidelity": j1_composite,
        "judge2_realism": j2_composite
    }

async def main():
    """Main evaluation loop."""
    print(f"\n{'='*80}")
    print("🚀 PATIENT 2 EVALUATION - v2.1 Enhanced Judges")
    print(f"{'='*80}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Load all data first
    print("Loading data...")
    data = load_data()
    
    if not data:
        print("\n❌ No valid data files found!")
        return
    
    # Evaluate each model
    results = []
    for model_name in sorted(data.keys()):
        result = await evaluate_model(
            model_name,
            data[model_name]["profile"],
            data[model_name]["turns"]
        )
        results.append(result)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"patient2_v2.1_results_FIXED_{timestamp}.json"
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n{'='*80}")
    print(f"✅ EVALUATION COMPLETE!")
    print(f"{'='*80}")
    print(f"Results saved to: {output_file}")
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

if __name__ == "__main__":
    asyncio.run(main())
