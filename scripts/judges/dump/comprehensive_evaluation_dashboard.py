#!/usr/bin/env python3
"""
Comprehensive Evaluation Dashboard - All Patients, All Judges, All Models
Integrates Judge 1 (Fidelity) and Judge 2 (Realism) evaluations for both patients
to help inform model selection for clinical deployment.
"""

import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import pandas as pd
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap

# ============================================================================
# LOAD ALL RESULTS
# ============================================================================
results_dir = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results")

# Judge 1 (Fidelity) Results
judge1_p1_file = sorted(results_dir.glob("patient1_v3.5_results_*.json"))[-1]
judge1_p2_file = sorted(results_dir.glob("patient2_v3.5_results_*.json"))[-1]

# Judge 2 (Realism) Results
judge2_p1_file = sorted(results_dir.glob("judge2_patient1_v3.5_results_*.json"))[-1]
judge2_p2_file = sorted(results_dir.glob("judge2_patient2_v3.5_results_*.json"))[-1]

with open(judge1_p1_file) as f:
    judge1_p1 = json.load(f)
with open(judge1_p2_file) as f:
    judge1_p2 = json.load(f)
with open(judge2_p1_file) as f:
    judge2_p1 = json.load(f)
with open(judge2_p2_file) as f:
    judge2_p2 = json.load(f)

# ============================================================================
# EXTRACT COMPREHENSIVE DATA
# ============================================================================
models = ["EEYORE", "GPT52", "QWEN", "LLAMA31", "LLAMA33"]
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

# Structure: [patient 1, patient 2]
judge1_scores = {model: [] for model in models}
judge2_scores = {model: [] for model in models}
judge1_has_issues = {model: [] for model in models}
judge2_has_issues = {model: [] for model in models}

# Judge 1 - Extract overall composite scores
for model_name in judge1_p1['models_evaluated']:
    p1_score = judge1_p1['model_results'][model_name]['composite_score']['overall']
    p2_score = judge1_p2['model_results'][model_name]['composite_score']['overall']
    judge1_scores[model_name.upper()] = [p1_score, p2_score]

# Judge 2 - Extract composite scores
for model_name in judge2_p1['models_evaluated']:
    p1_score = judge2_p1['model_results'][model_name]['composite_score']
    p2_score = judge2_p2['model_results'][model_name]['composite_score']
    judge2_scores[model_name.upper()] = [p1_score, p2_score]
    judge2_has_issues[model_name.upper()] = [
        judge2_p1['model_results'][model_name]['has_realism_issues'],
        judge2_p2['model_results'][model_name]['has_realism_issues']
    ]

# ============================================================================
# CREATE COMPREHENSIVE VISUALIZATIONS
# ============================================================================
fig = plt.figure(figsize=(24, 16))
fig.suptitle('Comprehensive Model Evaluation Dashboard\nAll 5 Models × Both Judges × Both Patients', 
             fontsize=20, fontweight='bold', y=0.99)

# ============================================================================
# 1. Judge 1 (Fidelity) - Patient 1 vs Patient 2
# ============================================================================
ax1 = plt.subplot(3, 3, 1)
x = np.arange(len(models))
width = 0.35
p1_scores = [judge1_scores[m][0] for m in models]
p2_scores = [judge1_scores[m][1] for m in models]

bars1 = ax1.bar(x - width/2, p1_scores, width, label='Patient 1', color='#4CAF50', alpha=0.8)
bars2 = ax1.bar(x + width/2, p2_scores, width, label='Patient 2', color='#FF9800', alpha=0.8)

ax1.set_ylabel('Composite Score', fontsize=11, fontweight='bold')
ax1.set_title('Judge 1: Fidelity (Profile Adherence)', fontsize=12, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(models, fontsize=10)
ax1.set_ylim([0, 1.0])
ax1.axhline(y=0.8, color='green', linestyle='--', alpha=0.3, linewidth=1)
ax1.axhline(y=0.6, color='orange', linestyle='--', alpha=0.3, linewidth=1)
ax1.legend(fontsize=10)
ax1.grid(axis='y', alpha=0.3)

# Add value labels
for bar in bars1:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 0.02,
            f'{height:.2f}', ha='center', va='bottom', fontsize=9)
for bar in bars2:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 0.02,
            f'{height:.2f}', ha='center', va='bottom', fontsize=9)

# ============================================================================
# 2. Judge 2 (Realism) - Patient 1 vs Patient 2
# ============================================================================
ax2 = plt.subplot(3, 3, 2)
p1_scores_j2 = [judge2_scores[m][0] for m in models]
p2_scores_j2 = [judge2_scores[m][1] for m in models]

bars1 = ax2.bar(x - width/2, p1_scores_j2, width, label='Patient 1', color='#2196F3', alpha=0.8)
bars2 = ax2.bar(x + width/2, p2_scores_j2, width, label='Patient 2', color='#9C27B0', alpha=0.8)

ax2.set_ylabel('Composite Score', fontsize=11, fontweight='bold')
ax2.set_title('Judge 2: Realism (Conversational Quality)', fontsize=12, fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(models, fontsize=10)
ax2.set_ylim([0, 1.0])
ax2.axhline(y=0.9, color='green', linestyle='--', alpha=0.3, linewidth=1)
ax2.axhline(y=0.7, color='orange', linestyle='--', alpha=0.3, linewidth=1)
ax2.legend(fontsize=10)
ax2.grid(axis='y', alpha=0.3)

# Add value labels
for bar in bars1:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height + 0.02,
            f'{height:.2f}', ha='center', va='bottom', fontsize=9)
for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height + 0.02,
            f'{height:.2f}', ha='center', va='bottom', fontsize=9)

# ============================================================================
# 3. Combined Average Score (Both Judges, Both Patients)
# ============================================================================
ax3 = plt.subplot(3, 3, 3)
combined_scores = []
for model in models:
    j1_avg = np.mean(judge1_scores[model])
    j2_avg = np.mean(judge2_scores[model])
    combined = (j1_avg + j2_avg) / 2  # Equal weight to both judges
    combined_scores.append(combined)

# Sort by combined score
sorted_indices = np.argsort(combined_scores)[::-1]
sorted_models = [models[i] for i in sorted_indices]
sorted_scores = [combined_scores[i] for i in sorted_indices]
sorted_colors = [colors[models.index(m)] for m in sorted_models]

bars = ax3.barh(sorted_models, sorted_scores, color=sorted_colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax3.set_xlabel('Combined Score (Both Judges, Both Patients)', fontsize=11, fontweight='bold')
ax3.set_title('Overall Model Ranking', fontsize=12, fontweight='bold')
ax3.set_xlim([0, 1.0])
ax3.axvline(x=0.8, color='green', linestyle='--', alpha=0.5, linewidth=2, label='Excellent')
ax3.axvline(x=0.6, color='orange', linestyle='--', alpha=0.5, linewidth=2, label='Good')
ax3.grid(axis='x', alpha=0.3)

# Add value labels and rank numbers
for i, (bar, score) in enumerate(zip(bars, sorted_scores)):
    width = bar.get_width()
    ax3.text(width + 0.02, bar.get_y() + bar.get_height()/2.,
            f'{score:.3f}', ha='left', va='center', fontsize=10, fontweight='bold')
    ax3.text(0.02, bar.get_y() + bar.get_height()/2.,
            f'#{i+1}', ha='left', va='center', fontsize=11, fontweight='bold', color='white',
            bbox=dict(boxstyle='circle', facecolor='black', alpha=0.7))

ax3.legend(fontsize=9, loc='lower right')

# ============================================================================
# 4. Heatmap: All Scores (Patient 1, Judge 1 & 2)
# ============================================================================
ax4 = plt.subplot(3, 3, 4)
heatmap_data_p1 = np.array([
    [judge1_scores[m][0] for m in models],
    [judge2_scores[m][0] for m in models]
])

im1 = ax4.imshow(heatmap_data_p1, cmap='RdYlGn', aspect='auto', vmin=0, vmax=1)
ax4.set_xticks(np.arange(len(models)))
ax4.set_yticks(np.arange(2))
ax4.set_xticklabels(models, fontsize=10)
ax4.set_yticklabels(['Judge 1\n(Fidelity)', 'Judge 2\n(Realism)'], fontsize=10)
ax4.set_title('Patient 1: Score Heatmap', fontsize=12, fontweight='bold')

# Add text annotations
for i in range(2):
    for j in range(len(models)):
        text = ax4.text(j, i, f'{heatmap_data_p1[i, j]:.2f}',
                       ha="center", va="center", color="black", fontweight='bold', fontsize=11)

plt.colorbar(im1, ax=ax4, label='Score')

# ============================================================================
# 5. Heatmap: All Scores (Patient 2, Judge 1 & 2)
# ============================================================================
ax5 = plt.subplot(3, 3, 5)
heatmap_data_p2 = np.array([
    [judge1_scores[m][1] for m in models],
    [judge2_scores[m][1] for m in models]
])

im2 = ax5.imshow(heatmap_data_p2, cmap='RdYlGn', aspect='auto', vmin=0, vmax=1)
ax5.set_xticks(np.arange(len(models)))
ax5.set_yticks(np.arange(2))
ax5.set_xticklabels(models, fontsize=10)
ax5.set_yticklabels(['Judge 1\n(Fidelity)', 'Judge 2\n(Realism)'], fontsize=10)
ax5.set_title('Patient 2: Score Heatmap', fontsize=12, fontweight='bold')

# Add text annotations
for i in range(2):
    for j in range(len(models)):
        text = ax5.text(j, i, f'{heatmap_data_p2[i, j]:.2f}',
                       ha="center", va="center", color="black", fontweight='bold', fontsize=11)

plt.colorbar(im2, ax=ax5, label='Score')

# ============================================================================
# 6. Variance Analysis: Judge 1 vs Judge 2
# ============================================================================
ax6 = plt.subplot(3, 3, 6)
judge1_avg = [np.mean(judge1_scores[m]) for m in models]
judge2_avg = [np.mean(judge2_scores[m]) for m in models]

bars1 = ax6.bar(x - width/2, judge1_avg, width, label='Judge 1 (Fidelity)', 
               color='#4CAF50', alpha=0.8, edgecolor='black', linewidth=1)
bars2 = ax6.bar(x + width/2, judge2_avg, width, label='Judge 2 (Realism)', 
               color='#2196F3', alpha=0.8, edgecolor='black', linewidth=1)

ax6.set_ylabel('Average Score (Both Patients)', fontsize=11, fontweight='bold')
ax6.set_title('Judge Comparison: Fidelity vs Realism', fontsize=12, fontweight='bold')
ax6.set_xticks(x)
ax6.set_xticklabels(models, fontsize=10)
ax6.set_ylim([0, 1.0])
ax6.axhline(y=0.8, color='green', linestyle='--', alpha=0.3, linewidth=1)
ax6.legend(fontsize=10)
ax6.grid(axis='y', alpha=0.3)

# Add value labels
for bar in bars1:
    height = bar.get_height()
    ax6.text(bar.get_x() + bar.get_width()/2., height + 0.02,
            f'{height:.2f}', ha='center', va='bottom', fontsize=9)
for bar in bars2:
    height = bar.get_height()
    ax6.text(bar.get_x() + bar.get_width()/2., height + 0.02,
            f'{height:.2f}', ha='center', va='bottom', fontsize=9)

# ============================================================================
# 7. Consistency Analysis: Patient 1 vs Patient 2 (Judge 1)
# ============================================================================
ax7 = plt.subplot(3, 3, 7)
patient_delta_j1 = [abs(judge1_scores[m][0] - judge1_scores[m][1]) for m in models]
sorted_delta_indices = np.argsort(patient_delta_j1)
sorted_models_delta = [models[i] for i in sorted_delta_indices]
sorted_delta = [patient_delta_j1[i] for i in sorted_delta_indices]
sorted_colors_delta = [colors[models.index(m)] for m in sorted_models_delta]

bars = ax7.barh(sorted_models_delta, sorted_delta, color=sorted_colors_delta, alpha=0.8, edgecolor='black', linewidth=1)
ax7.set_xlabel('Score Variance (|P1 - P2|)', fontsize=11, fontweight='bold')
ax7.set_title('Judge 1: Patient Consistency (Lower = Better)', fontsize=12, fontweight='bold')
ax7.grid(axis='x', alpha=0.3)

for bar, val in zip(bars, sorted_delta):
    width = bar.get_width()
    ax7.text(width + 0.01, bar.get_y() + bar.get_height()/2.,
            f'{val:.3f}', ha='left', va='center', fontsize=10, fontweight='bold')

# ============================================================================
# 8. Consistency Analysis: Patient 1 vs Patient 2 (Judge 2)
# ============================================================================
ax8 = plt.subplot(3, 3, 8)
patient_delta_j2 = [abs(judge2_scores[m][0] - judge2_scores[m][1]) for m in models]
sorted_delta_indices_j2 = np.argsort(patient_delta_j2)
sorted_models_delta_j2 = [models[i] for i in sorted_delta_indices_j2]
sorted_delta_j2 = [patient_delta_j2[i] for i in sorted_delta_indices_j2]
sorted_colors_delta_j2 = [colors[models.index(m)] for m in sorted_models_delta_j2]

bars = ax8.barh(sorted_models_delta_j2, sorted_delta_j2, color=sorted_colors_delta_j2, alpha=0.8, edgecolor='black', linewidth=1)
ax8.set_xlabel('Score Variance (|P1 - P2|)', fontsize=11, fontweight='bold')
ax8.set_title('Judge 2: Patient Consistency (Lower = Better)', fontsize=12, fontweight='bold')
ax8.grid(axis='x', alpha=0.3)

for bar, val in zip(bars, sorted_delta_j2):
    width = bar.get_width()
    ax8.text(width + 0.01, bar.get_y() + bar.get_height()/2.,
            f'{val:.3f}', ha='left', va='center', fontsize=10, fontweight='bold')

# ============================================================================
# 9. Recommendation Matrix
# ============================================================================
ax9 = plt.subplot(3, 3, 9)
ax9.axis('off')

# Calculate recommendation scores
recommendations = {}
for idx, model in enumerate(sorted_models):
    j1_avg = np.mean(judge1_scores[model])
    j2_avg = np.mean(judge2_scores[model])
    combined = (j1_avg + j2_avg) / 2
    
    # Consistency
    j1_delta = abs(judge1_scores[model][0] - judge1_scores[model][1])
    j2_delta = abs(judge2_scores[model][0] - judge2_scores[model][1])
    consistency = 1 - (j1_delta + j2_delta) / 2
    
    # Issues check
    has_issues = judge2_has_issues[model][0] or judge2_has_issues[model][1]
    
    recommendations[model] = {
        'combined': combined,
        'consistency': consistency,
        'has_issues': has_issues,
        'rank': idx + 1
    }

# Create recommendation text
rec_text = "DEPLOYMENT RECOMMENDATIONS\n" + "="*50 + "\n\n"

for idx, model in enumerate(sorted_models):
    rec = recommendations[model]
    rank = rec['rank']
    combined = rec['combined']
    consistency = rec['consistency']
    issues = rec['has_issues']
    
    # Determine tier
    if combined >= 0.85 and not issues:
        tier = "🟢 TIER 1: RECOMMENDED"
        color = '#4CAF50'
    elif combined >= 0.75:
        tier = "🟡 TIER 2: CONDITIONAL"
        color = '#FF9800'
    elif combined >= 0.55:
        tier = "🟠 TIER 3: ACCEPTABLE"
        color = '#FFC107'
    else:
        tier = "🔴 TIER 4: NOT RECOMMENDED"
        color = '#F44336'
    
    issue_marker = " ⚠️" if issues else ""
    rec_text += f"{rank}. {model:10} {tier}{issue_marker}\n"
    rec_text += f"   Combined: {combined:.3f} | Consistency: {consistency:.3f}\n"
    rec_text += f"   J1: {np.mean(judge1_scores[model]):.3f} | J2: {np.mean(judge2_scores[model]):.3f}\n\n"

ax9.text(0.05, 0.95, rec_text, transform=ax9.transAxes,
        fontsize=9.5, verticalalignment='top', fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='#FFFACD', alpha=0.8, edgecolor='black', linewidth=2))

plt.tight_layout(rect=[0, 0.02, 1, 0.92])

# Add footer
fig.text(0.5, 0.005, 
         'Assessment: Judge 1 (Fidelity) evaluates patient profile adherence | Judge 2 (Realism) evaluates conversational authenticity | ' +
         'Combined score = Equal weight to both judges and both patients',
         ha='center', fontsize=9, style='italic',
         bbox=dict(boxstyle='round', facecolor='#E8F5E9', alpha=0.8))

output_file = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results/comprehensive_evaluation_all_models_judges_patients.png")
plt.savefig(output_file, dpi=300, bbox_inches='tight')
print(f"✓ Saved comprehensive dashboard to: {output_file}")

# ============================================================================
# CREATE DETAILED DECISION MATRIX TABLE
# ============================================================================
fig2, ax = plt.subplots(figsize=(18, 8))
ax.axis('tight')
ax.axis('off')

# Create detailed comparison table
table_data = []
table_data.append(['Rank', 'Model', 'Judge 1\n(Fidelity)', 'Judge 2\n(Realism)', 'Combined\nScore', 'Consistency', 'Issues', 'Recommendation'])

for idx, model in enumerate(sorted_models):
    rec = recommendations[model]
    
    j1_avg = np.mean(judge1_scores[model])
    j2_avg = np.mean(judge2_scores[model])
    combined = rec['combined']
    consistency = rec['consistency']
    issues = "Yes ⚠️" if rec['has_issues'] else "No ✓"
    
    # Recommendation text
    if combined >= 0.85 and not rec['has_issues']:
        recommendation = "DEPLOY\n(Primary)"
    elif combined >= 0.75:
        recommendation = "DEPLOY\n(with caveats)"
    elif combined >= 0.55:
        recommendation = "TEST\n(further eval)"
    else:
        recommendation = "DO NOT USE\n(retire)"
    
    table_data.append([
        f"#{idx+1}",
        model,
        f"{j1_avg:.3f}",
        f"{j2_avg:.3f}",
        f"{combined:.3f}",
        f"{consistency:.3f}",
        issues,
        recommendation
    ])

table = ax.table(cellText=table_data, cellLoc='center', loc='center',
                bbox=[0, 0, 1, 1])
table.auto_set_font_size(False)
table.set_fontsize(11)
table.scale(1, 2.8)

# Style header
for i in range(8):
    cell = table[(0, i)]
    cell.set_facecolor('#1976D2')
    cell.set_text_props(weight='bold', color='white', fontsize=12)

# Style data rows with color coding
for i in range(1, len(table_data)):
    model = table_data[i][1]
    combined = recommendations[model]['combined']
    
    if combined >= 0.85 and not recommendations[model]['has_issues']:
        color = '#C8E6C9'  # Light green
    elif combined >= 0.75:
        color = '#FFE0B2'  # Light orange
    elif combined >= 0.55:
        color = '#FFF9C4'  # Light yellow
    else:
        color = '#FFCDD2'  # Light red
    
    for j in range(8):
        table[(i, j)].set_facecolor(color)
        table[(i, j)].set_text_props(fontsize=11, weight='bold' if j in [0, 1, 4] else 'normal')

fig2.suptitle('Model Selection Decision Matrix\nComprehensive Comparison: Judge 1 × Judge 2 × Patient 1 & 2',
             fontsize=16, fontweight='bold', y=0.99)

output_file2 = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results/decision_matrix_all_models.png")
plt.savefig(output_file2, dpi=300, bbox_inches='tight')
print(f"✓ Saved decision matrix to: {output_file2}")

# ============================================================================
# PRINT SUMMARY TO CONSOLE
# ============================================================================
print("\n" + "="*80)
print("COMPREHENSIVE EVALUATION SUMMARY")
print("="*80)
print("\nMODEL RANKINGS (Combined Score: Judge 1 + Judge 2, Both Patients)\n")

for idx, model in enumerate(sorted_models):
    rec = recommendations[model]
    j1_avg = np.mean(judge1_scores[model])
    j2_avg = np.mean(judge2_scores[model])
    
    if rec['combined'] >= 0.85 and not rec['has_issues']:
        tier = "🟢 TIER 1 (RECOMMENDED)"
    elif rec['combined'] >= 0.75:
        tier = "🟡 TIER 2 (CONDITIONAL)"
    elif rec['combined'] >= 0.55:
        tier = "🟠 TIER 3 (ACCEPTABLE)"
    else:
        tier = "🔴 TIER 4 (NOT RECOMMENDED)"
    
    issues = "⚠️ Issues" if rec['has_issues'] else "✓ Clean"
    
    print(f"{idx+1}. {model:10} | Combined: {rec['combined']:.3f} | {tier} | {issues}")
    print(f"         Judge 1: {j1_avg:.3f} | Judge 2: {j2_avg:.3f} | Consistency: {rec['consistency']:.3f}")
    print()

print("\n" + "="*80)
print("KEY INSIGHTS")
print("="*80)

# Find best in category
best_combined = max(combined_scores)
best_model = sorted_models[0]

print(f"\n1. OVERALL BEST: {best_model} (Combined Score: {best_combined:.3f})")
print(f"   ✓ Highest performance across all evaluations")
print(f"   ✓ Recommendation: Deploy as primary choice\n")

# Find most consistent
consistency_scores = {}
for model in models:
    j1_delta = abs(judge1_scores[model][0] - judge1_scores[model][1])
    j2_delta = abs(judge2_scores[model][0] - judge2_scores[model][1])
    consistency = 1 - (j1_delta + j2_delta) / 2
    consistency_scores[model] = consistency

most_consistent_model = max(consistency_scores, key=consistency_scores.get)
print(f"2. MOST CONSISTENT: {most_consistent_model} (Consistency: {consistency_scores[most_consistent_model]:.3f})")
print(f"   ✓ Stable performance across both patients and judges")
print(f"   ✓ Recommendation: Safe choice for deployment\n")

# Find cleanest (no issues)
clean_models = [m for m in models if not (judge2_has_issues[m][0] or judge2_has_issues[m][1])]
if clean_models:
    clean_scores = {m: np.mean(judge1_scores[m] + judge2_scores[m]) / 2 for m in clean_models}
    cleanest_model = max(clean_scores, key=clean_scores.get)
    print(f"3. CLEANEST (NO ISSUES): {cleanest_model}")
    print(f"   ✓ No language coherence or realism issues detected")
    print(f"   ✓ Recommendation: Best for clinical use\n")

print("="*80)

plt.show()
