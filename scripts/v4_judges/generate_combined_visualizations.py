#!/usr/bin/env python3
"""
Combined Judge Visualizations
Creates comparative charts for Judge1 (Fidelity) vs Judge2 (Realism)
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Setup
results_dir = Path(__file__).parent / "combined_evaluation"
results_dir.mkdir(exist_ok=True)
viz_dir = results_dir / "visualizations"
viz_dir.mkdir(exist_ok=True)

print("📊 Generating combined Judge1 vs Judge2 visualizations...\n")

# Load data
with open(results_dir / "combined_evaluation_all_results.json", 'r') as f:
    combined_data = json.load(f)

# Convert to DataFrame
rows = []
for model in combined_data:
    for patient in combined_data[model]:
        rows.append(combined_data[model][patient])

df = pd.DataFrame(rows)

# ============================================================================
# FIGURE 1: Overall Scores Comparison (Judge1 vs Judge2)
# ============================================================================

plt.figure(figsize=(14, 6))

# Sort by Judge1 score for better visualization
df_sorted = df.sort_values('judge1_overall', ascending=False)
x = range(len(df_sorted))

plt.bar([i - 0.2 for i in x], df_sorted['judge1_overall'], width=0.4, label='Judge1 (Fidelity)', color='#667eea', alpha=0.8)
plt.bar([i + 0.2 for i in x], df_sorted['judge2_overall'], width=0.4, label='Judge2 (Realism)', color='#f093fb', alpha=0.8)

plt.xlabel('Evaluation (sorted by Judge1 score)', fontsize=12, fontweight='bold')
plt.ylabel('Score', fontsize=12, fontweight='bold')
plt.title('Judge1 (Fidelity) vs Judge2 (Realism) Overall Scores', fontsize=14, fontweight='bold')
plt.legend(fontsize=11)
plt.ylim(0, 1.0)
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(viz_dir / '01_judge_comparison_overall.png', dpi=300, bbox_inches='tight')
print("✓ Saved: 01_judge_comparison_overall.png")
plt.close()

# ============================================================================
# FIGURE 2: Component Metrics Heatmap
# ============================================================================

# Prepare data for heatmap
heatmap_data = []
for model in sorted(df['model'].unique()):
    model_df = df[df['model'] == model].sort_values('patient')
    for _, row in model_df.iterrows():
        heatmap_data.append({
            'Model/Patient': f"{model[:8]}-{row['patient']}",
            'J1 Overall': row['judge1_overall'],
            'J1 Fidelity': row['judge1_fidelity'],
            'J1 Language': row['judge1_language'],
            'J1 Engagement': row['judge1_engagement'],
            'J2 Overall': row['judge2_overall'],
            'J2 Realism': row['judge2_realism'],
            'J2 Emotional': row['judge2_emotional'],
        })

heatmap_df = pd.DataFrame(heatmap_data).set_index('Model/Patient')

plt.figure(figsize=(14, 8))

# Create heatmap manually using imshow
import numpy as np
heatmap_array = heatmap_df.T.values

im = plt.imshow(heatmap_array, cmap='RdYlGn', vmin=0, vmax=1, aspect='auto')

# Set ticks and labels
plt.xticks(range(len(heatmap_df)), heatmap_df.index, rotation=45, ha='right', fontsize=8)
plt.yticks(range(len(heatmap_df.T)), heatmap_df.T.index, fontsize=9)

# Add colorbar
cbar = plt.colorbar(im, label='Score')

plt.title('All Component Metrics Heatmap (Judge1 vs Judge2)', fontsize=14, fontweight='bold')
plt.xlabel('Evaluation', fontsize=12, fontweight='bold')
plt.ylabel('Metric', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(viz_dir / '02_metrics_heatmap.png', dpi=300, bbox_inches='tight')
print("✓ Saved: 02_metrics_heatmap.png")
plt.close()

# ============================================================================
# FIGURE 3: Model Comparison - Average Scores
# ============================================================================

model_comparison = df.groupby('model').agg({
    'judge1_overall': 'mean',
    'judge1_fidelity': 'mean',
    'judge1_language': 'mean',
    'judge1_engagement': 'mean',
    'judge2_overall': 'mean',
    'judge2_realism': 'mean',
    'judge2_emotional': 'mean',
    'judge2_engagement': 'mean',
}).reset_index()

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Model Performance Comparison', fontsize=16, fontweight='bold')

# Overall scores
ax = axes[0, 0]
models = model_comparison['model']
x = range(len(models))
width = 0.35
ax.bar([i - width/2 for i in x], model_comparison['judge1_overall'], width=width, label='Judge1 Overall', color='#667eea')
ax.bar([i + width/2 for i in x], model_comparison['judge2_overall'], width=width, label='Judge2 Overall', color='#f093fb')
ax.set_xlabel('Model', fontweight='bold')
ax.set_ylabel('Score', fontweight='bold')
ax.set_title('Overall Scores by Model')
ax.set_xticks(x)
ax.set_xticklabels(models, rotation=15, ha='right')
ax.legend()
ax.set_ylim(0, 1)

# Judge1 Component Scores
ax = axes[0, 1]
x = range(len(models))
width = 0.25
ax.bar([i - width for i in x], model_comparison['judge1_fidelity'], width=width, label='Fidelity', color='#667eea')
ax.bar([i for i in x], model_comparison['judge1_language'], width=width, label='Language', color='#764ba2')
ax.bar([i + width for i in x], model_comparison['judge1_engagement'], width=width, label='Engagement', color='#f093fb')
ax.set_xlabel('Model', fontweight='bold')
ax.set_ylabel('Score', fontweight='bold')
ax.set_title('Judge1 Component Metrics')
ax.set_xticks(x)
ax.set_xticklabels(models, rotation=15, ha='right')
ax.legend()
ax.set_ylim(0, 1)

# Judge2 Component Scores
ax = axes[1, 0]
x = range(len(models))
width = 0.25
ax.bar([i - width for i in x], model_comparison['judge2_realism'], width=width, label='Realism', color='#667eea')
ax.bar([i for i in x], model_comparison['judge2_emotional'], width=width, label='Emotional', color='#764ba2')
ax.bar([i + width for i in x], model_comparison['judge2_engagement'], width=width, label='Engagement', color='#f093fb')
ax.set_xlabel('Model', fontweight='bold')
ax.set_ylabel('Score', fontweight='bold')
ax.set_title('Judge2 Component Metrics')
ax.set_xticks(x)
ax.set_xticklabels(models, rotation=15, ha='right')
ax.legend()
ax.set_ylim(0, 1)

# Score Difference (Judge1 - Judge2)
ax = axes[1, 1]
diff = model_comparison['judge1_overall'] - model_comparison['judge2_overall']
colors = ['green' if d > 0 else 'red' for d in diff]
ax.bar(models, diff, color=colors, alpha=0.7)
ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
ax.set_xlabel('Model', fontweight='bold')
ax.set_ylabel('Difference (Judge1 - Judge2)', fontweight='bold')
ax.set_title('Score Difference by Model')
ax.set_xticklabels(models, rotation=15, ha='right')
ax.set_ylim(-0.6, 0.1)

plt.tight_layout()
plt.savefig(viz_dir / '03_model_comparison.png', dpi=300, bbox_inches='tight')
print("✓ Saved: 03_model_comparison.png")
plt.close()

# ============================================================================
# FIGURE 4: Score Correlation Scatter Plot
# ============================================================================

plt.figure(figsize=(10, 8))

# Color by model
colors = {'Eeyore': '#667eea', 'GPT-5.2': '#764ba2', 'Llama 3.1 70B': '#f093fb'}
for model in df['model'].unique():
    model_df = df[df['model'] == model]
    plt.scatter(model_df['judge1_overall'], model_df['judge2_overall'], 
                label=model, s=100, alpha=0.7, color=colors.get(model, '#999'))

# Add diagonal line (perfect agreement)
plt.plot([0, 1], [0, 1], 'k--', alpha=0.5, label='Perfect Agreement')

plt.xlabel('Judge1 (Fidelity) Score', fontsize=12, fontweight='bold')
plt.ylabel('Judge2 (Realism) Score', fontsize=12, fontweight='bold')
plt.title('Judge1 vs Judge2 Score Correlation', fontsize=14, fontweight='bold')
plt.legend(fontsize=11)
plt.xlim(0.4, 1.0)
plt.ylim(0.2, 0.65)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(viz_dir / '04_correlation_scatter.png', dpi=300, bbox_inches='tight')
print("✓ Saved: 04_correlation_scatter.png")
plt.close()

print(f"\n✨ All visualizations saved to: {viz_dir}/\n")
