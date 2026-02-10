#!/usr/bin/env python3
"""
Split the multi-panel visualization into individual figures.
Each panel is saved as a separate PNG in the executive_summary_panels folder.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import numpy as np
import os

# Create output folder
output_dir = 'visualizations/executive_summary_panels'
os.makedirs(output_dir, exist_ok=True)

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

print("Splitting multi-panel visualization into individual figures...")
print("="*80)

# ============================================================================
# 1. MODEL RANKINGS
# ============================================================================
fig, ax = plt.subplots(figsize=(10, 8), dpi=300)

ranked_models = sorted(models, key=lambda m: model_stats[m]['avg_agg'], reverse=True)
positions = np.arange(len(ranked_models))
scores = [model_stats[m]['avg_agg'] for m in ranked_models]
model_colors = [colors[m] for m in ranked_models]

bars = ax.barh(positions, scores, color=model_colors, edgecolor='black', linewidth=2, alpha=0.85)

# Add value labels
for i, (bar, score) in enumerate(zip(bars, scores)):
    medal = ['🥇', '🥈', '🥉'][i]
    ax.text(score + 0.02, bar.get_y() + bar.get_height()/2, 
            f'{medal} {score:.3f}', va='center', fontweight='bold', fontsize=14)

ax.set_yticks(positions)
ax.set_yticklabels(ranked_models, fontsize=13, fontweight='bold')
ax.set_xlabel('Aggregated Score', fontsize=12, fontweight='bold')
ax.set_title('🏆 Model Rankings\n(Overall Quality)', fontsize=15, fontweight='bold', pad=20)
ax.set_xlim(0, 0.7)
ax.grid(axis='x', alpha=0.3, linestyle='--')
ax.set_axisbelow(True)

plt.tight_layout()
plt.savefig(f'{output_dir}/01_model_rankings.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"✅ Saved: {output_dir}/01_model_rankings.png")

# ============================================================================
# 2. JUDGE1 VS JUDGE2 COMPARISON
# ============================================================================
fig, ax = plt.subplots(figsize=(10, 8), dpi=300)

x_pos = np.arange(len(models))
width = 0.35

j1_scores = [model_stats[m]['avg_j1'] for m in models]
j2_scores = [model_stats[m]['avg_j2'] for m in models]

bars1 = ax.bar(x_pos - width/2, j1_scores, width, label='Judge1 (Fidelity)', 
               color='#3498db', edgecolor='black', linewidth=1.5, alpha=0.85)
bars2 = ax.bar(x_pos + width/2, j2_scores, width, label='Judge2 (Realism)', 
               color='#e74c3c', edgecolor='black', linewidth=1.5, alpha=0.85)

# Add value labels
for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                f'{height:.2f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

ax.set_xlabel('Model', fontsize=12, fontweight='bold')
ax.set_ylabel('Average Score', fontsize=12, fontweight='bold')
ax.set_title('⚖️ Judge Comparison\n(Fidelity vs Realism)', fontsize=15, fontweight='bold', pad=20)
ax.set_xticks(x_pos)
ax.set_xticklabels(models, fontsize=11, fontweight='bold')
ax.set_ylim(0, 1.0)
ax.legend(fontsize=11, loc='upper right')
ax.grid(axis='y', alpha=0.3, linestyle='--')
ax.set_axisbelow(True)

plt.tight_layout()
plt.savefig(f'{output_dir}/02_judge_comparison.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"✅ Saved: {output_dir}/02_judge_comparison.png")

# ============================================================================
# 3. PERFORMANCE CONSISTENCY
# ============================================================================
fig, ax = plt.subplots(figsize=(10, 8), dpi=300)

consistency = [1 - model_stats[m]['std_agg'] for m in models]
model_colors_list = [colors[m] for m in models]

bars = ax.bar(models, consistency, color=model_colors_list, edgecolor='black', linewidth=2, alpha=0.85)

# Add value labels
for bar, cons in zip(bars, consistency):
    ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.02,
            f'{cons:.1%}', ha='center', va='bottom', fontsize=12, fontweight='bold')

ax.set_ylabel('Consistency Score', fontsize=12, fontweight='bold')
ax.set_title('📊 Performance Consistency\n(Stability Across Patients)', fontsize=15, fontweight='bold', pad=20)
ax.set_ylim(0, 1.1)
ax.axhline(y=0.9, color='green', linestyle='--', alpha=0.5, label='Excellent', linewidth=2)
ax.axhline(y=0.8, color='orange', linestyle='--', alpha=0.5, label='Good', linewidth=2)
ax.grid(axis='y', alpha=0.3, linestyle='--')
ax.set_axisbelow(True)
ax.set_xticklabels(models, fontsize=11, fontweight='bold')
ax.legend(fontsize=10)

plt.tight_layout()
plt.savefig(f'{output_dir}/03_performance_consistency.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"✅ Saved: {output_dir}/03_performance_consistency.png")

# ============================================================================
# 4. PATIENT-BY-PATIENT PERFORMANCE
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 7), dpi=300)

patients = sorted(df['patient'].unique())

for model in models:
    model_data = df[df['model'] == model].sort_values('patient')
    agg_scores = model_data['aggregated'].values
    ax.plot(range(len(patients)), agg_scores, marker='o', markersize=10, 
            linewidth=3, label=model, color=colors[model], alpha=0.8)

ax.set_xlabel('Patient', fontsize=12, fontweight='bold')
ax.set_ylabel('Aggregated Score', fontsize=12, fontweight='bold')
ax.set_title('Patient-by-Patient Performance Across Models', fontsize=14, fontweight='bold', pad=15)
ax.set_xticks(range(len(patients)))
ax.set_xticklabels([f'Patient {i+1}' for i in range(len(patients))], fontsize=10)
ax.set_ylim(-0.05, 1.05)
ax.legend(fontsize=11, loc='lower right', framealpha=0.95)
ax.grid(True, alpha=0.3, linestyle='--')
ax.axhline(y=0.55, color='green', linestyle=':', alpha=0.5, linewidth=2)
ax.set_axisbelow(True)

plt.subplots_adjust(left=0.1, right=0.95, top=0.9, bottom=0.12)
plt.savefig(f'{output_dir}/04_patient_performance_line.png', dpi=300, facecolor='white')
plt.close()
print(f"✅ Saved: {output_dir}/04_patient_performance_line.png")

# ============================================================================
# 5. METRICS BREAKDOWN RADAR
# ============================================================================
fig, ax = plt.subplots(figsize=(10, 10), dpi=300, subplot_kw=dict(projection='polar'))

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
ax.set_title('🎯 Metrics Breakdown (All 6 Dimensions)', fontsize=15, fontweight='bold', pad=25)
ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=11, framealpha=0.95)
ax.grid(True)

plt.tight_layout()
plt.savefig(f'{output_dir}/05_metrics_radar.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"✅ Saved: {output_dir}/05_metrics_radar.png")

# ============================================================================
# 6. DETAILED METRICS TABLE
# ============================================================================
fig, ax = plt.subplots(figsize=(16, 6), dpi=300)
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
    f"✅ Deploy: {rankings[0][0]}",
    f"🔄 Backup: {rankings[1][0]}",
    f"🚀 Develop: {rankings[2][0]}",
    'Production Ready',
    'Research Grade',
    'Needs Work',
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

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "="*80)
print("INDIVIDUAL PANELS EXTRACTED SUCCESSFULLY")
print("="*80)
print(f"\n📁 Output folder: {output_dir}/")
print("\n📊 Individual figures created:")
print("  1️⃣  01_model_rankings.png")
print("  2️⃣  02_judge_comparison.png")
print("  3️⃣  03_performance_consistency.png")
print("  4️⃣  04_patient_performance_line.png")
print("  5️⃣  05_metrics_radar.png")
print("  6️⃣  06_metrics_summary_table.png")
print("\n✨ Each figure is:")
print("  ✓ High-resolution (300 DPI)")
print("  ✓ Publication-ready")
print("  ✓ Standalone and ready to use")
print("  ✓ Perfect for presentations or reports")
print("\n💡 Original combined image still available at:")
print("  visualizations/executive_summary_panel.png")
print("="*80)
