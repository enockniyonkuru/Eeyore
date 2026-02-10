#!/usr/bin/env python3
"""
Combined Judge Evaluation
Aggregates Judge1 (Profile Fidelity) and Judge2 (Conversational Realism)
Across all 3 models and 10 patients for comprehensive analysis.
"""

import json
import csv
import sys
from pathlib import Path
from collections import defaultdict

# Setup paths
judge1_dir = Path(__file__).parent / "judge1"
judge2_dir = Path(__file__).parent / "judge2"
results_dir = Path(__file__).parent / "combined_evaluation"
results_dir.mkdir(exist_ok=True)

print("="*80)
print("COMBINED JUDGE EVALUATION")
print("="*80+ "\n")

# ============================================================================
# LOAD JUDGE1 AND JUDGE2 RESULTS
# ============================================================================

print("📂 Loading Judge1 (Fidelity) results...")
with open(judge1_dir / "results" / "judge1_all_results.json", 'r') as f:
    judge1_data = json.load(f)

print("📂 Loading Judge2 (Realism) results...")
with open(judge2_dir / "results" / "judge2_all_results.json", 'r') as f:
    judge2_data = json.load(f)

# Normalize model names for consistency
# Judge1 uses lowercase keys, Judge2 uses proper case
model_mapping = {
    'eeyore': 'Eeyore',
    'gpt52': 'GPT-5.2',
    'llama31': 'Llama 3.1 70B'
}

# ============================================================================
# COMBINE RESULTS
# ============================================================================

print("\n📊 Combining results across both judges...\n")

combined_results = {}
combined_rows = []

for judge1_model_key in sorted(judge1_data.keys()):
    # Map Judge1 key to Judge2 key format
    model_name = model_mapping[judge1_model_key]
    combined_results[model_name] = {}
    
    # Judge1 has patients nested under 'patients' key
    judge1_patients = judge1_data[judge1_model_key].get('patients', {})
    
    # Judge2 has patients directly in model dict
    judge2_patients = judge2_data[model_name]
    
    for patient_num in range(1, 11):  # Patients 1-10
        patient_num_str = str(patient_num)  # Judge1 uses '1', '2', etc.
        patient_key = f"Patient_{patient_num}"  # Judge2 uses 'Patient_1', 'Patient_2', etc.
        
        # Get Judge1 data
        j1 = judge1_patients.get(patient_num_str, {})
        j1_scores = j1.get('composite_score', {})  # Judge1 stores metrics under composite_score
        
        # Get Judge2 data
        j2 = judge2_patients.get(patient_key, {})
        
        # Combine results
        combined = {
            'model': model_name,
            'patient': patient_key,
            'judge1_overall': j1_scores.get('overall', 0),
            'judge1_language': j1_scores.get('language_coherence', 0),
            'judge1_engagement': j1_scores.get('engagement_quality', 0),
            'judge1_fidelity': j1_scores.get('profile_fidelity', 0),
            'judge1_recommendation': j1_scores.get('recommendation', 'N/A'),
            'judge2_overall': j2.get('overall_score', 0),
            'judge2_coherence': j2.get('coherence', 0),
            'judge2_realism': j2.get('realism', 0),
            'judge2_emotional': j2.get('emotional_consistency', 0),
            'judge2_recommendation': j2.get('recommendation', 'N/A'),
        }
        
        # Calculate agreement/correlation
        # Simple correlation: how similar are overall scores?
        score_diff = abs(combined['judge1_overall'] - combined['judge2_overall'])
        if score_diff < 0.15:
            judge_agreement = "HIGH"
        elif score_diff < 0.30:
            judge_agreement = "MEDIUM"
        else:
            judge_agreement = "LOW"
        
        combined['judge_agreement'] = judge_agreement
        combined['score_difference'] = score_diff
        
        combined_results[model_name][patient_key] = combined
        combined_rows.append(combined)

# ============================================================================
# SAVE COMBINED CSV
# ============================================================================

csv_path = results_dir / "combined_evaluation_all_results.csv"
csv_cols = [
    'model', 'patient',
    'judge1_overall', 'judge1_language', 'judge1_engagement', 'judge1_fidelity',
    'judge2_overall', 'judge2_coherence', 'judge2_realism', 'judge2_emotional',
    'judge_agreement', 'score_difference',
    'judge1_recommendation', 'judge2_recommendation'
]

with open(csv_path, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=csv_cols)
    writer.writeheader()
    for row in combined_rows:
        writer.writerow({col: row.get(col, '') for col in csv_cols})

print(f"✓ Saved combined CSV: {csv_path}")

# ============================================================================
# SAVE COMBINED JSON
# ============================================================================

json_path = results_dir / "combined_evaluation_all_results.json"
with open(json_path, 'w') as f:
    json.dump(combined_results, f, indent=2)

print(f"✓ Saved combined JSON: {json_path}")

# ============================================================================
# GENERATE COMPARISON REPORT
# ============================================================================

report_path = results_dir / "COMBINED_COMPARISON_REPORT.md"

with open(report_path, 'w') as f:
    f.write("# Combined Judge Evaluation Report\n\n")
    f.write("**Evaluating:** 3 Models × 10 Patients = 30 Conversations\n\n")
    f.write("- **Judge1 (Profile Fidelity)**: Measures how well the simulated patient maintains expected profile characteristics\n")
    f.write("- **Judge2 (Conversational Realism)**: Measures how realistically the patient communicates in the conversation\n\n")
    
    # ========================================
    # OVERALL STATISTICS
    # ========================================
    f.write("## Overall Statistics\n\n")
    
    j1_scores = [r['judge1_overall'] for r in combined_rows]
    j2_scores = [r['judge2_overall'] for r in combined_rows]
    
    f.write(f"**Judge1 (Fidelity)**\n")
    f.write(f"- Average: {sum(j1_scores)/len(j1_scores):.3f}\n")
    f.write(f"- Range: {min(j1_scores):.3f} - {max(j1_scores):.3f}\n")
    f.write(f"- Std Dev: {(sum((x - sum(j1_scores)/len(j1_scores))**2 for x in j1_scores) / len(j1_scores))**0.5:.3f}\n\n")
    
    f.write(f"**Judge2 (Realism)**\n")
    f.write(f"- Average: {sum(j2_scores)/len(j2_scores):.3f}\n")
    f.write(f"- Range: {min(j2_scores):.3f} - {max(j2_scores):.3f}\n")
    f.write(f"- Std Dev: {(sum((x - sum(j2_scores)/len(j2_scores))**2 for x in j2_scores) / len(j2_scores))**0.5:.3f}\n\n")
    
    # ========================================
    # JUDGE AGREEMENT ANALYSIS
    # ========================================
    f.write("## Judge Agreement Analysis\n\n")
    
    agreement_counts = defaultdict(int)
    for row in combined_rows:
        agreement_counts[row['judge_agreement']] += 1
    
    f.write("How often do Judge1 and Judge2 agree on quality?\n\n")
    for level in ["HIGH", "MEDIUM", "LOW"]:
        count = agreement_counts[level]
        pct = (count / len(combined_rows)) * 100
        f.write(f"- **{level}** agreement: {count}/30 ({pct:.1f}%)\n")
    
    f.write("\n(HIGH = score difference < 0.15, MEDIUM = < 0.30, LOW = ≥ 0.30)\n\n")
    
    # ========================================
    # MODEL COMPARISON
    # ========================================
    f.write("## Model Performance Comparison\n\n")
    
    by_model_j1 = defaultdict(list)
    by_model_j2 = defaultdict(list)
    
    for row in combined_rows:
        by_model_j1[row['model']].append(row['judge1_overall'])
        by_model_j2[row['model']].append(row['judge2_overall'])
    
    f.write("| Model | Judge1 Avg | Judge2 Avg | Difference |\n")
    f.write("|-------|-----------|-----------|----------|\n")
    
    for model in sorted(by_model_j1.keys()):
        j1_avg = sum(by_model_j1[model]) / len(by_model_j1[model])
        j2_avg = sum(by_model_j2[model]) / len(by_model_j2[model])
        diff = j2_avg - j1_avg
        f.write(f"| {model} | {j1_avg:.3f} | {j2_avg:.3f} | {diff:+.3f} |\n")
    
    f.write("\n")
    
    # ========================================
    # KEY FINDINGS
    # ========================================
    f.write("## Key Findings\n\n")
    
    # Find best and worst performers
    best_j1 = max(combined_rows, key=lambda x: x['judge1_overall'])
    worst_j1 = min(combined_rows, key=lambda x: x['judge1_overall'])
    best_j2 = max(combined_rows, key=lambda x: x['judge2_overall'])
    worst_j2 = min(combined_rows, key=lambda x: x['judge2_overall'])
    
    f.write("**Fidelity (Judge1)**\n")
    f.write(f"- Best: {best_j1['model']} {best_j1['patient']} ({best_j1['judge1_overall']:.3f})\n")
    f.write(f"- Worst: {worst_j1['model']} {worst_j1['patient']} ({worst_j1['judge1_overall']:.3f})\n\n")
    
    f.write("**Realism (Judge2)**\n")
    f.write(f"- Best: {best_j2['model']} {best_j2['patient']} ({best_j2['judge2_overall']:.3f})\n")
    f.write(f"- Worst: {worst_j2['model']} {worst_j2['patient']} ({worst_j2['judge2_overall']:.3f})\n\n")
    
    # Count recommendations
    f.write("**Quality Distribution**\n\n")
    
    j1_recommended = sum(1 for r in combined_rows if 'RECOMMENDED' in r['judge1_recommendation'])
    j2_acceptable = sum(1 for r in combined_rows if 'ACCEPTABLE' in r['judge2_recommendation'])
    
    f.write(f"- Judge1 RECOMMENDED: {j1_recommended}/30 ({j1_recommended/30*100:.1f}%)\n")
    f.write(f"- Judge2 ACCEPTABLE+: {j2_acceptable}/30 ({j2_acceptable/30*100:.1f}%)\n\n")
    
    # ========================================
    # DETAILED RESULTS TABLE
    # ========================================
    f.write("## Detailed Results by Model and Patient\n\n")
    
    current_model = None
    for row in sorted(combined_rows, key=lambda x: (x['model'], x['patient'])):
        if row['model'] != current_model:
            current_model = row['model']
            f.write(f"\n### {current_model}\n\n")
            f.write("| Patient | Judge1 | Judge2 | Diff | Agree | J1 Rec | J2 Rec |\n")
            f.write("|---------|--------|--------|------|-------|--------|--------|\n")
        
        j1_rec = row['judge1_recommendation'].split(' - ')[0] if ' - ' in row['judge1_recommendation'] else row['judge1_recommendation'][:4]
        j2_rec = row['judge2_recommendation'].split(' - ')[0] if ' - ' in row['judge2_recommendation'] else row['judge2_recommendation'][:4]
        
        f.write(f"| {row['patient']} | {row['judge1_overall']:.3f} | {row['judge2_overall']:.3f} | {row['score_difference']:+.3f} | {row['judge_agreement']:6s} | {j1_rec:6s} | {j2_rec:6s} |\n")

print(f"✓ Saved comparison report: {report_path}")

# ============================================================================
# SUMMARY STATS
# ============================================================================

print(f"\n{'='*80}")
print("COMBINED EVALUATION SUMMARY")
print(f"{'='*80}\n")

print(f"Total evaluations: 30 (10 patients × 3 models)\n")

print("Judge1 (Fidelity) Statistics:")
print(f"  Average: {sum(j1_scores)/len(j1_scores):.3f}")
print(f"  Range: {min(j1_scores):.3f} - {max(j1_scores):.3f}\n")

print("Judge2 (Realism) Statistics:")
print(f"  Average: {sum(j2_scores)/len(j2_scores):.3f}")
print(f"  Range: {min(j2_scores):.3f} - {max(j2_scores):.3f}\n")

agreement_counts = defaultdict(int)
for row in combined_rows:
    agreement_counts[row['judge_agreement']] += 1

print("Judge Agreement:")
for level in ["HIGH", "MEDIUM", "LOW"]:
    count = agreement_counts[level]
    print(f"  {level}: {count}/30 ({count/30*100:.1f}%)")

print(f"\n✓ All results saved to: {results_dir}/\n")

# ============================================================================
# MODEL COMPARISON TABLE
# ============================================================================

print(f"\nModel Performance Summary:\n")
print(f"{'Model':<20} {'Judge1 Avg':<15} {'Judge2 Avg':<15} {'Difference':<12}")
print(f"{'-'*62}")

by_model_j1 = defaultdict(list)
by_model_j2 = defaultdict(list)

for row in combined_rows:
    by_model_j1[row['model']].append(row['judge1_overall'])
    by_model_j2[row['model']].append(row['judge2_overall'])

for model in sorted(by_model_j1.keys()):
    j1_avg = sum(by_model_j1[model]) / len(by_model_j1[model])
    j2_avg = sum(by_model_j2[model]) / len(by_model_j2[model])
    diff = j2_avg - j1_avg
    diff_str = f"{diff:+.3f}"
    print(f"{model:<20} {j1_avg:<15.3f} {j2_avg:<15.3f} {diff_str:<12}")

print(f"\n{'='*80}\n")
