#!/usr/bin/env python3
"""
Judge2 Web Dashboard Visualizations as PNG
Creates PNG versions of the 4 main interactive charts from the web interface
"""

import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

# Setup paths - resolve to absolute path
# Script: judge2/code/generate_dashboard_pngs.py
# Need: judge2/visualizations and judge2/results
script_file = Path(__file__).resolve()
judge2_dir = script_file.parent.parent  # judge2 dir
results_dir = judge2_dir / "results"     # judge2/results
viz_dir = judge2_dir / "visualizations"  # judge2/visualizations
viz_dir.mkdir(exist_ok=True)

print("📊 Loading data from Judge2 metrics...")

# Load data
patients = []
models_data = {}

with open(results_dir / "judge2_metrics_summary.csv") as f:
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
            'recommendation': row['Recommendation']
        }

patients = sorted([p for p in patients if p.startswith('Patient_')], 
                 key=lambda x: int(x.split('_')[1]))

print(f"✓ Loaded {len(patients)} patients across {len(models_data)} models\n")

# Color scheme for consistency with dashboard
colors = {
    'Eeyore': 'rgb(231, 76, 60)',
    'GPT-5.2': 'rgb(52, 152, 219)',
    'Llama 3.1 70B': 'rgb(46, 204, 113)'
}

color_hex = {
    'Eeyore': '#E74C3C',
    'GPT-5.2': '#3498DB',
    'Llama 3.1 70B': '#2ECC71'
}

# ============================================================================
# CHART 1: Overall Scores by Model (Line Chart)
# ============================================================================
print("1️⃣  Creating: Overall Realism Scores by Model (Line Chart)...")

fig, ax = plt.subplots(figsize=(13, 6))

models = sorted(models_data.keys())
for model in models:
    scores = [models_data[model][p]['overall'] for p in patients]
    ax.plot(patients, scores, marker='o', linewidth=2.5, markersize=8, 
            label=model, color=color_hex[model], alpha=0.8)

ax.set_xlabel('Patient', fontsize=12, fontweight='bold')
ax.set_ylabel('Overall Realism Score', fontsize=12, fontweight='bold')
ax.set_title('Overall Realism Scores by Model', fontsize=14, fontweight='bold', pad=20)
ax.legend(fontsize=11, loc='lower right', framealpha=0.95)
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_ylim(0.2, 1.0)
ax.set_axisbelow(True)

# Rotate x-axis labels
plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')

plt.tight_layout()
output_path = viz_dir / "dashboard_01_overall_scores_line.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {output_path.name}")
plt.close()

# ============================================================================
# CHART 2: Component Metrics (Radar Chart)
# ============================================================================
print("2️⃣  Creating: Component Metrics (Radar Chart)...")

fig, ax = plt.subplots(figsize=(9, 9), subplot_kw=dict(projection='polar'))

metrics = ['overall', 'coherence', 'realism', 'emotional', 'engagement']
metric_labels = ['Overall\nRealism', 'Coherence', 'Realism', 'Emotional\nConsistency', 'Engagement']

# Number of metrics
num_vars = len(metrics)
angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
angles += angles[:1]  # Complete the circle

for model in models:
    values = []
    for metric in metrics:
        scores = [models_data[model][p][metric] for p in patients]
        values.append(np.mean(scores))
    values += values[:1]  # Complete the circle
    
    ax.plot(angles, values, 'o-', linewidth=2.5, markersize=8, 
            label=model, color=color_hex[model], alpha=0.8)
    ax.fill(angles, values, alpha=0.15, color=color_hex[model])

ax.set_xticks(angles[:-1])
ax.set_xticklabels(metric_labels, fontsize=11, fontweight='bold')
ax.set_ylim(0, 1.0)
ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'], fontsize=9)
ax.grid(True, alpha=0.3)
ax.legend(fontsize=11, loc='upper right', bbox_to_anchor=(1.3, 1.1))

plt.title('Component Metrics (Realism Evaluation)', fontsize=14, fontweight='bold', pad=20)
plt.tight_layout()
output_path = viz_dir / "dashboard_02_metrics_radar.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {output_path.name}")
plt.close()

# ============================================================================
# CHART 3: Recommendations Distribution (Bar Chart)
# ============================================================================
print("3️⃣  Creating: Recommendations Distribution (Bar Chart)...")

fig, ax = plt.subplots(figsize=(12, 6))

rec_types = ['RECOMMENDED', 'ACCEPTABLE', 'POOR', 'REJECT']
rec_colors = {
    'RECOMMENDED': '#2ECC71',
    'ACCEPTABLE': '#F39C12',
    'POOR': '#E74C3C',
    'REJECT': '#C0392B'
}

x_pos = np.arange(len(models))
width = 0.2

for i, rec_type in enumerate(rec_types):
    counts = []
    for model in models:
        recs = [models_data[model][p]['recommendation'] for p in patients]
        count = sum(1 for r in recs if r.startswith(rec_type))
        counts.append(count)
    
    offset = (i - 1.5) * width
    bars = ax.bar(x_pos + offset, counts, width, label=rec_type, 
                  color=rec_colors[rec_type], edgecolor='black', linewidth=1, alpha=0.85)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        if height > 0:
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                   f'{int(height)}', ha='center', va='bottom', fontsize=9, fontweight='bold')

ax.set_xlabel('Model', fontsize=12, fontweight='bold')
ax.set_ylabel('Count', fontsize=12, fontweight='bold')
ax.set_title('Realism Evaluation - Recommendations Distribution', fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x_pos)
ax.set_xticklabels(models, fontsize=11, fontweight='bold')
ax.set_ylim(0, 11)
ax.legend(fontsize=10, loc='upper right')
ax.grid(axis='y', alpha=0.3, linestyle='--')
ax.set_axisbelow(True)

plt.tight_layout()
output_path = viz_dir / "dashboard_03_recommendations_bar.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {output_path.name}")
plt.close()

# ============================================================================
# CHART 4: Realism Scores by Patient (Grouped Bar Chart)
# ============================================================================
print("4️⃣  Creating: Realism Scores by Patient (Grouped Bar Chart)...")

fig, ax = plt.subplots(figsize=(14, 6))

x_pos = np.arange(len(patients))
width = 0.25

for i, model in enumerate(models):
    realism_scores = [models_data[model][p]['realism'] for p in patients]
    offset = (i - 1) * width
    
    bars = ax.bar(x_pos + offset, realism_scores, width, label=model,
                  color=color_hex[model], edgecolor='black', linewidth=1, alpha=0.85)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.02,
               f'{height:.2f}', ha='center', va='bottom', fontsize=8)

ax.set_xlabel('Patient', fontsize=12, fontweight='bold')
ax.set_ylabel('Realism Score', fontsize=12, fontweight='bold')
ax.set_title('Realism Scores by Patient', fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x_pos)
ax.set_xticklabels(patients, fontsize=11, fontweight='bold', rotation=45, ha='right')
ax.set_ylim(0, 1.0)
ax.legend(fontsize=11, loc='lower right')
ax.grid(axis='y', alpha=0.3, linestyle='--')
ax.set_axisbelow(True)

plt.tight_layout()
output_path = viz_dir / "dashboard_04_realism_grouped.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {output_path.name}")
plt.close()

# ============================================================================
# Summary
# ============================================================================
print("\n" + "="*70)
print("✨ WEB DASHBOARD CHARTS CREATED AS PNG!")
print("="*70)

charts_created = [
    ("dashboard_01_overall_scores_line.png", "Line chart showing realism scores across patients"),
    ("dashboard_02_metrics_radar.png", "Radar chart comparing all realism metrics"),
    ("dashboard_03_recommendations_bar.png", "Bar chart of recommendation distribution"),
    ("dashboard_04_realism_grouped.png", "Grouped bars by patient and model"),
]

print("\n📊 All 4 Dashboard Charts:")
for filename, desc in charts_created:
    filepath = viz_dir / filename
    if filepath.exists():
        size_kb = filepath.stat().st_size // 1024
        print(f"   ✓ {filename} ({size_kb} KB)")
        print(f"     └─ {desc}")

print(f"\n📁 Location: {viz_dir}")
print("\n💡 These match the interactive web dashboard visualizations")
print("   Use these PNG files for:")
print("   - Presentations and reports")
print("   - Publications and papers")
print("   - Document embedding")
print("   - High-resolution printing")
