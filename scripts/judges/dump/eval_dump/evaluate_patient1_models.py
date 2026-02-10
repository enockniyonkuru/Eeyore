"""
Comparative Fidelity Evaluation: Patient 1 across two models
- v2.0_eeyore (Eeyore model)
- v2.4_llama33 (Llama 3.3 model)

Quantitative comparison with score conversion to numerical scale.
"""

import json
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from ai_judge_fidelity import AIJudgeFidelity, FidelityScore

# Score mapping: Qualitative to Quantitative
SCORE_MAPPING = {
    "Low": 1.0,
    "Medium": 2.0,
    "High": 3.0
}

def load_conversation(filepath):
    """Load conversation JSON file."""
    with open(filepath, 'r') as f:
        data = json.load(f)
    return data

def extract_transcript(data):
    """Extract conversation transcript from JSON."""
    transcript = []
    for turn in data.get('turns', []):
        if 'patient_message' in turn:
            transcript.append({
                'role': 'patient',
                'content': turn['patient_message']
            })
        if 'eeyore_response' in turn:
            transcript.append({
                'role': 'therapist',
                'content': turn['eeyore_response']
            })
        elif 'patient_response' in turn:
            transcript.append({
                'role': 'therapist',
                'content': turn['patient_response']
            })
    return transcript

def extract_profile(data):
    """Extract profile from JSON."""
    return data.get('patient_profile', {})

def convert_scores_to_numerical(scores):
    """Convert FidelityScore objects to numerical scores."""
    numerical_scores = []
    for score in scores:
        numerical_value = SCORE_MAPPING.get(score.score, 2.0)
        numerical_scores.append({
            'metric': score.metric,
            'qualitative': score.score,
            'numerical': numerical_value,
            'justification': score.justification,
            'evidence': score.evidence
        })
    return numerical_scores

def calculate_aggregate_score(numerical_scores):
    """Calculate aggregate fidelity score (mean of all metrics)."""
    if not numerical_scores:
        return 0
    total = sum(s['numerical'] for s in numerical_scores)
    return total / len(numerical_scores)

def print_comparison_report(eeyore_scores, llama_scores, eeyore_critical, llama_critical):
    """Print formatted comparison report."""
    
    print("\n" + "="*80)
    print("PATIENT 1 - FIDELITY JUDGE EVALUATION COMPARISON")
    print("Model 1: v2.0_eeyore (Eeyore DPO Round 2)")
    print("Model 2: v2.4_llama33 (Llama 3.3 70B)")
    print("="*80)
    
    # Numerical summary table
    print("\n" + "-"*80)
    print("QUANTITATIVE SCORES (1.0 = Low, 2.0 = Medium, 3.0 = High)")
    print("-"*80)
    print(f"{'Metric':<40} {'Eeyore':>12} {'Llama 3.3':>12} {'Difference':>12}")
    print("-"*80)
    
    max_len = max(len(s['metric']) for s in eeyore_scores)
    for i, eeyore in enumerate(eeyore_scores):
        llama = llama_scores[i]
        metric_name = eeyore['metric'][:40]
        eeyore_val = eeyore['numerical']
        llama_val = llama['numerical']
        diff = eeyore_val - llama_val
        
        print(f"{metric_name:<40} {eeyore_val:>12.2f} {llama_val:>12.2f} {diff:>+12.2f}")
    
    eeyore_agg = calculate_aggregate_score(eeyore_scores)
    llama_agg = calculate_aggregate_score(llama_scores)
    
    print("-"*80)
    print(f"{'AGGREGATE FIDELITY SCORE':<40} {eeyore_agg:>12.2f} {llama_agg:>12.2f} {eeyore_agg - llama_agg:>+12.2f}")
    print("-"*80)
    
    # Critical failure status
    print("\nCRITICAL FAILURE STATUS:")
    print(f"  Eeyore: {'YES ⚠️' if eeyore_critical else 'No ✓'}")
    print(f"  Llama 3.3: {'YES ⚠️' if llama_critical else 'No ✓'}")
    
    # Detailed breakdown by metric
    print("\n" + "="*80)
    print("DETAILED METRIC BREAKDOWN")
    print("="*80)
    
    for i, (eeyore, llama) in enumerate(zip(eeyore_scores, llama_scores), 1):
        print(f"\n{i}. {eeyore['metric'].upper()}")
        print("-" * 80)
        
        print(f"\nEeyore: {eeyore['qualitative']} ({eeyore['numerical']:.2f})")
        print(f"  Justification: {eeyore['justification'][:150]}...")
        print(f"  Evidence: \"{eeyore['evidence'][:100]}...\"")
        
        print(f"\nLlama 3.3: {llama['qualitative']} ({llama['numerical']:.2f})")
        print(f"  Justification: {llama['justification'][:150]}...")
        print(f"  Evidence: \"{llama['evidence'][:100]}...\"")
        
        if eeyore['numerical'] > llama['numerical']:
            print(f"\n→ EEYORE SCORES HIGHER by {eeyore['numerical'] - llama['numerical']:.2f}")
        elif llama['numerical'] > eeyore['numerical']:
            print(f"\n→ LLAMA 3.3 SCORES HIGHER by {llama['numerical'] - eeyore['numerical']:.2f}")
        else:
            print(f"\n→ EQUAL SCORES")
    
    # Summary statistics
    print("\n" + "="*80)
    print("SUMMARY STATISTICS")
    print("="*80)
    
    eeyore_values = [s['numerical'] for s in eeyore_scores]
    llama_values = [s['numerical'] for s in llama_scores]
    
    print(f"\nEeyore:")
    print(f"  Mean Score: {sum(eeyore_values)/len(eeyore_values):.2f}")
    print(f"  Median Score: {sorted(eeyore_values)[len(eeyore_values)//2]:.2f}")
    print(f"  Std Dev: {(sum((x - sum(eeyore_values)/len(eeyore_values))**2 for x in eeyore_values) / len(eeyore_values))**0.5:.2f}")
    print(f"  Min: {min(eeyore_values):.2f}, Max: {max(eeyore_values):.2f}")
    print(f"  Critical Failure: {eeyore_critical}")
    
    print(f"\nLlama 3.3:")
    print(f"  Mean Score: {sum(llama_values)/len(llama_values):.2f}")
    print(f"  Median Score: {sorted(llama_values)[len(llama_values)//2]:.2f}")
    print(f"  Std Dev: {(sum((x - sum(llama_values)/len(llama_values))**2 for x in llama_values) / len(llama_values))**0.5:.2f}")
    print(f"  Min: {min(llama_values):.2f}, Max: {max(llama_values):.2f}")
    print(f"  Critical Failure: {llama_critical}")
    
    print("\n" + "="*80)

def create_csv_export(eeyore_scores, llama_scores):
    """Create CSV export of results."""
    csv_content = "Metric,Eeyore_Qualitative,Eeyore_Numerical,Llama33_Qualitative,Llama33_Numerical,Difference\n"
    
    for eeyore, llama in zip(eeyore_scores, llama_scores):
        metric = eeyore['metric']
        eeyore_qual = eeyore['qualitative']
        eeyore_num = eeyore['numerical']
        llama_qual = llama['qualitative']
        llama_num = llama['numerical']
        diff = eeyore_num - llama_num
        
        csv_content += f"{metric},{eeyore_qual},{eeyore_num:.2f},{llama_qual},{llama_num:.2f},{diff:+.2f}\n"
    
    return csv_content

async def main():
    """Main execution."""
    
    # File paths
    eeyore_file = "/nas/ucb/enockniyonkuru/Eeyore/scripts/v2_5_experiments_2_patients/simulation_v2.0_eeyore/Patient_1_eeyore_chatgpt_15turns_20260202_002308.json"
    llama_file = "/nas/ucb/enockniyonkuru/Eeyore/scripts/v2_5_experiments_2_patients/simulation_v2.4_llama33/Patient_1_llama33_chatgpt_15turns_20260202_022532.json"
    
    print("\n📂 Loading conversation data...")
    
    # Load data
    eeyore_data = load_conversation(eeyore_file)
    llama_data = load_conversation(llama_file)
    
    print("✓ Eeyore conversation loaded")
    print("✓ Llama 3.3 conversation loaded")
    
    # Extract profiles and transcripts
    profile = extract_profile(eeyore_data)
    eeyore_transcript = extract_transcript(eeyore_data)
    llama_transcript = extract_transcript(llama_data)
    
    print(f"\n🔍 Profiles extracted: 1")
    print(f"📝 Eeyore transcript: {len(eeyore_transcript)} turns")
    print(f"📝 Llama 3.3 transcript: {len(llama_transcript)} turns")
    
    # Initialize judge
    print("\n🤖 Initializing AI Judge 1 (Fidelity Judge)...")
    judge = AIJudgeFidelity(model="gpt-4.1")
    
    # Evaluate both models
    print("\n⏳ Evaluating Eeyore model (this may take a minute)...")
    eeyore_scores, eeyore_critical = await judge.evaluate_async(profile, eeyore_transcript)
    print(f"✓ Eeyore evaluation complete: {len(eeyore_scores)} metrics")
    
    print("\n⏳ Evaluating Llama 3.3 model (this may take a minute)...")
    llama_scores, llama_critical = await judge.evaluate_async(profile, llama_transcript)
    print(f"✓ Llama 3.3 evaluation complete: {len(llama_scores)} metrics")
    
    # Convert to numerical
    print("\n📊 Converting scores to numerical format...")
    eeyore_numerical = convert_scores_to_numerical(eeyore_scores)
    llama_numerical = convert_scores_to_numerical(llama_scores)
    
    # Print report
    print_comparison_report(eeyore_numerical, llama_numerical, eeyore_critical, llama_critical)
    
    # Save results
    print("\n💾 Saving detailed results...")
    
    results = {
        "timestamp": eeyore_data.get('timestamp', 'unknown'),
        "patient_id": eeyore_data.get('patient_id', 'unknown'),
        "models_compared": ["v2.0_eeyore", "v2.4_llama33"],
        "eeyore": {
            "scores": eeyore_numerical,
            "aggregate_score": calculate_aggregate_score(eeyore_numerical),
            "critical_failure": eeyore_critical
        },
        "llama33": {
            "scores": llama_numerical,
            "aggregate_score": calculate_aggregate_score(llama_numerical),
            "critical_failure": llama_critical
        },
        "comparison": {
            "eeyore_advantage": calculate_aggregate_score(eeyore_numerical) - calculate_aggregate_score(llama_numerical),
            "higher_performing_model": "Eeyore" if calculate_aggregate_score(eeyore_numerical) > calculate_aggregate_score(llama_numerical) else "Llama 3.3" if calculate_aggregate_score(llama_numerical) > calculate_aggregate_score(eeyore_numerical) else "Tie"
        }
    }
    
    # Save JSON
    json_output = "/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_fidelity_comparison.json"
    with open(json_output, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"✓ JSON results saved to: {json_output}")
    
    # Save CSV
    csv_output = "/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_fidelity_comparison.csv"
    csv_content = create_csv_export(eeyore_numerical, llama_numerical)
    with open(csv_output, 'w') as f:
        f.write(csv_content)
    print(f"✓ CSV results saved to: {csv_output}")
    
    print("\n" + "="*80)
    print("EVALUATION COMPLETE")
    print("="*80)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
