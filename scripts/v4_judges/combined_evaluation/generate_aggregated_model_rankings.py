#!/usr/bin/env python3
"""
Generate aggregated model rankings by combining Judge1 and Judge2 scores.
Creates visualizations to help teams decide which model performed best.
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# Load combined results
csv_path = Path('combined_evaluation_all_results.csv')
df = pd.read_csv(csv_path)

print("=" * 70)
print("AGGREGATED MODEL PERFORMANCE ANALYSIS")
print("=" * 70)

# Normalize scores to 0-1 scale for fair comparison
# Judge1 ranges 0.519-0.905, Judge2 ranges 0.305-0.557
j1_min, j1_max = df['judge1_overall'].min(), df['judge1_overall'].max()
j2_min, j2_max = df['judge2_overall'].min(), df['judge2_overall'].max()

df['judge1_normalized'] = (df['judge1_overall'] - j1_min) / (j1_max - j1_min)
df['judge2_normalized'] = (df['judge2_overall'] - j2_min) / (j2_max - j2_min)

# Create aggregated score (average of normalized scores)
df['aggregated_score'] = (df['judge1_normalized'] + df['judge2_normalized']) / 2

# Create rating based on aggregated score
def get_rating(score):
    if score >= 0.7:
        return "Excellent"
    elif score >= 0.55:
        return "Good"
    elif score >= 0.4:
        return "Acceptable"
    else:
        return "Poor"

df['overall_rating'] = df['aggregated_score'].apply(get_rating)

# Print summary table
print("\n📊 AGGREGATED SCORES BY MODEL AND PATIENT\n")
pivot_table = df.pivot_table(
    values='aggregated_score',
    index='patient',
    columns='model',
    aggfunc='first'
)
print(pivot_table.to_string())

# Model rankings
print("\n\n🏆 MODEL RANKINGS (By Average Aggregated Score)\n")
model_stats = df.groupby('model').agg({
    'aggregated_score': ['mean', 'std', 'min', 'max', 'count']
}).round(4)
model_stats.columns = ['Average', 'Std Dev', 'Min', 'Max', 'Count']
model_stats = model_stats.sort_values('Average', ascending=False)
print(model_stats.to_string())

# Print rankings as readable list
print("\n📈 RANKING:")
for idx, (model, row) in enumerate(model_stats.iterrows(), 1):
    print(f"  {idx}. {model:20s} → {row['Average']:.3f} avg (±{row['Std Dev']:.3f})")

# Detailed patient-by-patient breakdown
print("\n\n📋 DETAILED BREAKDOWN BY MODEL\n")
for model in ['Eeyore', 'GPT-5.2', 'Llama 3.1 70B']:
    model_data = df[df['model'] == model].sort_values('patient')
    avg_score = model_data['aggregated_score'].mean()
    print(f"\n{model} (Avg: {avg_score:.3f})")
    print("-" * 70)
    print(f"{'Patient':<15} {'Judge1':<10} {'Judge2':<10} {'Aggregated':<12} {'Rating'}")
    print("-" * 70)
    for _, row in model_data.iterrows():
        print(f"{row['patient']:<15} {row['judge1_overall']:<10.3f} {row['judge2_overall']:<10.3f} {row['aggregated_score']:<12.3f} {row['overall_rating']}")

# ============================================================================
# VISUALIZATION 1: Aggregated Scores Heatmap
# ============================================================================
print("\n\n✅ Generating visualizations...")

fig, ax = plt.subplots(figsize=(12, 6), dpi=300)

pivot_data = df.pivot_table(
    values='aggregated_score',
    index='patient',
    columns='model',
    aggfunc='first'
)

# Reorder columns and rows
pivot_data = pivot_data[['Eeyore', 'GPT-5.2', 'Llama 3.1 70B']]
pivot_data = pivot_data.sort_index()

im = ax.imshow(pivot_data.values, cmap='RdYlGn', aspect='auto', vmin=0, vmax=1)

ax.set_xticks(np.arange(len(pivot_data.columns)))
ax.set_yticks(np.arange(len(pivot_data.index)))
ax.set_xticklabels(pivot_data.columns, fontsize=11, fontweight='bold')
ax.set_yticklabels(pivot_data.index, fontsize=10)

# Add score values in cells
for i in range(len(pivot_data.index)):
    for j in range(len(pivot_data.columns)):
        text = ax.text(j, i, f'{pivot_data.values[i, j]:.2f}',
                      ha="center", va="center", color="black", fontsize=10, fontweight='bold')

ax.set_xlabel('Model', fontsize=12, fontweight='bold')
ax.set_ylabel('Patient', fontsize=12, fontweight='bold')
ax.set_title('Aggregated Quality Scores\n(Combined Judge1 Fidelity + Judge2 Realism)', 
             fontsize=14, fontweight='bold', pad=20)

cbar = plt.colorbar(im, ax=ax)
cbar.set_label('Aggregated Score', rotation=270, labelpad=20, fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/05_aggregated_scores_heatmap.png', dpi=300, bbox_inches='tight')
print("  ✓ Saved: 05_aggregated_scores_heatmap.png")
plt.close()

# ============================================================================
# VISUALIZATION 2: Model Ranking Comparison
# ============================================================================
fig, ax = plt.subplots(figsize=(10, 6), dpi=300)

model_avgs = df.groupby('model')['aggregated_score'].mean().sort_values(ascending=False)
colors = ['#2ecc71' if i == 0 else '#3498db' if i == 1 else '#e74c3c' 
          for i in range(len(model_avgs))]

bars = ax.bar(range(len(model_avgs)), model_avgs.values, color=colors, edgecolor='black', linewidth=2)

# Add value labels on bars
for i, (bar, val) in enumerate(zip(bars, model_avgs.values)):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
           f'{val:.3f}', ha='center', va='bottom', fontsize=12, fontweight='bold')

ax.set_xticks(range(len(model_avgs)))
ax.set_xticklabels(model_avgs.index, fontsize=12, fontweight='bold')
ax.set_ylabel('Average Aggregated Score', fontsize=12, fontweight='bold')
ax.set_title('Model Rankings: Overall Quality Assessment\n(Higher is Better)', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_ylim(0, 1)
ax.grid(axis='y', alpha=0.3, linestyle='--')

# Add ranking labels
for i, model in enumerate(model_avgs.index):
    rank = ['🥇 1st', '🥈 2nd', '🥉 3rd'][i]
    ax.text(i, 0.05, rank, ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/06_model_rankings.png', dpi=300, bbox_inches='tight')
print("  ✓ Saved: 06_model_rankings.png")
plt.close()

# ============================================================================
# VISUALIZATION 3: Per-Patient Performance Comparison
# ============================================================================
fig, ax = plt.subplots(figsize=(14, 7), dpi=300)

models = ['Eeyore', 'GPT-5.2', 'Llama 3.1 70B']
patients = sorted(df['patient'].unique())
x = np.arange(len(patients))
width = 0.25

for idx, model in enumerate(models):
    model_data = df[df['model'] == model].sort_values('patient')
    scores = model_data['aggregated_score'].values
    ax.bar(x + idx * width, scores, width, label=model, edgecolor='black', linewidth=1)

ax.set_xlabel('Patient', fontsize=12, fontweight='bold')
ax.set_ylabel('Aggregated Score', fontsize=12, fontweight='bold')
ax.set_title('Model Performance Across All Patients\n(Side-by-Side Comparison)', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x + width)
ax.set_xticklabels(patients)
ax.legend(fontsize=11, loc='lower right')
ax.set_ylim(0, 1)
ax.grid(axis='y', alpha=0.3, linestyle='--')

plt.tight_layout()
plt.savefig('visualizations/07_per_patient_comparison.png', dpi=300, bbox_inches='tight')
print("  ✓ Saved: 07_per_patient_comparison.png")
plt.close()

# ============================================================================
# VISUALIZATION 4: Score Distribution by Model
# ============================================================================
fig, axes = plt.subplots(1, 3, figsize=(15, 5), dpi=300)

for idx, model in enumerate(['Eeyore', 'GPT-5.2', 'Llama 3.1 70B']):
    model_data = df[df['model'] == model]['aggregated_score']
    ax = axes[idx]
    
    ax.hist(model_data, bins=5, color=['#e74c3c', '#3498db', '#2ecc71'][idx], 
            edgecolor='black', linewidth=1.5, alpha=0.7)
    ax.axvline(model_data.mean(), color='black', linestyle='--', linewidth=2, label=f'Mean: {model_data.mean():.3f}')
    
    ax.set_xlabel('Aggregated Score', fontsize=11, fontweight='bold')
    ax.set_ylabel('Frequency', fontsize=11, fontweight='bold')
    ax.set_title(model, fontsize=12, fontweight='bold')
    ax.set_xlim(0, 1)
    ax.legend(fontsize=10)
    ax.grid(axis='y', alpha=0.3, linestyle='--')

fig.suptitle('Score Distribution by Model', fontsize=14, fontweight='bold', y=1.00)
plt.tight_layout()
plt.savefig('visualizations/08_score_distribution.png', dpi=300, bbox_inches='tight')
print("  ✓ Saved: 08_score_distribution.png")
plt.close()

# ============================================================================
# Save aggregated data to CSV and JSON
# ============================================================================
output_df = df[['model', 'patient', 'judge1_overall', 'judge2_overall', 
                'judge1_normalized', 'judge2_normalized', 'aggregated_score', 'overall_rating']].copy()
output_df = output_df.sort_values(['model', 'patient'])

output_df.to_csv('aggregated_model_results.csv', index=False)
print("\n  ✓ Saved: aggregated_model_results.csv")

# Save JSON
output_dict = {
    'model_rankings': model_stats[['Average', 'Std Dev']].to_dict('index'),
    'all_results': json.loads(output_df.to_json(orient='records')),
    'summary': {
        'total_evaluations': len(df),
        'models': len(df['model'].unique()),
        'patients_per_model': len(df[df['model'] == 'Eeyore']),
        'best_model': model_avgs.index[0],
        'best_score': float(model_avgs.values[0])
    }
}

with open('aggregated_model_results.json', 'w') as f:
    json.dump(output_dict, f, indent=2)
print("  ✓ Saved: aggregated_model_results.json")

print("\n" + "=" * 70)
print("✅ ALL VISUALIZATIONS GENERATED SUCCESSFULLY")
print("=" * 70)
