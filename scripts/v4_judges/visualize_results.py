#!/usr/bin/env python3
"""
V4 Judge1 Visualization - Simple Patient Level & Model Comparison
Creates visualizations without numpy/pandas complexity
"""

import json
import csv
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for headless server
import matplotlib.pyplot as plt
from pathlib import Path

results_dir = Path(__file__).parent / "results"
output_dir = results_dir / "visualizations"
output_dir.mkdir(exist_ok=True)

# ============================================================================
# LOAD DATA FROM CSV
# ============================================================================

patients = []
models_data = {}  # model -> {patient -> scores}

with open(results_dir / "judge1_metrics_summary.csv") as f:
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
            'language': float(row['Language_Coherence']),
            'engagement': float(row['Engagement_Quality']),
            'fidelity': float(row['Profile_Fidelity']),
            'windows': int(row['Windows_Evaluated']),
            'recommendation': row['Recommendation']
        }

patients_sorted = sorted([p for p in patients if p.startswith('Patient_')], 
                        key=lambda x: int(x.split('_')[1]))

print("Data loaded:")
print(f"  Patients: {len(patients_sorted)}")
print(f"  Models: {list(models_data.keys())}")

# ============================================================================
# 1. PATIENT-LEVEL - Overall Scores per Patient
# ============================================================================

fig, axes = plt.subplots(5, 2, figsize=(14, 18))
fig.suptitle('Judge1 Evaluation - Patient Level Overall Scores', fontsize=16, fontweight='bold')

colors = {'Eeyore': '#E74C3C', 'GPT-5.2': '#3498DB', 'Llama 3.1 70B': '#2ECC71'}

for idx, patient in enumerate(patients_sorted):
    ax = axes[idx // 2, idx % 2]
    
    scores = []
    model_names = []
    bar_colors = []
    
    for model in ['Eeyore', 'GPT-5.2', 'Llama 3.1 70B']:
        if patient in models_data[model]:
            scores.append(models_data[model][patient]['overall'])
            model_names.append(model)
            bar_colors.append(colors[model])
    
    # Sort by score
    scored = sorted(zip(scores, model_names, bar_colors), reverse=True)
    scores_sorted, model_names_sorted, bar_colors_sorted = zip(*scored) if scored else ([], [], [])
    
    # Create horizontal bar chart
    y_pos = range(len(model_names_sorted))
    bars = ax.barh(y_pos, scores_sorted, color=bar_colors_sorted, edgecolor='black', linewidth=1.5)
    
    # Add value labels
    for i, (score, model) in enumerate(zip(scores_sorted, model_names_sorted)):
        ax.text(score + 0.02, i, f'{score:.3f}', va='center', fontweight='bold')
    
    # Reference lines
    ax.axvline(x=0.75, color='green', linestyle='--', linewidth=1.5, alpha=0.6)
    ax.axvline(x=0.55, color='orange', linestyle='--', linewidth=1.5, alpha=0.6)
    
    ax.set_xlim(0, 1.0)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(model_names_sorted)
    ax.set_xlabel('Overall Score', fontweight='bold')
    ax.set_title(patient, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    
    if idx == 0:
        # Add legend
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='green', alpha=0.6, label='RECOMMENDED (≥0.75)'),
            Patch(facecolor='orange', alpha=0.6, label='ACCEPTABLE (0.55-0.75)')
        ]
        ax.legend(handles=legend_elements, loc='lower right', fontsize=8)

plt.tight_layout()
plt.savefig(output_dir / "01_patient_level_overall_scores.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 01_patient_level_overall_scores.png")
plt.close()

# ============================================================================
# 2. AGGREGATED - Overall Scores with Error Bars
# ============================================================================

fig, ax = plt.subplots(figsize=(12, 7))

models = ['Eeyore', 'GPT-5.2', 'Llama 3.1 70B']

# Calculate stats
means = []
stds = []

for model in models:
    scores = [models_data[model][p]['overall'] for p in patients_sorted if p in models_data[model]]
    mean = sum(scores) / len(scores)
    variance = sum((s - mean) ** 2 for s in scores) / len(scores)
    std = variance ** 0.5
    means.append(mean)
    stds.append(std)

# Determine colors based on score
def get_color(score):
    if score >= 0.75:
        return '#2ECC71'  # Green
    elif score >= 0.55:
        return '#F39C12'  # Orange
    elif score >= 0.40:
        return '#E74C3C'  # Red
    else:
        return '#C0392B'  # Dark red

bar_colors = [get_color(m) for m in means]

x_pos = range(len(models))
bars = ax.bar(x_pos, means, yerr=stds, capsize=10, color=bar_colors, alpha=0.7,
              edgecolor='black', linewidth=2, error_kw={'linewidth': 2})

# Add value labels
for i, (mean, std) in enumerate(zip(means, stds)):
    ax.text(i, mean + std + 0.05, f'{mean:.3f}', ha='center', fontweight='bold', fontsize=12)
    ax.text(i, 0.95, f'±{std:.3f}', ha='center', fontsize=9, style='italic')

# Reference lines
ax.axhline(y=0.75, color='green', linestyle='--', linewidth=2, alpha=0.6, label='RECOMMENDED')
ax.axhline(y=0.55, color='orange', linestyle='--', linewidth=2, alpha=0.6, label='ACCEPTABLE')
ax.axhline(y=0.40, color='red', linestyle='--', linewidth=2, alpha=0.6, label='POOR')

ax.set_ylabel('Average Overall Score', fontweight='bold', fontsize=12)
ax.set_xlabel('Model', fontweight='bold', fontsize=12)
ax.set_title('Judge1 Evaluation - Aggregated Model Comparison\n(Overall Scores with Std Dev)', 
             fontweight='bold', fontsize=14)
ax.set_xticks(x_pos)
ax.set_xticklabels(models, fontsize=12)
ax.set_ylim(0, 1.05)
ax.legend(fontsize=11, loc='lower right')
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(output_dir / "02_aggregated_overall_scores.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 02_aggregated_overall_scores.png")
plt.close()

# ============================================================================
# 3. AGGREGATED - Component Metrics
# ============================================================================

fig, ax = plt.subplots(figsize=(12, 7))

metrics = ['overall', 'language', 'engagement', 'fidelity']
metric_labels = ['Overall Score', 'Language\nCoherence', 'Engagement\nQuality', 'Profile\nFidelity']

# Calculate averages
metric_averages = {}
for model in models:
    metric_averages[model] = {}
    for metric in metrics:
        scores = [models_data[model][p][metric] for p in patients_sorted if p in models_data[model]]
        metric_averages[model][metric] = sum(scores) / len(scores) if scores else 0

x = range(len(metric_labels))
width = 0.25

for i, model in enumerate(models):
    values = [metric_averages[model][m] for m in metrics]
    x_pos = [p + (i - 1) * width for p in x]
    ax.bar(x_pos, values, width, label=model, color=colors[model], alpha=0.8, edgecolor='black', linewidth=1.5)

# Reference lines
ax.axhline(y=0.75, color='green', linestyle='--', linewidth=1.5, alpha=0.4)
ax.axhline(y=0.55, color='orange', linestyle='--', linewidth=1.5, alpha=0.4)

ax.set_ylabel('Average Score', fontweight='bold', fontsize=12)
ax.set_title('Judge1 Evaluation - Component Metrics by Model\n(Aggregated across all 10 patients)',
             fontweight='bold', fontsize=14)
ax.set_xticks(x)
ax.set_xticklabels(metric_labels, fontsize=11)
ax.set_ylim(0, 1.05)
ax.legend(fontsize=11)
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(output_dir / "03_aggregated_component_metrics.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 03_aggregated_component_metrics.png")
plt.close()

# ============================================================================
# 4. HEATMAP - All Patients x Models
# ============================================================================

fig, ax = plt.subplots(figsize=(10, 8))

# Build matrix
matrix = []
for patient in patients_sorted:
    row = []
    for model in models:
        if patient in models_data[model]:
            row.append(models_data[model][patient]['overall'])
        else:
            row.append(0.5)
    matrix.append(row)

# Create heatmap using imshow
im = ax.imshow(matrix, cmap='RdYlGn', aspect='auto', vmin=0.4, vmax=1.0)

# Set ticks and labels
ax.set_xticks(range(len(models)))
ax.set_yticks(range(len(patients_sorted)))
ax.set_xticklabels(models)
ax.set_yticklabels(patients_sorted)

# Add text annotations
for i in range(len(patients_sorted)):
    for j in range(len(models)):
        value = matrix[i][j]
        text_color = "black" if 0.4 < value < 0.8 else "white"
        ax.text(j, i, f'{value:.3f}', ha="center", va="center",
               color=text_color, fontweight='bold', fontsize=10)

# Colorbar
cbar = plt.colorbar(im, ax=ax, label='Overall Score')

ax.set_title('Judge1 Evaluation - Overall Scores Heatmap\n(Patient × Model)',
            fontweight='bold', fontsize=14, pad=20)
ax.set_xlabel('Model', fontweight='bold', fontsize=12)
ax.set_ylabel('Patient', fontweight='bold', fontsize=12)

plt.tight_layout()
plt.savefig(output_dir / "04_heatmap_overall_scores.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 04_heatmap_overall_scores.png")
plt.close()

# ============================================================================
# 5. BOX PLOTS - Score Distributions
# ============================================================================

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Judge1 Evaluation - Score Distributions by Model', fontweight='bold', fontsize=14)

metrics_to_plot = [
    ('overall', 'Overall Score'),
    ('language', 'Language Coherence'),
    ('engagement', 'Engagement Quality'),
    ('fidelity', 'Profile Fidelity')
]

for idx, (metric, label) in enumerate(metrics_to_plot):
    ax = axes[idx // 2, idx % 2]
    
    scores_by_model = [[], [], []]
    for i, model in enumerate(models):
        scores = [models_data[model][p][metric] for p in patients_sorted if p in models_data[model]]
        scores_by_model[i] = scores
    
    # Create box plot
    bp = ax.boxplot(scores_by_model, labels=models, patch_artist=True, notch=True, widths=0.6)
    
    # Color the boxes
    for patch, model in zip(bp['boxes'], models):
        patch.set_facecolor(colors[model])
        patch.set_alpha(0.7)
    
    # Reference lines
    ax.axhline(y=0.75, color='green', linestyle='--', linewidth=1, alpha=0.4)
    ax.axhline(y=0.55, color='orange', linestyle='--', linewidth=1, alpha=0.4)
    
    ax.set_ylabel('Score', fontweight='bold')
    ax.set_title(label, fontweight='bold')
    ax.set_ylim(0, 1.05)
    ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(output_dir / "05_box_plots_distributions.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 05_box_plots_distributions.png")
plt.close()

# ============================================================================
# 6. RECOMMENDATION PIE CHARTS
# ============================================================================

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
fig.suptitle('Judge1 Evaluation - Recommendation Distribution by Model',
            fontweight='bold', fontsize=14)

rec_colors = {
    'RECOMMENDED': '#2ECC71',
    'ACCEPTABLE': '#F39C12',
    'POOR': '#E74C3C',
    'REJECT': '#C0392B'
}

for idx, model in enumerate(models):
    ax = axes[idx]
    
    # Count recommendations
    rec_counts = {'RECOMMENDED': 0, 'ACCEPTABLE': 0, 'POOR': 0, 'REJECT': 0}
    
    for patient in patients_sorted:
        if patient in models_data[model]:
            rec = models_data[model][patient]['recommendation']
            for rec_type in rec_counts.keys():
                if rec_type in rec:
                    rec_counts[rec_type] += 1
                    break
    
    # Filter out zeros
    labels = []
    sizes = []
    colors_pie = []
    for rec_type, count in rec_counts.items():
        if count > 0:
            labels.append(f'{rec_type}\n({count})')
            sizes.append(count)
            colors_pie.append(rec_colors[rec_type])
    
    # Pie chart
    ax.pie(sizes, labels=labels, autopct='%1.0f%%', colors=colors_pie, startangle=90,
          textprops={'fontsize': 9, 'fontweight': 'bold'})
    
    avg_score = sum(models_data[model][p]['overall'] for p in patients_sorted if p in models_data[model]) / len(patients_sorted)
    ax.set_title(f'{model}\n(Avg: {avg_score:.3f})', fontweight='bold', fontsize=11)

plt.tight_layout()
plt.savefig(output_dir / "06_recommendation_pie_charts.png", dpi=300, bbox_inches='tight')
print("✓ Saved: 06_recommendation_pie_charts.png")
plt.close()

# ============================================================================
# PRINT SUMMARY
# ============================================================================

print("\n" + "="*80)
print("JUDGE1 EVALUATION SUMMARY STATISTICS")
print("="*80)

for model in models:
    scores = [models_data[model][p]['overall'] for p in patients_sorted if p in models_data[model]]
    if scores:
        mean = sum(scores) / len(scores)
        variance = sum((s - mean) ** 2 for s in scores) / len(scores)
        std = variance ** 0.5
        
        print(f"\n{model}:")
        print(f"  Overall Score (Mean): {mean:.3f} ± {std:.3f}")
        print(f"  Overall Score (Min/Max): {min(scores):.3f} / {max(scores):.3f}")
        
        lang = sum(models_data[model][p]['language'] for p in patients_sorted if p in models_data[model]) / len(scores)
        eng = sum(models_data[model][p]['engagement'] for p in patients_sorted if p in models_data[model]) / len(scores)
        fid = sum(models_data[model][p]['fidelity'] for p in patients_sorted if p in models_data[model]) / len(scores)
        
        print(f"  Language Coherence: {lang:.3f}")
        print(f"  Engagement Quality: {eng:.3f}")
        print(f"  Profile Fidelity: {fid:.3f}")
        
        # Count recommendations
        rec_counts = {'RECOMMENDED': 0, 'ACCEPTABLE': 0, 'POOR': 0, 'REJECT': 0}
        for patient in patients_sorted:
            if patient in models_data[model]:
                rec = models_data[model][patient]['recommendation']
                for rec_type in rec_counts.keys():
                    if rec_type in rec:
                        rec_counts[rec_type] += 1
                        break
        
        print(f"  Recommendations:")
        for rec_type, count in rec_counts.items():
            if count > 0:
                print(f"    - {rec_type}: {count} patients")

print("\n" + "="*80)
print("All visualizations saved to:")
print(f"  {output_dir}")
print("="*80 + "\n")
