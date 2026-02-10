#!/usr/bin/env python3
"""
Judge2 Visualization Generator
Creates actual PNG image files for all Judge2 evaluation results
"""

import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

# Setup paths
script_file = Path(__file__).resolve()
script_dir = script_file.parent.parent  # judge2/code -> judge2
results_dir = script_dir / "results"
viz_dir = script_dir / "visualizations"
viz_dir.mkdir(exist_ok=True)

print(f"📊 Loading data from Judge2 metrics...")

# Load data
patients = []
models_data = {}

csv_file = results_dir / "judge2_metrics_summary.csv"
if not csv_file.exists():
    print(f"❌ Error: {csv_file} not found. Run evaluation first.")
    exit(1)

with open(csv_file) as f:
    reader = csv.DictReader(f)
    for row in reader:
        model = row['Model']
        patient = row['Patient']
        
        if patient not in patients:
            patients.append(patient)
        
        if model not in models_data:
            models_data[model] = {}
        
        models_data[model][patient] = {
            'overall': float(row['Overall_Score']),
            'coherence': float(row['Coherence']),
            'realism': float(row['Realism']),
            'emotional': float(row['Emotional_Consistency']),
            'engagement': float(row['Engagement']),
            'windows': int(row['Windows_Evaluated']),
            'recommendation': row['Recommendation']
        }

patients = sorted([p for p in patients if p.startswith('Patient_')], 
                 key=lambda x: int(x.split('_')[1]))

print(f"✓ Loaded {len(patients)} patients across {len(models_data)} models\n")

# Color scheme
colors = {
    'Eeyore': '#E74C3C',
    'GPT-5.2': '#3498DB',
    'Llama 3.1 70B': '#2ECC71'
}

# ============================================================================
# FIGURE 1: Patient-Level Overall Scores (5x2 grid)
# ============================================================================
print("1️⃣  Generating FIGURE 1: Patient-level overall scores...")

fig, axes = plt.subplots(5, 2, figsize=(14, 18))
axes = axes.flatten()

for idx, patient in enumerate(patients):
    ax = axes[idx]
    models = sorted(models_data.keys())
    scores = [models_data[m][patient]['overall'] for m in models]
    bars = ax.bar(models, scores, color=[colors[m] for m in models], 
                   edgecolor='black', linewidth=1.5, alpha=0.8)
    
    # Add value labels
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    ax.set_ylim(0, 1.0)
    ax.set_ylabel('Overall Score', fontsize=10, fontweight='bold')
    ax.set_title(f'{patient}', fontsize=11, fontweight='bold')
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)
    
    # Recommendation lines
    ax.axhline(y=0.75, color='green', linestyle='--', linewidth=2, alpha=0.5)
    ax.axhline(y=0.55, color='orange', linestyle='--', linewidth=2, alpha=0.5)

axes[0].legend(['0.75 threshold', '0.55 threshold'], loc='upper left', fontsize=8)
plt.tight_layout()
output_path = viz_dir / "01_patient_level_overall_scores.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {output_path.name}")
plt.close()

# ============================================================================
# FIGURE 2: Aggregated Overall Scores with Error Bars
# ============================================================================
print("2️⃣  Generating FIGURE 2: Aggregated overall scores...")

fig, ax = plt.subplots(figsize=(10, 6))

models = sorted(models_data.keys())
means = []
stds = []

for model in models:
    scores = [models_data[model][p]['overall'] for p in patients]
    means.append(np.mean(scores))
    stds.append(np.std(scores))

x_pos = np.arange(len(models))
bars = ax.bar(x_pos, means, yerr=stds, capsize=10, 
              color=[colors[m] for m in models], 
              edgecolor='black', linewidth=2, alpha=0.8, ecolor='black')

for i, (bar, mean, std) in enumerate(zip(bars, means, stds)):
    ax.text(bar.get_x() + bar.get_width()/2., mean + std + 0.02,
            f'{mean:.3f}±{std:.3f}', ha='center', va='bottom', 
            fontsize=11, fontweight='bold')

ax.set_xticks(x_pos)
ax.set_xticklabels(models, fontsize=11, fontweight='bold')
ax.set_ylabel('Overall Score', fontsize=12, fontweight='bold')
ax.set_title('Judge2: Aggregated Overall Scores (with Error Bars)', 
             fontsize=14, fontweight='bold')
ax.set_ylim(0, 1.0)
ax.grid(axis='y', alpha=0.3, linestyle='--')
ax.axhline(y=0.75, color='green', linestyle='--', linewidth=2, alpha=0.5, label='RECOMMENDED')
ax.axhline(y=0.55, color='orange', linestyle='--', linewidth=2, alpha=0.5, label='ACCEPTABLE')
ax.legend(fontsize=10)

plt.tight_layout()
output_path = viz_dir / "02_aggregated_overall_scores.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {output_path.name}")
plt.close()

# ============================================================================
# FIGURE 3: Component Metrics Comparison
# ============================================================================
print("3️⃣  Generating FIGURE 3: Component metrics comparison...")

fig, ax = plt.subplots(figsize=(12, 6))

metrics = ['overall', 'coherence', 'realism', 'emotional', 'engagement']
metric_labels = ['Overall', 'Coherence', 'Realism', 'Emotional', 'Engagement']
x = np.arange(len(metric_labels))
width = 0.25

for i, model in enumerate(sorted(models_data.keys())):
    means = []
    for metric in metrics:
        scores = [models_data[model][p][metric] for p in patients]
        means.append(np.mean(scores))
    
    offset = (i - 1) * width
    bars = ax.bar(x + offset, means, width, label=model, 
                  color=colors[model], edgecolor='black', linewidth=1.5, alpha=0.8)
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                f'{height:.2f}', ha='center', va='bottom', fontsize=8)

ax.set_ylabel('Score', fontsize=12, fontweight='bold')
ax.set_title('Judge2: Component Metrics Comparison', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(metric_labels, fontsize=11)
ax.legend(fontsize=10, loc='lower right')
ax.set_ylim(0, 1.0)
ax.grid(axis='y', alpha=0.3, linestyle='--')

plt.tight_layout()
output_path = viz_dir / "03_component_metrics.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {output_path.name}")
plt.close()

# ============================================================================
# FIGURE 4: Heatmap (Patients x Models)
# ============================================================================
print("4️⃣  Generating FIGURE 4: Heatmap...")

fig, ax = plt.subplots(figsize=(8, 10))

models = sorted(models_data.keys())
data_matrix = np.zeros((len(patients), len(models)))

for i, patient in enumerate(patients):
    for j, model in enumerate(models):
        data_matrix[i, j] = models_data[model][patient]['overall']

im = ax.imshow(data_matrix, cmap='RdYlGn', aspect='auto', vmin=0, vmax=1)

ax.set_xticks(np.arange(len(models)))
ax.set_yticks(np.arange(len(patients)))
ax.set_xticklabels(models, fontsize=10, fontweight='bold')
ax.set_yticklabels(patients, fontsize=9)

cbar = plt.colorbar(im, ax=ax)
cbar.set_label('Overall Score', fontsize=11, fontweight='bold')

for i in range(len(patients)):
    for j in range(len(models)):
        text = ax.text(j, i, f'{data_matrix[i, j]:.2f}',
                      ha="center", va="center", color="black", fontsize=8, fontweight='bold')

ax.set_title('Judge2 Heatmap: Overall Scores (Patients × Models)', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_xlabel('Model', fontsize=12, fontweight='bold')
ax.set_ylabel('Patient', fontsize=12, fontweight='bold')

plt.tight_layout()
output_path = viz_dir / "04_heatmap_scores.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {output_path.name}")
plt.close()

# ============================================================================
# FIGURE 5: Box Plots
# ============================================================================
print("5️⃣  Generating FIGURE 5: Box plots...")

fig, ax = plt.subplots(figsize=(10, 6))

models = sorted(models_data.keys())
data_to_plot = []

for model in models:
    scores = [models_data[model][p]['overall'] for p in patients]
    data_to_plot.append(scores)

bp = ax.boxplot(data_to_plot, labels=models, patch_artist=True, 
                 notch=True, showmeans=True,
                 meanprops=dict(marker='D', markerfacecolor='red', markeredgecolor='red', markersize=8))

for patch, model in zip(bp['boxes'], models):
    patch.set_facecolor(colors[model])
    patch.set_alpha(0.7)

ax.set_ylabel('Overall Score', fontsize=12, fontweight='bold')
ax.set_title('Judge2: Score Distribution by Model', fontsize=14, fontweight='bold')
ax.set_ylim(0.4, 1.0)
ax.grid(axis='y', alpha=0.3, linestyle='--')
ax.axhline(y=0.75, color='green', linestyle='--', linewidth=2, alpha=0.5, label='RECOMMENDED')
ax.axhline(y=0.55, color='orange', linestyle='--', linewidth=2, alpha=0.5, label='ACCEPTABLE')
ax.legend(fontsize=10)

plt.tight_layout()
output_path = viz_dir / "05_boxplots_distribution.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {output_path.name}")
plt.close()

# ============================================================================
# FIGURE 6: Recommendation Distribution
# ============================================================================
print("6️⃣  Generating FIGURE 6: Recommendation distribution...")

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

rec_colors = {
    'RECOMMENDED': '#2ECC71',
    'ACCEPTABLE': '#F39C12',
    'POOR': '#E74C3C',
    'REJECT': '#C0392B'
}

for ax, model in enumerate(sorted(models_data.keys())):
    recs = [models_data[model][p]['recommendation'] for p in patients]
    
    rec_types = {}
    for rec in recs:
        rec_type = rec.split(' - ')[0].strip()
        rec_types[rec_type] = rec_types.get(rec_type, 0) + 1
    
    labels = ['RECOMMENDED', 'ACCEPTABLE', 'POOR', 'REJECT']
    sizes = [rec_types.get(l, 0) for l in labels]
    
    labels_filtered = [l for l, s in zip(labels, sizes) if s > 0]
    sizes_filtered = [s for s in sizes if s > 0]
    colors_filtered = [rec_colors[l] for l in labels_filtered]
    
    axes[ax].pie(sizes_filtered, labels=labels_filtered, autopct='%1.0f%%',
                 colors=colors_filtered, startangle=90, textprops={'fontsize': 10, 'fontweight': 'bold'})
    axes[ax].set_title(f'{model}\n({sum(sizes_filtered)} evaluations)', 
                       fontsize=12, fontweight='bold')

plt.suptitle('Judge2: Recommendations by Model', fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()
output_path = viz_dir / "06_recommendation_distribution.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {output_path.name}")
plt.close()

# ============================================================================
# Summary
# ============================================================================
print("\n" + "="*70)
print("✨ JUDGE2 VISUALIZATION GENERATION COMPLETE!")
print("="*70)

for i, model in enumerate(sorted(models_data.keys()), 1):
    scores = [models_data[model][p]['overall'] for p in patients]
    recs = [models_data[model][p]['recommendation'] for p in patients]
    recommended = sum(1 for r in recs if r.startswith('RECOMMENDED'))
    
    print(f"\n{model}:")
    print(f"  Average Score: {np.mean(scores):.3f}")
    print(f"  Std Dev: {np.std(scores):.3f}")
    print(f"  Min/Max: {np.min(scores):.3f} / {np.max(scores):.3f}")
    print(f"  Recommended: {recommended}/10")

print(f"\n📁 All figures saved to: {viz_dir}")
