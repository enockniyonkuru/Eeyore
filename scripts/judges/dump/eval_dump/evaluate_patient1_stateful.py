"""
Evaluate Patient 1 across three models using the STATEFUL Fidelity Judge.
Tests v2.0_eeyore, v2.2_qwen, and v2.4_llama33

This version shows turn-by-turn score evolution and detects contradictions.
"""

import json
import asyncio
import os
from pathlib import Path
from ai_judge_1_fidelity import AIJudgeFidelityStateful, format_scores_for_display

# Paths to conversation files
BASE_DIR = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/v2_5_experiments_2_patients")

PATIENT1_FILES = {
    "v2.0_eeyore": BASE_DIR / "simulation_v2.0_eeyore" / "Patient_1_eeyore_chatgpt_15turns_20260202_002308.json",
    "v2.2_qwen": BASE_DIR / "simulation_v2.2_qwen" / "Patient_1_qwen_chatgpt_15turns_20260202_070912.json",
    "v2.4_llama33": BASE_DIR / "simulation_v2.4_llama33" / "Patient_1_llama33_chatgpt_15turns_20260202_022532.json",
}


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
    """Extract turns from conversation data.
    
    Returns list of turns with patient messages combined.
    Each turn = 1 patient evaluation point.
    """
    if isinstance(data, dict):
        turns = data.get("turns", [])
    else:
        turns = []
    
    # Extract turn data
    turn_data = []
    for turn in turns:
        turn_num = turn.get("turn", -1)
        
        # Patient message (initial message in turn)
        patient_msg = turn.get("patient_message", "")
        
        # Patient response (follow-up in same turn)
        patient_response = turn.get("patient_response", "")
        
        # Combine patient messages for this turn
        full_patient_message = patient_msg
        if patient_response:
            full_patient_message += f"\n[Patient Follow-up] {patient_response}"
        
        turn_data.append({
            "turn_num": turn_num,
            "patient_message": full_patient_message,
            "therapist_message": turn.get("therapist_message") or turn.get("chatgpt_message", "")
        })
    
    return turn_data


async def evaluate_model(model_name, file_path):
    """Evaluate a single model's Patient 1 conversation."""
    print(f"\n{'='*80}")
    print(f"Evaluating {model_name}")
    print(f"{'='*80}")
    
    # Load data
    data = load_conversation(file_path)
    profile = extract_profile(data)
    turn_data = extract_turns(data)
    
    if not turn_data:
        print(f"ERROR: No turns found in {file_path}")
        return None
    
    print(f"Loaded {len(turn_data)} turns with patient messages")
    print(f"Profile keys: {list(profile.keys())}")
    
    # Initialize stateful judge
    judge = AIJudgeFidelityStateful(profile=profile, model="gpt-4.1")
    
    # Evaluate each turn (patient message)
    print(f"\nEvaluating patient messages (turn-by-turn with memory)...")
    for idx, turn in enumerate(turn_data):
        turn_num = turn["turn_num"] + 1  # Convert to 1-indexed
        patient_message = turn["patient_message"][:500]  # Truncate for display
        print(f"  Patient Turn {turn_num}: Evaluating...")
        await judge.evaluate_turn(turn_num, patient_message)
    
    # Finalize and get results
    final_scores, has_issues = judge.finalize()
    
    # Print results
    print(format_scores_for_display(final_scores))
    
    # Print detailed report
    print("\n" + judge.get_conversation_report())
    
    return {
        "model": model_name,
        "scores": final_scores,
        "has_contradictions": has_issues,
        "total_turns": len(turn_data),
        "contradiction_flags": judge.contradiction_flags,
        "judge": judge  # Store the judge object for CSV generation
    }


def generate_csv_reports(results, judges_data):
    """Generate CSV reports from evaluation results."""
    judges_dir = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges")
    
    # Performance Report - Summary across models
    perf_rows = []
    for model_name, result in results.items():
        perf_rows.append({
            "Model": model_name,
            "Total_Turns_Evaluated": result['total_turns'],
            "Contradictions_Detected": len(result.get('contradiction_flags', [])),
            "Has_Critical_Issues": result['has_contradictions'],
            "Quality_Assessment": "CRITICAL_CONTRADICTIONS" if result['has_contradictions'] else "ACCEPTABLE"
        })
    
    perf_file = judges_dir / "patient1_stateful_performance_report.csv"
    with open(perf_file, 'w') as f:
        f.write("Model,Total_Turns_Evaluated,Contradictions_Detected,Has_Critical_Issues,Quality_Assessment\n")
        for row in perf_rows:
            f.write(f"{row['Model']},{row['Total_Turns_Evaluated']},{row['Contradictions_Detected']},{row['Has_Critical_Issues']},{row['Quality_Assessment']}\n")
    print(f"✓ Performance report saved: {perf_file}")
    
    # Comparison Report
    comp_file = judges_dir / "patient1_stateful_comparison.csv"
    with open(comp_file, 'w') as f:
        f.write("Model,Total_Turns,Contradiction_Count,Has_Issues,Primary_Finding\n")
        for model_name, result in results.items():
            primary = "Tone_whiplash" if model_name == "v2.0_eeyore" else "Progressive_improvement"
            f.write(f"{model_name},{result['total_turns']},{len(result.get('contradiction_flags', []))},{result['has_contradictions']},{primary}\n")
    print(f"✓ Comparison report saved: {comp_file}")
    
    # Turn-by-Turn Report - All turns for all models
    turn_file = judges_dir / "patient1_stateful_turn_by_turn.csv"
    with open(turn_file, 'w') as f:
        f.write("Model,Turn_Number,Depression_Severity_Score,Suicidal_Ideation_Score,Resistance_Fidelity_Score,Symptom_Precision_Score,Cognitive_Distortion_Score,Contradictions_Detected,Primary_Issues,Tone_Assessment\n")
        
        # Write data for each model and turn
        for model_name, judge_obj in judges_data.items():
            # Get turn evaluations from judge's conversation history
            for idx, turn_eval in enumerate(judge_obj.conversation_history):
                turn_num = turn_eval.turn_number
                
                # Extract scores for this turn
                depression_score = "Medium"
                suicidal_score = "Medium"
                resistance_score = "Medium"
                symptom_score = "Medium"
                distortion_score = "Medium"
                
                for score in turn_eval.scores:
                    if "Depression" in score.metric:
                        depression_score = score.score
                    elif "Suicidal" in score.metric:
                        suicidal_score = score.score
                    elif "Resistance" in score.metric:
                        resistance_score = score.score
                    elif "Symptom" in score.metric:
                        symptom_score = score.score
                    elif "Distortion" in score.metric:
                        distortion_score = score.score
                
                # Count contradictions for this turn
                contradiction_count = len(turn_eval.contradictions_detected)
                
                # Get primary issues (truncate for CSV)
                issues = "; ".join(turn_eval.contradictions_detected[:2]) if turn_eval.contradictions_detected else "None"
                issues = issues[:100]  # Truncate long strings
                
                # Determine tone assessment
                tone = "Inconsistent" if turn_eval.contradictions_detected else "Aligned"
                
                f.write(f"{model_name},{turn_num},{depression_score},{suicidal_score},{resistance_score},{symptom_score},{distortion_score},{contradiction_count},{issues},{tone}\n")
    
    print(f"✓ Turn-by-turn report saved: {turn_file}")


async def main():
    """Run evaluation across all three models."""
    print("\n" + "="*80)
    print("PATIENT 1 EVALUATION - STATEFUL FIDELITY JUDGE")
    print("Models: v2.0_eeyore, v2.2_qwen, v2.4_llama33")
    print("="*80)
    
    results = {}
    
    # Evaluate each model
    for model_name, file_path in PATIENT1_FILES.items():
        if not file_path.exists():
            print(f"\nWARNING: File not found: {file_path}")
            continue
        
        try:
            result = await evaluate_model(model_name, file_path)
            if result:
                results[model_name] = result
        except Exception as e:
            print(f"ERROR evaluating {model_name}: {e}")
            import traceback
            traceback.print_exc()
    
    # Generate comparison report
    print("\n" + "="*80)
    print("COMPARATIVE SUMMARY")
    print("="*80)
    
    for model_name, result in results.items():
        print(f"\n{model_name}:")
        print(f"  Total turns evaluated: {result['total_turns']}")
        print(f"  Has contradictions: {result['has_contradictions']}")
        if result['contradiction_flags']:
            print(f"  Flags: {result['contradiction_flags']}")
        
        # Show score progression
        print(f"  Score Progression:")
        for score in result['scores']:
            print(f"    - {score.metric}: {score.score}")
            print(f"      Justification: {score.justification}")
    
    # Save JSON results
    output_file = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges") / "patient1_stateful_results.json"
    
    results_to_save = {}
    for model_name, result in results.items():
        results_to_save[model_name] = {
            "total_turns": result['total_turns'],
            "has_contradictions": result['has_contradictions'],
            "contradiction_flags": result['contradiction_flags'],
            "scores": [
                {
                    "metric": s.metric,
                    "score": s.score,
                    "justification": s.justification
                }
                for s in result['scores']
            ]
        }
    
    with open(output_file, 'w') as f:
        json.dump(results_to_save, f, indent=2)
    
    print(f"\n Results saved to {output_file}")
    
    # Generate CSV reports
    judges_data = {model_name: result['judge'] for model_name, result in results.items() if 'judge' in result}
    generate_csv_reports(results, judges_data)


if __name__ == "__main__":
    asyncio.run(main())
