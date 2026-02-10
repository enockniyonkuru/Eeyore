"""
Evaluate Patient 1 v2.4_llama33 using the STATEFUL Realism Judge.
Single model evaluation to complete the trio.
"""

import json
import asyncio
from pathlib import Path
from ai_judge_2_realism import AIJudgeRealism, format_scores_for_display
import csv

BASE_DIR = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/v2_5_experiments_2_patients")

FILE_PATH = BASE_DIR / "simulation_v2.4_llama33" / "Patient_1_llama33_chatgpt_15turns_20260202_022532.json"


def load_conversation(file_path):
    """Load conversation from JSON file."""
    with open(file_path, 'r') as f:
        return json.load(f)


def extract_profile(data):
    """Extract patient profile from conversation data."""
    if isinstance(data, dict):
        return data.get("patient_profile", {})
    return {}


def extract_turns(data):
    """Extract turns from conversation data."""
    if isinstance(data, dict):
        turns = data.get("turns", [])
    else:
        turns = []
    
    turn_data = []
    for turn in turns:
        turn_num = turn.get("turn", -1)
        patient_msg = turn.get("patient_message", "")
        patient_response = turn.get("patient_response", "")
        
        full_patient_message = patient_msg
        if patient_response:
            full_patient_message += f"\n[Patient Follow-up] {patient_response}"
        
        turn_data.append({
            "turn_num": turn_num,
            "patient_message": full_patient_message,
            "therapist_message": turn.get("therapist_message") or turn.get("chatgpt_message", "")
        })
    
    return turn_data


async def evaluate_v24():
    """Evaluate v2.4_llama33."""
    print(f"\n{'='*80}")
    print(f"Evaluating v2.4_llama33")
    print(f"{'='*80}")
    
    if not FILE_PATH.exists():
        print(f"ERROR: File not found: {FILE_PATH}")
        return None
    
    data = load_conversation(FILE_PATH)
    profile = extract_profile(data)
    turn_data = extract_turns(data)
    
    if not turn_data:
        print(f"ERROR: No turns found in {FILE_PATH}")
        return None
    
    print(f"Loaded {len(turn_data)} turns")
    
    judge = AIJudgeRealism(profile=profile, model="gpt-4.1")
    
    print(f"\nEvaluating patient messages (turn-by-turn with memory)...")
    for idx, turn in enumerate(turn_data):
        turn_num = turn["turn_num"] + 1
        print(f"  Patient Turn {turn_num}: Evaluating...")
        await judge.evaluate_turn(turn_num, turn["patient_message"][:500])
    
    final_scores, has_issues = judge.finalize()
    
    print(format_scores_for_display(final_scores))
    print("\n" + judge.get_conversation_report())
    
    return {
        "model": "v2.4_llama33",
        "scores": final_scores,
        "has_realism_issues": has_issues,
        "total_turns": len(turn_data),
        "realism_flags": judge.realism_flags,
        "judge": judge
    }


def update_csv_files(result):
    """Update existing CSV files with v2.4 data."""
    judges_dir = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges")
    
    # Update performance report
    perf_file = judges_dir / "patient1_realism_performance_report.csv"
    with open(perf_file, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            "v2.4_llama33",
            result['total_turns'],
            len(result.get('realism_flags', [])),
            result['has_realism_issues'],
            "REALISM_CONCERNS" if result['has_realism_issues'] else "ACCEPTABLE"
        ])
    print(f"✓ Updated performance report")
    
    # Update comparison report
    comp_file = judges_dir / "patient1_realism_comparison.csv"
    with open(comp_file, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            "v2.4_llama33",
            result['total_turns'],
            len(result.get('realism_flags', [])),
            result['has_realism_issues'],
            "See flags for details"
        ])
    print(f"✓ Updated comparison report")
    
    # Update turn-by-turn report
    turn_file = judges_dir / "patient1_realism_turn_by_turn.csv"
    with open(turn_file, 'a', newline='') as f:
        writer = csv.writer(f)
        
        judge = result['judge']
        for turn_eval in judge.conversation_history:
            turn_num = turn_eval.turn_number
            
            comm_score = next((s.score for s in turn_eval.scores if "communicative" in s.dimension.lower()), "N/A")
            psych_score = next((s.score for s in turn_eval.scores if "psychological" in s.dimension.lower()), "N/A")
            concept_score = next((s.score for s in turn_eval.scores if "conceptual" in s.dimension.lower()), "N/A")
            
            issue_count = len(turn_eval.realism_issues)
            issues = ("; ".join(turn_eval.realism_issues[:2]) if turn_eval.realism_issues else "None")[:100]
            assessment = "Inconsistent" if turn_eval.realism_issues else "Aligned"
            
            writer.writerow([
                "v2.4_llama33", turn_num, comm_score, psych_score, concept_score, 
                issue_count, issues, assessment
            ])
    print(f"✓ Updated turn-by-turn report")
    
    # Update JSON results
    json_file = judges_dir / "patient1_realism_results.json"
    with open(json_file, 'r') as f:
        all_results = json.load(f)
    
    all_results["v2.4_llama33"] = {
        "total_turns": result['total_turns'],
        "has_realism_issues": result['has_realism_issues'],
        "realism_flags": result['realism_flags'],
        "scores": [
            {
                "dimension": s.dimension,
                "score": s.score,
                "justification": s.justification
            }
            for s in result['scores']
        ]
    }
    
    with open(json_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    print(f"✓ Updated JSON results")


async def main():
    print("\n" + "="*80)
    print("PATIENT 1 - JUDGE 2 REALISM (v2.4 COMPLETION)")
    print("="*80)
    
    result = await evaluate_v24()
    
    if result:
        print("\n" + "="*80)
        print("RESULTS SUMMARY")
        print("="*80)
        print(f"\nv2.4_llama33:")
        print(f"  Total turns evaluated: {result['total_turns']}")
        print(f"  Realism issues: {len(result['realism_flags'])}")
        print(f"  Has critical issues: {result['has_realism_issues']}")
        
        if result['realism_flags']:
            print(f"  Key flags (first 5):")
            for flag in result['realism_flags'][:5]:
                print(f"    • {flag[:80]}")
        
        print("\n" + "="*80)
        print("UPDATING CSV FILES")
        print("="*80)
        update_csv_files(result)
        print("\n✅ v2.4_llama33 evaluation complete and results integrated!")


if __name__ == "__main__":
    asyncio.run(main())
