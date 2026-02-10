#!/usr/bin/env python3
"""
Patient 2 Evaluation - v2.1 Enhanced Judges (Simplified synchronous version)
"""

import json
import logging
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from ai_judge_1_fidelity import AIJudgeFidelityStateful
from ai_judge_2_realism import AIJudgeRealism

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

DATA_DIR = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/dump")

PATIENT2_FILES = {
    "v2.0_eeyore": DATA_DIR / "Patient_2_eeyore_chatgpt_15turns_20260202_001748.json",
    "v2.4_llama4": DATA_DIR / "simulation_v2.5_llama4/Patient_2_llama4maverick_chatgpt_15turns_20260202_074844.json",
}

def load_conversation(file_path: Path):
    """Load conversation from JSON file."""
    with open(file_path, 'r') as f:
        data = json.load(f)
    turns = data.get('turns', [])
    logger.info(f"Loaded {len(turns)} turns from {file_path.name}")
    return {
        'profile': data.get('patient_profile', {}),
        'turns': turns,
        'model_info': data.get('model_info', {})
    }

def evaluate_model(model_name: str, profile: dict, turns: list) -> dict:
    """Evaluate single model with both judges."""
    print(f"\n{'='*80}")
    print(f"🔍 EVALUATING: {model_name}")
    print(f"{'='*80}")
    print(f"  📁 Loaded {len(turns)} turns")
    
    # ===== JUDGE 1 =====
    print(f"\n  📋 Judge 1 (Fidelity v2.1) - Evaluating {len(turns)} turns...")
    judge1 = AIJudgeFidelityStateful(profile=profile, model="gpt-4.1")
    j1_turn_results = []
    
    for idx, turn in enumerate(turns):
        turn_num = turn.get("turn", idx)
        patient_msg = turn.get("patient_message", "") or turn.get("eeyore_response", "")
        
        try:
            # Call evaluate_turn (synchronous wrapper)
            judge1.evaluate_turn_sync(turn_num, patient_msg, "")
            word_count = len(patient_msg.split()) if patient_msg else 0
            print(f"    Turn {turn_num:2d}: {word_count:3d} words... ✓")
            j1_turn_results.append({"turn": turn_num, "word_count": word_count})
        except Exception as e:
            print(f"    Turn {turn_num:2d}: ERROR - {e}")
            raise
    
    # Finalize Judge 1
    j1_final, j1_issues = judge1.finalize()
    j1_composite = judge1.get_composite_score()
    
    print(f"\n    Judge 1 Results:")
    print(f"      • Composite Score: {j1_composite.get('overall', 0):.3f}")
    print(f"      • Dismissive Responses: {j1_composite.get('dismissive_responses', 0)}/16")
    print(f"      • Language Failures: {j1_composite.get('language_failures', 0)}")
    print(f"      • Avg Words: {j1_composite.get('avg_words_per_turn', 0):.1f}")
    
    # ===== JUDGE 2 =====
    print(f"\n  🎭 Judge 2 (Realism v2.1) - Evaluating {len(turns)} turns...")
    judge2 = AIJudgeRealism(profile=profile, model="gpt-4.1")
    j2_turn_results = []
    
    for idx, turn in enumerate(turns):
        turn_num = turn.get("turn", idx)
        patient_msg = turn.get("patient_message", "") or turn.get("eeyore_response", "")
        
        try:
            judge2.evaluate_turn_sync(turn_num, patient_msg, "")
            word_count = len(patient_msg.split()) if patient_msg else 0
            print(f"    Turn {turn_num:2d}: {word_count:3d} words... ✓")
            j2_turn_results.append({"turn": turn_num, "word_count": word_count})
        except Exception as e:
            print(f"    Turn {turn_num:2d}: ERROR - {e}")
            raise
    
    # Finalize Judge 2
    j2_final, j2_concerns = judge2.finalize()
    j2_composite = judge2.get_composite_score()
    
    print(f"\n    Judge 2 Results:")
    print(f"      • Composite Score: {j2_composite.get('composite_score', 0):.3f}")
    
    return {
        "model": model_name,
        "judge1_fidelity": {
            "turn_results": j1_turn_results,
            "composite_score": j1_composite,
        },
        "judge2_realism": {
            "turn_results": j2_turn_results,
            "composite_score": j2_composite,
        }
    }

def main():
    print(f"\n{'='*80}")
    print("🚀 PATIENT 2 EVALUATION - v2.1 Enhanced Judges (FIXED)")
    print(f"{'='*80}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    all_results = []
    
    for model_name, file_path in PATIENT2_FILES.items():
        if not file_path.exists():
            print(f"\n❌ File not found: {file_path}")
            continue
        
        conv_data = load_conversation(file_path)
        result = evaluate_model(model_name, conv_data['profile'], conv_data['turns'])
        all_results.append(result)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"patient2_v2.1_results_fixed_{timestamp}.json"
    
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n{'='*80}")
    print("✅ EVALUATION COMPLETE")
    print(f"{'='*80}")
    print(f"Results saved to: {output_file}")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
