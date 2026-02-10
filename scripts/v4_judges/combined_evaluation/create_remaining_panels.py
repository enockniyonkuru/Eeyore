#!/usr/bin/env python3
"""
Create remaining individual panels: Radar chart and Summary table
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend

# Load data
df = pd.read_csv('combined_evaluation_all_results.csv')

# Normalize scores for aggregation
j1_min, j1_max = df['judge1_overall'].min(), df['judge1_overall'].max()
j2_min, j2_max = df['judge2_overall'].min(), df['judge2_overall'].max()

df['j1_norm'] = (df['judge1_overall'] - j1_min) / (j1_max - j1_min)
df['j2_norm'] = (df['judge2_overall'] - j2_min) / (j2_max - j2_min)
df['aggregated'] = (df['j1_norm'] + df['j2_norm']) / 2

# Calculate model statistics
models = ['Eeyore', 'GPT-5.2', 'Llama 3.1 70B']
model_stats = {}
for model in models:
    model_data = df[df['model'] == model]
    model_stats[model] = {
        'avg_j1': model_data['judge1_overall'].mean(),
        'avg_j2': model_data['judge2_overall'].mean(),
        'avg_agg': model_data['aggregated'].mean(),
        'std_agg': model_data['aggregated'].std(),
    }

# Color scheme
colors = {'Eeyore': '#e74c3c', 'GPT-5.2': '#27ae60', 'Llama 3.1 70B': '#3498db'}

output_dir = 'visualizations/executive_summary_panels'

print("Creating remaining panels...")

# ============================================================================
# 5. METRICS BREAKDOWN RADAR
# ============================================================================
fig = plt.figure(figsize=(10, 10), dpi=300)
ax = fig.add_subplot(111, projection='polar')

categories = ['Language', 'Coherence', 'Realism', 'Emotional', 'Fidelity', 'Engagement']
angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
angles += angles[:1]

# GPT-5.2 data
gpt_data = [1.0, 0.85, 0.358, 0.58, 0.775, 0.9]
gpt_data += gpt_data[:1]

# Llama data
llama_data = [0.975, 0.85, 0.323, 0.46, 0.625, 0.941]
llama_data += llama_data[:1]

# Eeyore data
eeyore_data = [1.0, 0.85, 0.334, 0.52, 0.572, 0.404]
eeyore_data += eeyore_data[:1]

ax.plot(angles, gpt_data, 'o-', linewidth=3, label='GPT-5.2', color=colors['GPT-5.2'], markersize=8)
ax.fill(angles, gpt_data, alpha=0.15, color=colors['GPT-5.2'])

ax.plot(angles, llama_data, 'o-', linewidth=3, label='Llama 3.1 70B', color=colors['Llama 3.1 70B'], markersize=8)
ax.fill(angles, llama_data, alpha=0.15, color=colors['Llama 3.1 70B'])

ax.plot(angles, eeyore_data, 'o-', linewidth=3, label='Eeyore', color=colors['Eeyore'], markersize=8)
ax.fill(angles, eeyore_data, alpha=0.15, color=colors['Eeyore'])

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=11, fontweight='bold')
ax.set_ylim(0, 1)
ax.set_title('Metrics Breakdown (All 6 Dimensions)', fontsize=15, fontweight='bold', pad=25)
ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=11, framealpha=0.95)
ax.grid(True)

plt.tight_layout()
plt.savefig(f'{output_dir}/05_metrics_radar.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"✅ Saved: {output_dir}/05_metrics_radar.png")

# ============================================================================
# 6. DETAILED METRICS TABLE
# ============================================================================
fig = plt.figure(figsize=(16, 6), dpi=300)
ax = fig.add_subplot(111)
ax.axis('tight')
ax.axis('off')

# Create summary table
table_data = []
for model in models:
    model_data = df[df['model'] == model]
    table_data.append([
        model,
        f"{model_data['judge1_overall'].mean():.3f}",
        f"{model_data['judge2_overall'].mean():.3f}",
        f"{model_data['aggregated'].mean():.3f}",
        f"{model_data['judge1_language'].mean():.3f}",
        f"{model_data['judge2_coherence'].mean():.3f}",
        f"{model_data['judge2_realism'].mean():.3f}",
        f"{model_data['judge2_emotional'].mean():.3f}",
        f"{model_data['judge1_engagement'].mean():.3f}",
        f"{model_data['judge1_fidelity'].mean():.3f}",
    ])

# Add recommendation row
rankings = sorted([(m, model_stats[m]['avg_agg']) for m in models], key=lambda x: x[1], reverse=True)
table_data.append([
    'Recommendation',
    f"Deploy: {rankings[0][0]}",
    f"Backup: {rankings[1][0]}",
    f"Develop: {rankings[2][0]}",
    'Prod Ready',
    'Research',
    'In Dev',
    '',
    '',
    ''
])

columns = ['Model', 'J1 Overall', 'J2 Overall', 'Aggregated', 
          'Language', 'Coherence', 'Realism', 'Emotional', 'Engagement', 'Fidelity']

table = ax.table(cellText=table_data, colLabels=columns, cellLoc='center', 
                 loc='center', bbox=[0, 0, 1, 1])

table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2.2)

# Style header
for i in range(len(columns)):
    table[(0, i)].set_facecolor('#667eea')
    table[(0, i)].set_text_props(weight='bold', color='white', fontsize=12)

# Style model rows
for i, model in enumerate(models, 1):
    table[(i, 0)].set_facecolor(colors[model])
    table[(i, 0)].set_text_props(weight='bold', color='white', fontsize=11)

# Style recommendation row
for j in range(len(columns)):
    table[(len(models)+1, j)].set_facecolor('#f0f0f0')
    table[(len(models)+1, j)].set_text_props(weight='bold', style='italic', fontsize=10)

plt.tight_layout()
plt.savefig(f'{output_dir}/06_metrics_summary_table.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"✅ Saved: {output_dir}/06_metrics_summary_table.png")

print("\n" + "="*80)
print("ALL 6 PANELS EXTRACTED SUCCESSFULLY")
print("="*80)
