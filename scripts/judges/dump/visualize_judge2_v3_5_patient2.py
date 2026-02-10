#!/usr/bin/env python3
"""
Visualization script for Judge 2 (Realism) v3.5 rolling window results
Patient 2 - All 5 models comparison
"""

import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import pandas as pd

# Load results - use latest Judge 2 Patient 2 results file
results_dir = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results")
result_files = sorted(results_dir.glob("judge2_patient2_v3.5_results_*.json"))
results_file = result_files[-1]  # Use most recent

with open(results_file, 'r') as f:
    data = json.load(f)

# Extract data for all models
models = []
composite_scores = []
realism_scores_map = {"Low": 0.3, "Moderate": 0.6, "High": 0.9}  # Map text to numeric
stability_scores_map = {"Volatile": 0.2, "Mostly Stable": 0.65, "Stable": 0.95}
language_scores_map = {"Low": 0.2, "Moderate": 0.5, "High": 0.95}
engagement_scores_map = {"Low": 0.2, "Moderate": 0.5, "High": 0.95}
realism_text_scores = []
stability_text_scores = []
language_text_scores = []
engagement_text_scores = []
realism_numeric = []
stability_numeric = []
language_numeric = []
engagement_numeric = []
has_issues = []

for model_name in data['models_evaluated']:
    result = data['model_results'][model_name]
    
    models.append(model_name.upper())
    composite_scores.append(result['composite_score'])
    has_issues.append(result['has_realism_issues'])
    
    # Extract dimension scores
    scores_dict = {s['dimension']: s['score'] for s in result['scores']}
    
    realism_text = scores_dict.get('Overall Conversational Realism (Window-Based)', 'Moderate')
    stability_text = scores_dict.get('Realism Stability (Trajectory Consistency)', 'Stable')
    language_text = scores_dict.get('Language Coherence', 'Moderate')
    engagement_text = scores_dict.get('Engagement Quality', 'Moderate')
    
    realism_text_scores.append(realism_text)
    stability_text_scores.append(stability_text)
    language_text_scores.append(language_text)
    engagement_text_scores.append(engagement_text)
    
    realism_numeric.append(realism_scores_map.get(realism_text, 0.5))
    stability_numeric.append(stability_scores_map.get(stability_text, 0.5))
    language_numeric.append(language_scores_map.get(language_text, 0.5))
    engagement_numeric.append(engagement_scores_map.get(engagement_text, 0.5))

# Create figure with subplots
fig = plt.figure(figsize=(20, 14))
fig.suptitle('Judge 2 - Realism Evaluation Results (v3.5 Rolling Window)\nPatient 2 - All 5 Models', 
             fontsize=18, fontweight='bold', y=0.98)

# ============================================================================
# 1. Composite Scores (Bar Chart)
# ============================================================================
ax1 = plt.subplot(2, 3, 1)
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
bars1 = ax1.bar(models, composite_scores, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax1.set_ylabel('Score', fontsize=12, fontweight='bold')
ax1.set_title('Composite Realism Score', fontsize=13, fontweight='bold')
ax1.set_ylim([0, 1.0])
ax1.axhline(y=0.9, color='green', linestyle='--', alpha=0.5, label='Excellent (0.9+)')
ax1.axhline(y=0.7, color='orange', linestyle='--', alpha=0.5, label='Good (0.7-0.9)')
ax1.axhline(y=0.5, color='red', linestyle='--', alpha=0.5, label='Poor (<0.5)')
ax1.grid(axis='y', alpha=0.3)

# Add value labels on bars with issue indicators
for i, (bar, score, issue) in enumerate(zip(bars1, composite_scores, has_issues)):
    height = bar.get_height()
    issue_icon = " ⚠" if issue else ""
    ax1.text(bar.get_x() + bar.get_width()/2., height + 0.02,
             f'{score:.3f}{issue_icon}', ha='center', va='bottom', fontsize=11, fontweight='bold')

ax1.legend(fontsize=9)

# ============================================================================
# 2. Realism Dimension
# ============================================================================
ax2 = plt.subplot(2, 3, 2)
bars2 = ax2.bar(models, realism_numeric, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax2.set_ylabel('Score', fontsize=12, fontweight='bold')
ax2.set_title('Conversational Realism', fontsize=13, fontweight='bold')
ax2.set_ylim([0, 1.0])
ax2.grid(axis='y', alpha=0.3)

for bar, score, text_score in zip(bars2, realism_numeric, realism_text_scores):
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height + 0.02,
             f'{text_score}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# ============================================================================
# 3. Language Coherence Scores
# ============================================================================
ax3 = plt.subplot(2, 3, 3)
bars3 = ax3.bar(models, language_numeric, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax3.set_ylabel('Score', fontsize=12, fontweight='bold')
ax3.set_title('Language Coherence Quality', fontsize=13, fontweight='bold')
ax3.set_ylim([0, 1.05])
ax3.grid(axis='y', alpha=0.3)

for bar, score, text_score in zip(bars3, language_numeric, language_text_scores):
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height + 0.02,
             f'{text_score}', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # Add warning for low language coherence
    if text_score == "Low":
        ax3.text(bar.get_x() + bar.get_width()/2., 0.95, '⚠️\nLANG', 
                ha='center', va='top', fontsize=9, fontweight='bold', color='red')

# ============================================================================
# 4. Engagement Quality Scores
# ============================================================================
ax4 = plt.subplot(2, 3, 4)
bars4 = ax4.bar(models, engagement_numeric, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax4.set_ylabel('Score', fontsize=12, fontweight='bold')
ax4.set_title('Engagement Quality', fontsize=13, fontweight='bold')
ax4.set_ylim([0, 1.05])
ax4.grid(axis='y', alpha=0.3)

for bar, score, text_score in zip(bars4, engagement_numeric, engagement_text_scores):
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height + 0.02,
             f'{text_score}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# ============================================================================
# 5. Component Breakdown (Grouped Comparison)
# ============================================================================
ax5 = plt.subplot(2, 3, 5)
x = np.arange(len(models))
width = 0.2

bars_realism = ax5.bar(x - width*1.5, realism_numeric, width, label='Realism', color='#1f77b4', alpha=0.8)
bars_language = ax5.bar(x - width/2, language_numeric, width, label='Language', color='#ff7f0e', alpha=0.8)
bars_engagement = ax5.bar(x + width/2, engagement_numeric, width, label='Engagement', color='#2ca02c', alpha=0.8)
bars_stability = ax5.bar(x + width*1.5, stability_numeric, width, label='Stability', color='#d62728', alpha=0.8)

ax5.set_xlabel('Model', fontsize=12, fontweight='bold')
ax5.set_ylabel('Score', fontsize=12, fontweight='bold')
ax5.set_title('Component Score Comparison', fontsize=13, fontweight='bold')
ax5.set_xticks(x)
ax5.set_xticklabels(models)
ax5.set_ylim([0, 1.05])
ax5.legend(fontsize=10, loc='upper right')
ax5.grid(axis='y', alpha=0.3)

# ============================================================================
# 6. Radar Chart - Multi-Dimensional Comparison
# ============================================================================
ax6 = plt.subplot(2, 3, 6, projection='polar')

# Categories
categories = ['Realism', 'Language', 'Engagement', 'Stability']
num_vars = len(categories)

# Create angles for radar chart
angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
angles += angles[:1]  # Complete the circle

# Plot for all models
for idx, model in enumerate(models):
    values = [
        realism_numeric[idx],
        language_numeric[idx],
        engagement_numeric[idx],
        stability_numeric[idx]
    ]
    values += values[:1]  # Complete the circle
    
    ax6.plot(angles, values, 'o-', linewidth=2, label=model, color=colors[idx], markersize=6)
    ax6.fill(angles, values, alpha=0.15, color=colors[idx])

ax6.set_xticks(angles[:-1])
ax6.set_xticklabels(categories, fontsize=11)
ax6.set_ylim(0, 1.0)
ax6.set_title('Multi-Dimensional Comparison', fontsize=13, fontweight='bold', pad=20)
ax6.grid(True, alpha=0.3)
ax6.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=10)

# Adjust layout
plt.tight_layout(rect=[0, 0, 1, 0.93])

# Add note
fig.text(0.5, 0.01, 'Note: Realism evaluations use 5-turn rolling windows for efficiency while maintaining context awareness.',
         ha='center', fontsize=9, style='italic', 
         bbox=dict(boxstyle='round', facecolor='#e3f2fd', alpha=0.8))

# Save figure
output_file = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results/judge2_v3.5_patient2_all_models.png")
plt.savefig(output_file, dpi=300, bbox_inches='tight')
print(f"✓ Saved visualization to: {output_file}")

# ============================================================================
# Create detailed breakdown chart
# ============================================================================
fig2, axes = plt.subplots(2, 3, figsize=(18, 10))
fig2.suptitle('Judge 2 - Detailed Realism Metrics Analysis\nPatient 2 - All 5 Models (v3.5)', 
              fontsize=16, fontweight='bold', y=0.96)

# Extract detailed metrics from results
model_data = {}
for model_name in data['models_evaluated']:
    result = data['model_results'][model_name]
    
    # Extract window information
    windows_evaluated = result['windows_evaluated']
    window_trajectories = result['window_trajectories']
    window_scores = result['window_cumulative_scores']
    
    # Count stability
    stable_count = sum(1 for t in window_trajectories if t == "Stable")
    improving_count = sum(1 for t in window_trajectories if t == "Improving")
    degrading_count = sum(1 for t in window_trajectories if t == "Degrading")
    
    # Get first and last window for trending
    if len(window_scores) > 1:
        start_score = window_scores[0]
        end_score = window_scores[-1]
    else:
        start_score = end_score = 0.5
    
    model_data[model_name.upper()] = {
        'windows': windows_evaluated,
        'stable': stable_count,
        'improving': improving_count,
        'degrading': degrading_count,
        'start_score': start_score,
        'end_score': end_score,
        'trajectory': ' → '.join(window_trajectories)
    }

# 1. Windows Evaluated
ax = axes[0, 0]
windows = [model_data[m]['windows'] for m in models]
bars = ax.bar(models, windows, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax.set_ylabel('Windows', fontsize=11, fontweight='bold')
ax.set_title('Rolling Windows Evaluated', fontsize=12, fontweight='bold')
ax.grid(axis='y', alpha=0.3)
for bar, val in zip(bars, windows):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height + 0.05,
            f'{int(val)}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# 2. Window Trajectory Breakdown
ax = axes[0, 1]
stable = [model_data[m]['stable'] for m in models]
improving = [model_data[m]['improving'] for m in models]
degrading = [model_data[m]['degrading'] for m in models]

x = np.arange(len(models))
width = 0.25
bars1 = ax.bar(x - width, stable, width, label='Stable', color='#2ca02c', alpha=0.8)
bars2 = ax.bar(x, improving, width, label='Improving', color='#1f77b4', alpha=0.8)
bars3 = ax.bar(x + width, degrading, width, label='Degrading', color='#d62728', alpha=0.8)

ax.set_ylabel('Count', fontsize=11, fontweight='bold')
ax.set_title('Window Trajectory Distribution', fontsize=12, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(models)
ax.legend(fontsize=9)
ax.grid(axis='y', alpha=0.3)

# 3. Score Trajectory (Start → End)
ax = axes[0, 2]
start_scores = [model_data[m]['start_score'] for m in models]
end_scores = [model_data[m]['end_score'] for m in models]

x = np.arange(len(models))
width = 0.35
bars1 = ax.bar(x - width/2, start_scores, width, label='Start Score', color='#ff7f0e', alpha=0.8)
bars2 = ax.bar(x + width/2, end_scores, width, label='End Score', color='#1f77b4', alpha=0.8)

ax.set_ylabel('Score', fontsize=11, fontweight='bold')
ax.set_title('Score Trajectory (Conversation Start → End)', fontsize=12, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(models)
ax.set_ylim([0, 1.05])
ax.legend(fontsize=9)
ax.grid(axis='y', alpha=0.3)

# Add trend arrows
for i, model in enumerate(models):
    start = start_scores[i]
    end = end_scores[i]
    change = end - start
    if abs(change) > 0.05:
        arrow_color = '#2ca02c' if change > 0 else '#d62728'
        ax.annotate('', xy=(i, end), xytext=(i, start),
                   arrowprops=dict(arrowstyle='->', color=arrow_color, lw=2, alpha=0.7))

# 4. Issues Summary
ax = axes[1, 0]
issues_count = [1 if issue else 0 for issue in has_issues]
bars = ax.bar(models, issues_count, color=['#d62728' if issue else '#2ca02c' for issue in has_issues], 
             alpha=0.8, edgecolor='black', linewidth=1.5)
ax.set_ylabel('Issues Detected', fontsize=11, fontweight='bold')
ax.set_title('Realism Issues Detected', fontsize=12, fontweight='bold')
ax.set_ylim([0, 1.5])
ax.grid(axis='y', alpha=0.3)
for bar, val in zip(bars, issues_count):
    height = bar.get_height()
    icon = '✗ Yes' if val > 0 else '✓ No'
    ax.text(bar.get_x() + bar.get_width()/2., height + 0.05,
            icon, ha='center', va='bottom', fontsize=10, fontweight='bold')

# 5. Summary Statistics Table
ax = axes[1, 1]
ax.axis('tight')
ax.axis('off')

summary_data = []
for model in models:
    summary_data.append([
        model,
        f"{composite_scores[models.index(model)]:.3f}",
        realism_text_scores[models.index(model)],
        language_text_scores[models.index(model)],
        "✗" if has_issues[models.index(model)] else "✓"
    ])

table = ax.table(cellText=summary_data,
                colLabels=['Model', 'Composite', 'Realism', 'Language', 'Issues'],
                cellLoc='center',
                loc='center',
                bbox=[0, 0, 1, 1])
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2.5)

# Style header
for i in range(5):
    table[(0, i)].set_facecolor('#2196F3')
    table[(0, i)].set_text_props(weight='bold', color='white')

# Alternate row colors
for i in range(1, len(summary_data) + 1):
    for j in range(5):
        if i % 2 == 0:
            table[(i, j)].set_facecolor('#f0f0f0')
        else:
            table[(i, j)].set_facecolor('#ffffff')

ax.set_title('Summary Score Table', fontsize=12, fontweight='bold', pad=10)

# 6. Evaluation Summary
ax = axes[1, 2]
ax.axis('off')

summary_text = "EVALUATION SUMMARY\n" + "="*40 + "\n\n"
summary_text += "Patient: 2\n"
summary_text += "Evaluation Method: Rolling Window v3.5\n"
summary_text += "Models Evaluated: 5\n"
summary_text += "Judge: Realism (Conversational Quality)\n\n"
summary_text += "MODEL RANKINGS:\n"
summary_text += "─" * 40 + "\n"

# Sort models by composite score for ranking
ranked = sorted(zip(models, composite_scores, has_issues, realism_text_scores), 
                key=lambda x: x[1], reverse=True)

for rank, (model, score, issue, realism) in enumerate(ranked, 1):
    status_icon = "✓" if score >= 0.9 else "⚠" if score >= 0.7 else "✗"
    issue_marker = " ⚠ ISSUES" if issue else ""
    summary_text += f"{rank}. {model:10} {status_icon}\n"
    summary_text += f"   Score: {score:.3f} | {realism}{issue_marker}\n\n"

ax.text(0.05, 0.95, summary_text, transform=ax.transAxes,
        fontsize=9, verticalalignment='top', fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='#e3f2fd', alpha=0.5))

plt.tight_layout(rect=[0, 0, 1, 0.93])

# Add footer note
fig2.text(0.5, 0.01, 'Note: Realism scores reflect conversational authenticity across 5-turn rolling windows. ' +
         'Language coherence detects non-English artifacts.',
         ha='center', fontsize=9, style='italic',
         bbox=dict(boxstyle='round', facecolor='#e3f2fd', alpha=0.8))

# Save detailed figure
output_file2 = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results/judge2_v3.5_patient2_detailed.png")
plt.savefig(output_file2, dpi=300, bbox_inches='tight')
print(f"✓ Saved detailed visualization to: {output_file2}")

print("\n" + "="*80)
print("VISUALIZATION COMPLETE")
print("="*80)
print("\nGenerated files:")
print(f"  1. {output_file}")
print(f"  2. {output_file2}")
print("\nModel Performance Summary:")
for i, model in enumerate(data['models_evaluated']):
    result = data['model_results'][model]
    score = result['composite_score']
    has_issue = result['has_realism_issues']
    issue_str = "⚠ Issues detected" if has_issue else "✓ No issues"
    print(f"  {i+1}. {model.upper():10} → Score: {score:.3f} | {issue_str}")

plt.show()
