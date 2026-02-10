#!/usr/bin/env python3
"""
Aggregate visualization for Judge 1 (Fidelity) v3.5 rolling window results
Compares Patient 1 and Patient 2 across all 5 models
"""

import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import pandas as pd

# Load results for both patients - use latest results files
results_dir = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results")
patient1_files = sorted(results_dir.glob("patient1_v3.5_results_*.json"))
patient2_files = sorted(results_dir.glob("patient2_v3.5_results_*.json"))

patient1_file = patient1_files[-1]
patient2_file = patient2_files[-1]

with open(patient1_file, 'r') as f:
    data_p1 = json.load(f)

with open(patient2_file, 'r') as f:
    data_p2 = json.load(f)

# Extract and organize data
models = []
p1_overall = []
p1_fidelity = []
p1_language = []
p1_engagement = []
p2_overall = []
p2_fidelity = []
p2_language = []
p2_engagement = []

all_models = data_p1['models_evaluated']
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
model_colors = {m.upper(): c for m, c in zip(all_models, colors)}

for model_name in all_models:
    model_upper = model_name.upper()
    models.append(model_upper)
    
    # Patient 1 data
    result_p1 = data_p1['model_results'][model_name]
    scores_p1 = result_p1['composite_score']
    p1_overall.append(scores_p1['overall'])
    p1_fidelity.append(scores_p1['profile_fidelity'])
    p1_language.append(max(0, scores_p1['language_coherence']))
    p1_engagement.append(scores_p1['engagement_quality'])
    
    # Patient 2 data
    result_p2 = data_p2['model_results'][model_name]
    scores_p2 = result_p2['composite_score']
    p2_overall.append(scores_p2['overall'])
    p2_fidelity.append(scores_p2['profile_fidelity'])
    p2_language.append(max(0, scores_p2['language_coherence']))
    p2_engagement.append(scores_p2['engagement_quality'])

# Create main comparison figure
fig = plt.figure(figsize=(22, 14))
fig.suptitle('Judge 1 - Fidelity Evaluation Results (v3.5 Rolling Window)\nAggregate: Patient 1 vs Patient 2', 
             fontsize=18, fontweight='bold', y=0.96)

# ============================================================================
# 1. Overall Composite Scores - Side by Side
# ============================================================================
ax1 = plt.subplot(2, 3, 1)
x = np.arange(len(models))
width = 0.35

bars1 = ax1.bar(x - width/2, p1_overall, width, label='Patient 1', color='#4472C4', alpha=0.8, edgecolor='black', linewidth=1.5)
bars2 = ax1.bar(x + width/2, p2_overall, width, label='Patient 2', color='#ED7D31', alpha=0.8, edgecolor='black', linewidth=1.5)

ax1.set_ylabel('Score', fontsize=12, fontweight='bold')
ax1.set_title('Overall Composite Score Comparison', fontsize=13, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(models)
ax1.set_ylim([0, 1.0])
ax1.axhline(y=0.8, color='green', linestyle='--', alpha=0.5, label='Recommended (0.8)')
ax1.axhline(y=0.6, color='orange', linestyle='--', alpha=0.5, label='Acceptable (0.6)')
ax1.legend(fontsize=9)
ax1.grid(axis='y', alpha=0.3)

# Add value labels
for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                f'{height:.2f}', ha='center', va='bottom', fontsize=9)

# ============================================================================
# 2. Profile Fidelity - Side by Side
# ============================================================================
ax2 = plt.subplot(2, 3, 2)
bars1 = ax2.bar(x - width/2, p1_fidelity, width, label='Patient 1', color='#4472C4', alpha=0.8, edgecolor='black', linewidth=1.5)
bars2 = ax2.bar(x + width/2, p2_fidelity, width, label='Patient 2', color='#ED7D31', alpha=0.8, edgecolor='black', linewidth=1.5)

ax2.set_ylabel('Score', fontsize=12, fontweight='bold')
ax2.set_title('Profile Fidelity Comparison', fontsize=13, fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(models)
ax2.set_ylim([0, 1.0])
ax2.legend(fontsize=9)
ax2.grid(axis='y', alpha=0.3)

for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                f'{height:.2f}', ha='center', va='bottom', fontsize=9)

# ============================================================================
# 3. Engagement Quality - Side by Side
# ============================================================================
ax3 = plt.subplot(2, 3, 3)
bars1 = ax3.bar(x - width/2, p1_engagement, width, label='Patient 1', color='#4472C4', alpha=0.8, edgecolor='black', linewidth=1.5)
bars2 = ax3.bar(x + width/2, p2_engagement, width, label='Patient 2', color='#ED7D31', alpha=0.8, edgecolor='black', linewidth=1.5)

ax3.set_ylabel('Score', fontsize=12, fontweight='bold')
ax3.set_title('Engagement Quality Comparison', fontsize=13, fontweight='bold')
ax3.set_xticks(x)
ax3.set_xticklabels(models)
ax3.set_ylim([0, 1.05])
ax3.legend(fontsize=9)
ax3.grid(axis='y', alpha=0.3)

for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                f'{height:.2f}', ha='center', va='bottom', fontsize=9)

# ============================================================================
# 4. Model Consistency Across Patients
# ============================================================================
ax4 = plt.subplot(2, 3, 4)

# Calculate difference for each model
differences = [abs(p1 - p2) for p1, p2 in zip(p1_overall, p2_overall)]
colors_consistency = ['#2ecc71' if d < 0.1 else '#f39c12' if d < 0.2 else '#e74c3c' for d in differences]

bars = ax4.bar(models, differences, color=colors_consistency, alpha=0.8, edgecolor='black', linewidth=1.5)
ax4.set_ylabel('Absolute Difference', fontsize=12, fontweight='bold')
ax4.set_title('Model Consistency (Score Difference)', fontsize=13, fontweight='bold')
ax4.set_ylim([0, max(differences) * 1.2])
ax4.grid(axis='y', alpha=0.3)
ax4.axhline(y=0.1, color='green', linestyle=':', alpha=0.5, label='Highly Consistent (< 0.1)')
ax4.axhline(y=0.2, color='orange', linestyle=':', alpha=0.5, label='Moderately Consistent (< 0.2)')
ax4.legend(fontsize=8)

for bar, diff in zip(bars, differences):
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height + 0.01,
            f'{diff:.3f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# ============================================================================
# 5. Average Performance by Model
# ============================================================================
ax5 = plt.subplot(2, 3, 5)

avg_scores = [(p1 + p2) / 2 for p1, p2 in zip(p1_overall, p2_overall)]
colors_performance = ['#2ecc71' if s >= 0.8 else '#f39c12' if s >= 0.6 else '#e74c3c' for s in avg_scores]

bars = ax5.bar(models, avg_scores, color=colors_performance, alpha=0.8, edgecolor='black', linewidth=1.5)
ax5.set_ylabel('Average Score', fontsize=12, fontweight='bold')
ax5.set_title('Average Performance (Both Patients)', fontsize=13, fontweight='bold')
ax5.set_ylim([0, 1.0])
ax5.axhline(y=0.8, color='green', linestyle='--', alpha=0.5, label='Recommended (0.8)')
ax5.axhline(y=0.6, color='orange', linestyle='--', alpha=0.5, label='Acceptable (0.6)')
ax5.legend(fontsize=9)
ax5.grid(axis='y', alpha=0.3)

for bar, avg in zip(bars, avg_scores):
    height = bar.get_height()
    ax5.text(bar.get_x() + bar.get_width()/2., height + 0.02,
            f'{avg:.3f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# ============================================================================
# 6. Summary Statistics
# ============================================================================
ax6 = plt.subplot(2, 3, 6)
ax6.axis('tight')
ax6.axis('off')

summary_text = "AGGREGATE SUMMARY\n"
summary_text += "=" * 45 + "\n\n"
summary_text += "PATIENT 1 METRICS:\n"
summary_text += f"  Mean Score: {np.mean(p1_overall):.3f}\n"
summary_text += f"  Median Score: {np.median(p1_overall):.3f}\n"
summary_text += f"  Std Dev: {np.std(p1_overall):.3f}\n"
summary_text += f"  Recommended: {sum(1 for s in p1_overall if s >= 0.8)}/5\n\n"

summary_text += "PATIENT 2 METRICS:\n"
summary_text += f"  Mean Score: {np.mean(p2_overall):.3f}\n"
summary_text += f"  Median Score: {np.median(p2_overall):.3f}\n"
summary_text += f"  Std Dev: {np.std(p2_overall):.3f}\n"
summary_text += f"  Recommended: {sum(1 for s in p2_overall if s >= 0.8)}/5\n\n"

summary_text += "BEST PERFORMING MODELS:\n"
best_idx = np.argmax(avg_scores)
summary_text += f"  {models[best_idx]}: {avg_scores[best_idx]:.3f}\n"
second_best_idx = sorted(range(len(avg_scores)), key=lambda i: avg_scores[i], reverse=True)[1]
summary_text += f"  {models[second_best_idx]}: {avg_scores[second_best_idx]:.3f}\n\n"

summary_text += "MODEL CONSISTENCY:\n"
consistent = sum(1 for d in differences if d < 0.1)
summary_text += f"  Highly Consistent: {consistent}/5\n"
summary_text += f"  Avg Difference: {np.mean(differences):.3f}\n"

ax6.text(0.05, 0.95, summary_text, transform=ax6.transAxes,
        fontsize=10, verticalalignment='top', fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.7))

plt.tight_layout(rect=[0, 0, 1, 0.93])

# Save figure
output_file = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results/judge1_v3.5_aggregate_patients.png")
plt.savefig(output_file, dpi=300, bbox_inches='tight')
print(f"✓ Saved aggregate visualization to: {output_file}")

# ============================================================================
# Create detailed patient comparison with radar charts
# ============================================================================
fig2, axes = plt.subplots(1, 2, figsize=(16, 8), subplot_kw=dict(projection='polar'))
fig2.suptitle('Judge 1 - Multi-Dimensional Comparison by Patient (v3.5)', 
              fontsize=16, fontweight='bold', y=0.98)

categories = ['Overall', 'Fidelity', 'Language', 'Engagement']
num_vars = len(categories)
angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
angles += angles[:1]

# Patient 1 radar
ax = axes[0]
for idx, model in enumerate(models):
    values = [p1_overall[idx], p1_fidelity[idx], p1_language[idx], p1_engagement[idx]]
    values += values[:1]
    ax.plot(angles, values, 'o-', linewidth=2, label=model, color=colors[idx], markersize=6)
    ax.fill(angles, values, alpha=0.15, color=colors[idx])

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=11)
ax.set_ylim(0, 1.0)
ax.set_title('Patient 1 - All Models', fontsize=13, fontweight='bold', pad=20)
ax.grid(True, alpha=0.3)
ax.legend(loc='upper right', bbox_to_anchor=(1.2, 1.1), fontsize=10)

# Patient 2 radar
ax = axes[1]
for idx, model in enumerate(models):
    values = [p2_overall[idx], p2_fidelity[idx], p2_language[idx], p2_engagement[idx]]
    values += values[:1]
    ax.plot(angles, values, 'o-', linewidth=2, label=model, color=colors[idx], markersize=6)
    ax.fill(angles, values, alpha=0.15, color=colors[idx])

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=11)
ax.set_ylim(0, 1.0)
ax.set_title('Patient 2 - All Models', fontsize=13, fontweight='bold', pad=20)
ax.grid(True, alpha=0.3)
ax.legend(loc='upper right', bbox_to_anchor=(1.2, 1.1), fontsize=10)

plt.tight_layout()
output_file2 = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results/judge1_v3.5_radar_patients.png")
plt.savefig(output_file2, dpi=300, bbox_inches='tight')
print(f"✓ Saved radar comparison to: {output_file2}")

# ============================================================================
# Create detailed cross-patient analysis
# ============================================================================
fig3, axes = plt.subplots(2, 3, figsize=(18, 10))
fig3.suptitle('Judge 1 - Detailed Cross-Patient Analysis (v3.5)', 
              fontsize=16, fontweight='bold', y=0.96)

# 1. Overall Score Distribution
ax = axes[0, 0]
ax.scatter(p1_overall, p2_overall, s=200, c=range(len(models)), cmap='tab10', alpha=0.7, edgecolors='black', linewidth=2)
for i, model in enumerate(models):
    ax.annotate(model, (p1_overall[i], p2_overall[i]), fontsize=9, fontweight='bold', 
               ha='center', va='center')
ax.plot([0, 1], [0, 1], 'k--', alpha=0.3, label='Perfect Correlation')
ax.set_xlabel('Patient 1 Score', fontsize=11, fontweight='bold')
ax.set_ylabel('Patient 2 Score', fontsize=11, fontweight='bold')
ax.set_title('Overall Score Correlation', fontsize=12, fontweight='bold')
ax.set_xlim([0.5, 1.0])
ax.set_ylim([0.5, 1.0])
ax.grid(True, alpha=0.3)
ax.legend(fontsize=9)

# 2. Fidelity Score Distribution
ax = axes[0, 1]
ax.scatter(p1_fidelity, p2_fidelity, s=200, c=range(len(models)), cmap='tab10', alpha=0.7, edgecolors='black', linewidth=2)
for i, model in enumerate(models):
    ax.annotate(model, (p1_fidelity[i], p2_fidelity[i]), fontsize=9, fontweight='bold', 
               ha='center', va='center')
ax.plot([0, 1], [0, 1], 'k--', alpha=0.3, label='Perfect Correlation')
ax.set_xlabel('Patient 1 Fidelity', fontsize=11, fontweight='bold')
ax.set_ylabel('Patient 2 Fidelity', fontsize=11, fontweight='bold')
ax.set_title('Fidelity Score Correlation', fontsize=12, fontweight='bold')
ax.set_xlim([0.4, 0.9])
ax.set_ylim([0.4, 0.9])
ax.grid(True, alpha=0.3)
ax.legend(fontsize=9)

# 3. Engagement Score Distribution
ax = axes[0, 2]
ax.scatter(p1_engagement, p2_engagement, s=200, c=range(len(models)), cmap='tab10', alpha=0.7, edgecolors='black', linewidth=2)
for i, model in enumerate(models):
    ax.annotate(model, (p1_engagement[i], p2_engagement[i]), fontsize=9, fontweight='bold', 
               ha='center', va='center')
ax.plot([0, 1], [0, 1], 'k--', alpha=0.3, label='Perfect Correlation')
ax.set_xlabel('Patient 1 Engagement', fontsize=11, fontweight='bold')
ax.set_ylabel('Patient 2 Engagement', fontsize=11, fontweight='bold')
ax.set_title('Engagement Score Correlation', fontsize=12, fontweight='bold')
ax.set_xlim([0, 1.0])
ax.set_ylim([0, 1.0])
ax.grid(True, alpha=0.3)
ax.legend(fontsize=9)

# 4. Model Rankings Comparison
ax = axes[1, 0]
ranked_p1 = sorted(enumerate(p1_overall), key=lambda x: x[1], reverse=True)
ranked_p2 = sorted(enumerate(p2_overall), key=lambda x: x[1], reverse=True)

p1_ranks = [r[0] for r in ranked_p1]
p2_ranks = [r[0] for r in ranked_p2]

y_pos = np.arange(len(models))
ax.barh(y_pos - 0.2, [r+1 for r in p1_ranks], 0.4, label='Patient 1 Rank', color='#4472C4', alpha=0.8)
ax.barh(y_pos + 0.2, [r+1 for r in p2_ranks], 0.4, label='Patient 2 Rank', color='#ED7D31', alpha=0.8)
ax.set_yticks(y_pos)
ax.set_yticklabels(models)
ax.set_xlabel('Rank', fontsize=11, fontweight='bold')
ax.set_title('Model Ranking Comparison', fontsize=12, fontweight='bold')
ax.set_xlim([0.5, 5.5])
ax.invert_xaxis()
ax.legend(fontsize=9)
ax.grid(axis='x', alpha=0.3)

# 5. Score Change: P2 - P1
ax = axes[1, 1]
score_changes = [p2 - p1 for p1, p2 in zip(p1_overall, p2_overall)]
colors_change = ['#2ecc71' if c > 0 else '#e74c3c' for c in score_changes]
bars = ax.bar(models, score_changes, color=colors_change, alpha=0.8, edgecolor='black', linewidth=1.5)
ax.set_ylabel('Score Change (P2 - P1)', fontsize=11, fontweight='bold')
ax.set_title('Performance Change by Model', fontsize=12, fontweight='bold')
ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
ax.grid(axis='y', alpha=0.3)

for bar, change in zip(bars, score_changes):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height + (0.02 if height > 0 else -0.05),
            f'{change:+.3f}', ha='center', va='bottom' if height > 0 else 'top', fontsize=10, fontweight='bold')

# 6. Summary Table
ax = axes[1, 2]
ax.axis('tight')
ax.axis('off')

table_data = []
for i, model in enumerate(models):
    table_data.append([
        model,
        f"{p1_overall[i]:.3f}",
        f"{p2_overall[i]:.3f}",
        f"{(p1_overall[i] + p2_overall[i])/2:.3f}",
        f"{p2_overall[i] - p1_overall[i]:+.3f}"
    ])

table = ax.table(cellText=table_data,
                colLabels=['Model', 'Patient 1', 'Patient 2', 'Average', 'Change'],
                cellLoc='center',
                loc='center',
                bbox=[0, 0, 1, 1])
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2.5)

# Style header
for i in range(5):
    table[(0, i)].set_facecolor('#4CAF50')
    table[(0, i)].set_text_props(weight='bold', color='white')

# Alternate row colors
for i in range(1, len(table_data) + 1):
    for j in range(5):
        if i % 2 == 0:
            table[(i, j)].set_facecolor('#f0f0f0')
        else:
            table[(i, j)].set_facecolor('white')

plt.tight_layout(rect=[0, 0, 1, 0.93])
output_file3 = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results/judge1_v3.5_cross_analysis.png")
plt.savefig(output_file3, dpi=300, bbox_inches='tight')
print(f"✓ Saved cross-analysis visualization to: {output_file3}")

# ============================================================================
# Generate aggregate JSON report
# ============================================================================
aggregate_report = {
    "timestamp": data_p1["timestamp"],
    "approach": "Judge 1 Aggregate Analysis (v3.5)",
    "patients_analyzed": ["Patient 1", "Patient 2"],
    "models_evaluated": all_models,
    "aggregate_metrics": {
        "patient_1": {
            "mean_score": float(np.mean(p1_overall)),
            "median_score": float(np.median(p1_overall)),
            "std_dev": float(np.std(p1_overall)),
            "min_score": float(np.min(p1_overall)),
            "max_score": float(np.max(p1_overall)),
            "recommended_count": int(sum(1 for s in p1_overall if s >= 0.8))
        },
        "patient_2": {
            "mean_score": float(np.mean(p2_overall)),
            "median_score": float(np.median(p2_overall)),
            "std_dev": float(np.std(p2_overall)),
            "min_score": float(np.min(p2_overall)),
            "max_score": float(np.max(p2_overall)),
            "recommended_count": int(sum(1 for s in p2_overall if s >= 0.8))
        }
    },
    "model_comparison": {}
}

for i, model in enumerate(all_models):
    aggregate_report["model_comparison"][model] = {
        "patient_1_overall": float(p1_overall[i]),
        "patient_2_overall": float(p2_overall[i]),
        "average_overall": float((p1_overall[i] + p2_overall[i]) / 2),
        "score_difference": float(p2_overall[i] - p1_overall[i]),
        "consistency_score": float(1 - abs(p2_overall[i] - p1_overall[i])),
        "patient_1_recommendation": data_p1['model_results'][model]['composite_score']['recommendation'],
        "patient_2_recommendation": data_p2['model_results'][model]['composite_score']['recommendation']
    }

output_json = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results/judge1_v3.5_aggregate_report.json")
with open(output_json, 'w') as f:
    json.dump(aggregate_report, f, indent=2)
print(f"✓ Saved aggregate report to: {output_json}")

print("\n" + "="*80)
print("AGGREGATE ANALYSIS COMPLETE")
print("="*80)
print(f"\nPatient 1 - Mean Score: {np.mean(p1_overall):.3f} | Recommended: {sum(1 for s in p1_overall if s >= 0.8)}/5")
print(f"Patient 2 - Mean Score: {np.mean(p2_overall):.3f} | Recommended: {sum(1 for s in p2_overall if s >= 0.8)}/5")
print(f"\nBest Overall Model: {models[np.argmax(avg_scores)]} ({max(avg_scores):.3f})")
print(f"Most Consistent Model: {models[np.argmin(differences)]} (Δ {min(differences):.3f})")
print(f"\nGenerated files:")
print(f"  1. {output_file}")
print(f"  2. {output_file2}")
print(f"  3. {output_file3}")
print(f"  4. {output_json}")
