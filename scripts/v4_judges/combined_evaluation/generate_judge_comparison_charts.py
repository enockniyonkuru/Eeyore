#!/usr/bin/env python3
"""
Create two additional visualizations:
1. Aggregated scores by model for each judge (Judge1 vs Judge2 comparison)
2. Subcategory metrics breakdown across all 3 models
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Load data
df = pd.read_csv('combined_evaluation_all_results.csv')

print("Generating additional model analysis charts...")

# ============================================================================
# CHART 1: Aggregated Scores by Model - Each Judge Separately
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 7), dpi=300)

models = ['Eeyore', 'GPT-5.2', 'Llama 3.1 70B']
judge1_scores = []
judge2_scores = []

for model in models:
    j1_avg = df[df['model'] == model]['judge1_overall'].mean()
    j2_avg = df[df['model'] == model]['judge2_overall'].mean()
    judge1_scores.append(j1_avg)
    judge2_scores.append(j2_avg)

x = np.arange(len(models))
width = 0.35

bars1 = ax.bar(x - width/2, judge1_scores, width, label='Judge1 (Fidelity)', 
               color='#3498db', edgecolor='black', linewidth=2)
bars2 = ax.bar(x + width/2, judge2_scores, width, label='Judge2 (Realism)', 
               color='#e74c3c', edgecolor='black', linewidth=2)

# Add value labels on bars
for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'{height:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

ax.set_xlabel('Model', fontsize=13, fontweight='bold')
ax.set_ylabel('Average Score', fontsize=13, fontweight='bold')
ax.set_title('Model Performance: Judge1 (Fidelity) vs Judge2 (Realism)\nAggregated Across All 10 Patients', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(models, fontsize=12, fontweight='bold')
ax.set_ylim(0, 1)
ax.legend(fontsize=12, loc='upper right')
ax.grid(axis='y', alpha=0.3, linestyle='--')

plt.tight_layout()
plt.savefig('visualizations/09_judge_scores_by_model.png', dpi=300, bbox_inches='tight')
print("  ✓ Saved: 09_judge_scores_by_model.png")
plt.close()

# ============================================================================
# CHART 2: Subcategory Metrics Breakdown
# ============================================================================
# Judge1 subcategories: language, engagement, fidelity
# Judge2 subcategories: coherence, realism, emotional, engagement

fig, ax = plt.subplots(figsize=(14, 8), dpi=300)

# Prepare data for each model
subcategories = [
    'Judge1:\nLanguage',
    'Judge1:\nEngagement',
    'Judge1:\nFidelity',
    'Judge2:\nCoherence',
    'Judge2:\nRealism',
    'Judge2:\nEmotional'
]

eeyore_scores = [
    df[df['model'] == 'Eeyore']['judge1_language'].mean(),
    df[df['model'] == 'Eeyore']['judge1_engagement'].mean(),
    df[df['model'] == 'Eeyore']['judge1_fidelity'].mean(),
    df[df['model'] == 'Eeyore']['judge2_coherence'].mean(),
    df[df['model'] == 'Eeyore']['judge2_realism'].mean(),
    df[df['model'] == 'Eeyore']['judge2_emotional'].mean(),
]

gpt_scores = [
    df[df['model'] == 'GPT-5.2']['judge1_language'].mean(),
    df[df['model'] == 'GPT-5.2']['judge1_engagement'].mean(),
    df[df['model'] == 'GPT-5.2']['judge1_fidelity'].mean(),
    df[df['model'] == 'GPT-5.2']['judge2_coherence'].mean(),
    df[df['model'] == 'GPT-5.2']['judge2_realism'].mean(),
    df[df['model'] == 'GPT-5.2']['judge2_emotional'].mean(),
]

llama_scores = [
    df[df['model'] == 'Llama 3.1 70B']['judge1_language'].mean(),
    df[df['model'] == 'Llama 3.1 70B']['judge1_engagement'].mean(),
    df[df['model'] == 'Llama 3.1 70B']['judge1_fidelity'].mean(),
    df[df['model'] == 'Llama 3.1 70B']['judge2_coherence'].mean(),
    df[df['model'] == 'Llama 3.1 70B']['judge2_realism'].mean(),
    df[df['model'] == 'Llama 3.1 70B']['judge2_emotional'].mean(),
]

x = np.arange(len(subcategories))
width = 0.25

bars1 = ax.bar(x - width, eeyore_scores, width, label='Eeyore', 
               color='#e74c3c', edgecolor='black', linewidth=1.5, alpha=0.85)
bars2 = ax.bar(x, gpt_scores, width, label='GPT-5.2', 
               color='#27ae60', edgecolor='black', linewidth=1.5, alpha=0.85)
bars3 = ax.bar(x + width, llama_scores, width, label='Llama 3.1 70B', 
               color='#3498db', edgecolor='black', linewidth=1.5, alpha=0.85)

# Add value labels on bars
for bars in [bars1, bars2, bars3]:
    for bar in bars:
        height = bar.get_height()
        if height > 0:  # Only add label if there's a value
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}', ha='center', va='bottom', fontsize=9, fontweight='bold')

ax.set_xlabel('Metric Categories', fontsize=13, fontweight='bold')
ax.set_ylabel('Average Score', fontsize=13, fontweight='bold')
ax.set_title('Subcategory Metrics Breakdown\n(Aggregated Across All 10 Patients by Model)', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(subcategories, fontsize=10, fontweight='bold')
ax.set_ylim(0, 1.1)
ax.legend(fontsize=12, loc='upper right')
ax.grid(axis='y', alpha=0.3, linestyle='--')

# Add vertical line to separate judges
ax.axvline(x=2.5, color='gray', linestyle='--', linewidth=2, alpha=0.5)
ax.text(1.5, 1.05, 'Judge1 Metrics', fontsize=11, fontweight='bold', ha='center')
ax.text(4.5, 1.05, 'Judge2 Metrics', fontsize=11, fontweight='bold', ha='center')

plt.tight_layout()
plt.savefig('visualizations/10_subcategory_metrics_breakdown.png', dpi=300, bbox_inches='tight')
print("  ✓ Saved: 10_subcategory_metrics_breakdown.png")
plt.close()

# ============================================================================
# Print detailed breakdown
# ============================================================================
print("\n" + "=" * 80)
print("JUDGE SCORES AGGREGATED ACROSS PATIENTS (BY MODEL)")
print("=" * 80)
print()

for model in models:
    model_data = df[df['model'] == model]
    j1 = model_data['judge1_overall'].mean()
    j2 = model_data['judge2_overall'].mean()
    print(f"{model:20s}")
    print(f"  Judge1 (Fidelity): {j1:.3f}")
    print(f"  Judge2 (Realism):  {j2:.3f}")
    print()

print("=" * 80)
print("SUBCATEGORY METRICS BREAKDOWN (AGGREGATED ACROSS PATIENTS)")
print("=" * 80)
print()

for model in models:
    model_data = df[df['model'] == model]
    print(f"\n{model}")
    print("-" * 80)
    print(f"{'Judge1 - Fidelity Components':<40} {'Score':<10}")
    print(f"  Language Coherence:                   {model_data['judge1_language'].mean():.3f}")
    print(f"  Engagement Quality:                   {model_data['judge1_engagement'].mean():.3f}")
    print(f"  Profile Fidelity:                     {model_data['judge1_fidelity'].mean():.3f}")
    print(f"  → Overall Judge1 Score:               {model_data['judge1_overall'].mean():.3f}")
    
    print()
    print(f"{'Judge2 - Realism Components':<40} {'Score':<10}")
    print(f"  Language Coherence:                   {model_data['judge2_coherence'].mean():.3f}")
    print(f"  Conversational Realism:               {model_data['judge2_realism'].mean():.3f}")
    print(f"  Emotional Consistency:                {model_data['judge2_emotional'].mean():.3f}")
    print(f"  → Overall Judge2 Score:               {model_data['judge2_overall'].mean():.3f}")

print("\n" + "=" * 80)
print("✅ VISUALIZATIONS GENERATED")
print("=" * 80)
