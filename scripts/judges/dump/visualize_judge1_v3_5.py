#!/usr/bin/env python3
"""
Visualization script for Judge 1 (Fidelity) v3.5 rolling window results
Patient 1 - All 5 models comparison
"""

import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import pandas as pd

# Load results - use latest results file
results_dir = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results")
result_files = sorted(results_dir.glob("patient1_v3.5_results_*.json"))
results_file = result_files[-1]  # Use most recent

with open(results_file, 'r') as f:
    data = json.load(f)

# Extract data for all models
models = []
overall_scores = []
fidelity_scores = []
language_scores = []
language_scores_raw = []  # Keep raw values for display
engagement_scores = []
composite_recommendations = []

for model_name in data['models_evaluated']:
    result = data['model_results'][model_name]
    scores = result['composite_score']
    
    models.append(model_name.upper())
    overall_scores.append(scores['overall'])
    fidelity_scores.append(scores['profile_fidelity'])
    
    # Handle language_coherence: clamp negative values to 0 for visualization
    raw_lang = scores['language_coherence']
    language_scores_raw.append(raw_lang)
    language_scores.append(max(0, raw_lang))  # Clamp negative to 0 for chart display
    
    engagement_scores.append(scores['engagement_quality'])
    composite_recommendations.append(scores['recommendation'])

# Create figure with subplots
fig = plt.figure(figsize=(20, 14))
fig.suptitle('Judge 1 - Fidelity Evaluation Results (v3.5 Rolling Window)\nPatient 1 - All 5 Models', 
             fontsize=18, fontweight='bold', y=0.98)

# ============================================================================
# 1. Overall Composite Scores (Bar Chart)
# ============================================================================
ax1 = plt.subplot(2, 3, 1)
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
bars1 = ax1.bar(models, overall_scores, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax1.set_ylabel('Score', fontsize=12, fontweight='bold')
ax1.set_title('Overall Composite Score', fontsize=13, fontweight='bold')
ax1.set_ylim([0, 1.0])
ax1.axhline(y=0.8, color='green', linestyle='--', alpha=0.5, label='Recommended Threshold (0.8)')
ax1.axhline(y=0.6, color='orange', linestyle='--', alpha=0.5, label='Acceptable Threshold (0.6)')
ax1.grid(axis='y', alpha=0.3)

# Add value labels on bars
for i, (bar, score) in enumerate(zip(bars1, overall_scores)):
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 0.02,
             f'{score:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

ax1.legend(fontsize=9)

# ============================================================================
# 2. Profile Fidelity Scores
# ============================================================================
ax2 = plt.subplot(2, 3, 2)
bars2 = ax2.bar(models, fidelity_scores, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax2.set_ylabel('Score', fontsize=12, fontweight='bold')
ax2.set_title('Profile Fidelity (Patient Adherence)', fontsize=13, fontweight='bold')
ax2.set_ylim([0, 1.0])
ax2.axhline(y=0.75, color='green', linestyle='--', alpha=0.5, label='High (0.75+)')
ax2.axhline(y=0.55, color='orange', linestyle='--', alpha=0.5, label='Medium (0.55-0.75)')
ax2.grid(axis='y', alpha=0.3)

for bar, score in zip(bars2, fidelity_scores):
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height + 0.02,
             f'{score:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

ax2.legend(fontsize=9)

# ============================================================================
# 3. Language Coherence Scores
# ============================================================================
ax3 = plt.subplot(2, 3, 3)
bars3 = ax3.bar(models, language_scores, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax3.set_ylabel('Score', fontsize=12, fontweight='bold')
ax3.set_title('Language Coherence Quality', fontsize=13, fontweight='bold')
ax3.set_ylim([0, 1.05])
ax3.grid(axis='y', alpha=0.3)

for i, (bar, score) in enumerate(zip(bars3, language_scores)):
    height = bar.get_height()
    # Display raw value (including negatives) as label
    raw_val = language_scores_raw[i]
    ax3.text(bar.get_x() + bar.get_width()/2., height + 0.02,
             f'{raw_val:.2f}', ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    # Add warning for critical values
    if raw_val < 0:
        ax3.text(bar.get_x() + bar.get_width()/2., 0.95, '⚠️\nCRITICAL', 
                ha='center', va='top', fontsize=9, fontweight='bold', color='red')

# ============================================================================
# 4. Engagement Quality Scores
# ============================================================================
ax4 = plt.subplot(2, 3, 4)
bars4 = ax4.bar(models, engagement_scores, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax4.set_ylabel('Score', fontsize=12, fontweight='bold')
ax4.set_title('Engagement Quality', fontsize=13, fontweight='bold')
ax4.set_ylim([0, 1.05])
ax4.grid(axis='y', alpha=0.3)

for bar, score in zip(bars4, engagement_scores):
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height + 0.02,
             f'{score:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

# ============================================================================
# 5. Component Breakdown (Grouped Comparison)
# ============================================================================
ax5 = plt.subplot(2, 3, 5)
x = np.arange(len(models))
width = 0.2

bars_fidelity = ax5.bar(x - width*1.5, fidelity_scores, width, label='Fidelity', color='#1f77b4', alpha=0.8)
bars_language = ax5.bar(x - width/2, language_scores, width, label='Language', color='#ff7f0e', alpha=0.8)
bars_engagement = ax5.bar(x + width/2, engagement_scores, width, label='Engagement', color='#2ca02c', alpha=0.8)
bars_overall = ax5.bar(x + width*1.5, overall_scores, width, label='Overall', color='#d62728', alpha=0.8)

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
categories = ['Overall', 'Fidelity', 'Language', 'Engagement']
num_vars = len(categories)

# Create angles for radar chart
angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
angles += angles[:1]  # Complete the circle

# Plot for all models
for idx, model in enumerate(models):
    values = [
        overall_scores[idx],
        fidelity_scores[idx],
        language_scores[idx],
        engagement_scores[idx]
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

# Add note about language coherence
fig.text(0.5, 0.01, 'Note: Language coherence values shown on chart (panel 3) are displayed with raw values (can be negative). ' +
         'Bar heights are clamped to [0,1] for visualization.',
         ha='center', fontsize=9, style='italic', 
         bbox=dict(boxstyle='round', facecolor='#ffebee', alpha=0.8))

# Save figure
output_file = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results/judge1_v3.5_patient1_all_models.png")
plt.savefig(output_file, dpi=300, bbox_inches='tight')
print(f"✓ Saved visualization to: {output_file}")

# ============================================================================
# Create detailed breakdown chart
# ============================================================================
fig2, axes = plt.subplots(2, 3, figsize=(18, 10))
fig2.suptitle('Judge 1 - Detailed Metrics Analysis\nPatient 1 - All 5 Models (v3.5)', 
              fontsize=16, fontweight='bold', y=0.96)

# Extract additional metrics from results
model_data = {}
for model_name in data['models_evaluated']:
    result = data['model_results'][model_name]
    scores = result['composite_score']
    model_data[model_name.upper()] = {
        'avg_words': scores['avg_words_per_turn'],
        'language_failures': scores['language_failures'],
        'dismissive': scores['dismissive_responses'],
        'engaged': scores['engaged_responses'],
        'windows': result['windows_evaluated']
    }

# 1. Average Words per Turn
ax = axes[0, 0]
avg_words = [model_data[m]['avg_words'] for m in models]
bars = ax.bar(models, avg_words, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax.set_ylabel('Words', fontsize=11, fontweight='bold')
ax.set_title('Average Words per Turn', fontsize=12, fontweight='bold')
ax.grid(axis='y', alpha=0.3)
for bar, val in zip(bars, avg_words):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height + 1,
            f'{val:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# 2. Language Failures
ax = axes[0, 1]
lang_failures = [model_data[m]['language_failures'] for m in models]
bars = ax.bar(models, lang_failures, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax.set_ylabel('Count', fontsize=11, fontweight='bold')
ax.set_title('Language Failures Detected', fontsize=12, fontweight='bold')
ax.grid(axis='y', alpha=0.3)
for bar, val in zip(bars, lang_failures):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height + 0.05,
            f'{int(val)}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# 3. Response Engagement Pattern
ax = axes[0, 2]
dismissive = [model_data[m]['dismissive'] for m in models]
engaged = [model_data[m]['engaged'] for m in models]
x = np.arange(len(models))
width = 0.35
bars1 = ax.bar(x - width/2, dismissive, width, label='Dismissive', color='#d62728', alpha=0.8)
bars2 = ax.bar(x + width/2, engaged, width, label='Engaged', color='#2ca02c', alpha=0.8)
ax.set_ylabel('Response Count', fontsize=11, fontweight='bold')
ax.set_title('Response Engagement Pattern', fontsize=12, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(models)
ax.legend(fontsize=10)
ax.grid(axis='y', alpha=0.3)

# 4. Windows Evaluated
ax = axes[1, 0]
windows = [model_data[m]['windows'] for m in models]
bars = ax.bar(models, windows, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax.set_ylabel('Windows', fontsize=11, fontweight='bold')
ax.set_title('Rolling Windows Evaluated', fontsize=12, fontweight='bold')
ax.grid(axis='y', alpha=0.3)
for bar, val in zip(bars, windows):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height + 0.05,
            f'{int(val)}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# 5. Summary Statistics Table
ax = axes[1, 1]
ax.axis('tight')
ax.axis('off')

summary_data = []
for model in models:
    summary_data.append([
        model,
        f"{overall_scores[models.index(model)]:.3f}",
        f"{fidelity_scores[models.index(model)]:.3f}",
        f"{language_scores[models.index(model)]:.3f}",
        f"{engagement_scores[models.index(model)]:.3f}"
    ])

table = ax.table(cellText=summary_data,
                colLabels=['Model', 'Overall', 'Fidelity', 'Language', 'Engagement'],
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
for i in range(1, len(summary_data) + 1):
    for j in range(5):
        if i % 2 == 0:
            table[(i, j)].set_facecolor('#f0f0f0')
        else:
            table[(i, j)].set_facecolor('#ffffff')

ax.set_title('Summary Score Table', fontsize=12, fontweight='bold', pad=10)

# 6. Recommendation Status
ax = axes[1, 2]
ax.axis('off')

recommendation_text = "EVALUATION SUMMARY\n" + "="*40 + "\n\n"
recommendation_text += "Patient: 1\n"
recommendation_text += "Evaluation Method: Rolling Window v3.5\n"
recommendation_text += "Models Evaluated: 5\n"
recommendation_text += "Judge: Fidelity (Profile Adherence)\n\n"
recommendation_text += "MODEL RANKINGS:\n"
recommendation_text += "─" * 40 + "\n"

# Sort models by overall score for ranking
ranked = sorted(zip(models, overall_scores, language_scores_raw, composite_recommendations), 
                key=lambda x: x[1], reverse=True)

for rank, (model, score, lang_raw, rec) in enumerate(ranked, 1):
    status_icon = "✓" if score >= 0.8 else "⚠" if score >= 0.6 else "✗"
    recommendation_text += f"{rank}. {model:10} {status_icon}\n"
    recommendation_text += f"   Overall: {score:.3f} | Language: {lang_raw:6.2f}\n"
    recommendation_text += f"   {rec}\n\n"

ax.text(0.05, 0.95, recommendation_text, transform=ax.transAxes,
        fontsize=9, verticalalignment='top', fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout(rect=[0, 0, 1, 0.93])

# Add note about language coherence
fig2.text(0.5, 0.01, 'Note: Language fails (panel 2) shows count of critical failures. Language coherence (panel 5, right) shows raw values.',
         ha='center', fontsize=9, style='italic',
         bbox=dict(boxstyle='round', facecolor='#ffebee', alpha=0.8))

# Save detailed figure
output_file2 = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results/judge1_v3.5_patient1_detailed.png")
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
    score = result['composite_score']['overall']
    recommendation = result['composite_score']['recommendation']
    print(f"  {i+1}. {model.upper():10} → Overall: {score:.3f} | {recommendation}")

plt.show()
