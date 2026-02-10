#!/usr/bin/env python3
"""
Visualize Judge 1 (Fidelity) scores alone for v2.5 results.
Shows all 5 models across both patients.
"""

import json
import matplotlib.pyplot as plt
import numpy as np

# Load patient 1 results
with open('../v2.5_results/patient1_v2.5_results_20260205_035615.json', 'r') as f:
    patient1_data = json.load(f)

# Load patient 2 results
with open('../v2.5_results/patient2_v2.5_results_20260205_074947.json', 'r') as f:
    patient2_data = json.load(f)

# Extract Judge 1 (Fidelity) scores
patient1_judge1 = {}
patient2_judge1 = {}

for model, results in patient1_data['model_results'].items():
    for judge_result in results['judge_results']:
        if judge_result['judge'] == 'Fidelity':
            patient1_judge1[model] = judge_result['composite_score']['overall']

for model, results in patient2_data['model_results'].items():
    for judge_result in results['judge_results']:
        if judge_result['judge'] == 'Fidelity':
            patient2_judge1[model] = judge_result['composite_score']['overall']

print("Judge 1 (Fidelity) Scores:")
print("\nPatient 1:")
for model, score in sorted(patient1_judge1.items(), key=lambda x: x[1], reverse=True):
    print(f"  {model:12} {score:.3f}")
print("\nPatient 2:")
for model, score in sorted(patient2_judge1.items(), key=lambda x: x[1], reverse=True):
    print(f"  {model:12} {score:.3f}")

# ==================== MAIN COMPARISON ====================
fig = plt.figure(figsize=(18, 14))
fig.suptitle('Judge 1 (Fidelity) - Profile Adherence Analysis\nAll Models x Both Patients', 
             fontsize=18, fontweight='bold', y=0.995)
fig.subplots_adjust(top=0.93, bottom=0.08, left=0.08, right=0.96, hspace=0.45, wspace=0.35)

# 1. Side-by-side bar comparison
ax1 = plt.subplot(2, 3, 1)
models = list(patient1_judge1.keys())
x = np.arange(len(models))
width = 0.35

p1_scores = [patient1_judge1[m] for m in models]
p2_scores = [patient2_judge1[m] for m in models]

bars1 = ax1.bar(x - width/2, p1_scores, width, label='Patient 1', color='steelblue', alpha=0.8, edgecolor='black')
bars2 = ax1.bar(x + width/2, p2_scores, width, label='Patient 2', color='coral', alpha=0.8, edgecolor='black')

ax1.set_ylabel('Fidelity Score', fontsize=12, fontweight='bold')
ax1.set_title('Patient Comparison by Model', fontsize=13, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(models, rotation=45, ha='right')
ax1.set_ylim(0, 1.0)
ax1.axhline(y=0.77, color='gold', linestyle='--', linewidth=1.5, alpha=0.5, label='Top tier (0.77+)')
ax1.legend(fontsize=10)
ax1.grid(axis='y', alpha=0.3)

for bar in bars1:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 0.02,
            f'{height:.3f}', ha='center', va='bottom', fontsize=9)
for bar in bars2:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 0.02,
            f'{height:.3f}', ha='center', va='bottom', fontsize=9)

# 2. Patient 1 ranking
ax2 = plt.subplot(2, 3, 2)
p1_sorted = sorted(patient1_judge1.items(), key=lambda x: x[1], reverse=True)
p1_names = [x[0] for x in p1_sorted]
p1_vals = [x[1] for x in p1_sorted]
colors1 = ['gold' if v >= 0.77 else 'silver' if v >= 0.66 else 'lightcoral' for v in p1_vals]
bars = ax2.barh(p1_names, p1_vals, color=colors1, alpha=0.8, edgecolor='black', linewidth=1.5)
ax2.set_xlabel('Fidelity Score', fontsize=12, fontweight='bold')
ax2.set_title('Patient 1 Ranking', fontsize=13, fontweight='bold')
ax2.set_xlim(0, 1.0)
for i, (bar, val) in enumerate(zip(bars, p1_vals)):
    medal = '🥇' if i == 0 else '🥈' if i == 1 else '🥉' if i == 2 else '  '
    ax2.text(val + 0.02, i, f'{val:.3f}', va='center', fontsize=11, fontweight='bold')
    ax2.text(-0.08, i, medal, va='center', fontsize=14)
ax2.grid(axis='x', alpha=0.3)

# 3. Patient 2 ranking
ax3 = plt.subplot(2, 3, 3)
p2_sorted = sorted(patient2_judge1.items(), key=lambda x: x[1], reverse=True)
p2_names = [x[0] for x in p2_sorted]
p2_vals = [x[1] for x in p2_sorted]
colors2 = ['gold' if v >= 0.77 else 'silver' if v >= 0.66 else 'lightcoral' for v in p2_vals]
bars = ax3.barh(p2_names, p2_vals, color=colors2, alpha=0.8, edgecolor='black', linewidth=1.5)
ax3.set_xlabel('Fidelity Score', fontsize=12, fontweight='bold')
ax3.set_title('Patient 2 Ranking', fontsize=13, fontweight='bold')
ax3.set_xlim(0, 1.0)
for i, (bar, val) in enumerate(zip(bars, p2_vals)):
    medal = '🥇' if i == 0 else '🥈' if i == 1 else '🥉' if i == 2 else '  '
    ax3.text(val + 0.02, i, f'{val:.3f}', va='center', fontsize=11, fontweight='bold')
    ax3.text(-0.08, i, medal, va='center', fontsize=14)
ax3.grid(axis='x', alpha=0.3)

# 4. Consistency analysis (delta between patients)
ax4 = plt.subplot(2, 3, 4)
deltas = [abs(patient1_judge1[m] - patient2_judge1[m]) for m in models]
colors_delta = ['gold' if d == 0 else 'lightgreen' if d < 0.05 else 'lightyellow' if d < 0.15 else 'lightcoral' for d in deltas]
bars = ax4.bar(models, deltas, color=colors_delta, alpha=0.8, edgecolor='black', linewidth=1.5)
ax4.set_ylabel('Score Difference (Δ)', fontsize=12, fontweight='bold')
ax4.set_title('Judge 1 Consistency Across Patients', fontsize=13, fontweight='bold')
ax4.set_xticklabels(models, rotation=45, ha='right')
ax4.grid(axis='y', alpha=0.3)
ax4.axhline(y=0.05, color='green', linestyle='--', linewidth=1, alpha=0.5, label='Excellent threshold (0.05)')
ax4.axhline(y=0.15, color='orange', linestyle='--', linewidth=1, alpha=0.5, label='Good threshold (0.15)')
ax4.legend(fontsize=9)

for bar, delta in zip(bars, deltas):
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height + 0.01,
            f'{delta:.3f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# 5. Radar chart - Patient 1
ax5 = plt.subplot(2, 3, 5, projection='polar')
angles = np.linspace(0, 2*np.pi, len(models), endpoint=False).tolist()
p1_radar = [patient1_judge1[m] for m in models]
angles += angles[:1]
p1_radar += p1_radar[:1]
ax5.plot(angles, p1_radar, 'o-', linewidth=3, label='Patient 1', color='steelblue', markersize=8)
ax5.fill(angles, p1_radar, alpha=0.25, color='steelblue')
ax5.set_xticks(angles[:-1])
ax5.set_xticklabels(models, fontsize=11, fontweight='bold')
ax5.set_ylim(0, 1.0)
ax5.set_title('Patient 1 Fidelity Profile', fontsize=13, fontweight='bold', pad=20)
ax5.grid(True, linewidth=0.8)

# 6. Radar chart - Patient 2
ax6 = plt.subplot(2, 3, 6, projection='polar')
p2_radar = [patient2_judge1[m] for m in models]
angles_2 = np.linspace(0, 2*np.pi, len(models), endpoint=False).tolist()
angles_2 += angles_2[:1]
p2_radar += p2_radar[:1]
ax6.plot(angles_2, p2_radar, 'o-', linewidth=3, label='Patient 2', color='coral', markersize=8)
ax6.fill(angles_2, p2_radar, alpha=0.25, color='coral')
ax6.set_xticks(angles_2[:-1])
ax6.set_xticklabels(models, fontsize=11, fontweight='bold')
ax6.set_ylim(0, 1.0)
ax6.set_title('Patient 2 Fidelity Profile', fontsize=13, fontweight='bold', pad=20)
ax6.grid(True, linewidth=0.8)

plt.savefig('../v2.5_results/judge1_fidelity_analysis_v2.5.png', dpi=150, bbox_inches='tight')
print("\n✓ Saved: judge1_fidelity_analysis_v2.5.png")
plt.close()

# ==================== DETAILED COMPARISON TABLE ====================
print("\n" + "="*80)
print("JUDGE 1 (FIDELITY) - DETAILED ANALYSIS")
print("="*80)

print(f"\n{'Model':<15} {'Patient 1':<12} {'Patient 2':<12} {'Δ (Delta)':<12} {'Consistency':<20}")
print("-" * 80)

for model in sorted(models, key=lambda m: (patient1_judge1[m] + patient2_judge1[m])/2, reverse=True):
    p1 = patient1_judge1[model]
    p2 = patient2_judge1[model]
    delta = abs(p1 - p2)
    
    if delta == 0:
        consistency = "PERFECT ✓✓"
    elif delta < 0.05:
        consistency = "EXCELLENT ✓"
    elif delta < 0.10:
        consistency = "Good"
    elif delta < 0.20:
        consistency = "Fair"
    else:
        consistency = "UNRELIABLE ✗"
    
    avg = (p1 + p2) / 2
    tier = "TOP TIER" if avg >= 0.77 else "Good" if avg >= 0.66 else "Fair" if avg >= 0.55 else "Poor"
    
    print(f"{model:<15} {p1:<12.3f} {p2:<12.3f} {delta:<12.3f} {consistency:<20} ({tier})")

print("\nKEY FINDINGS:")
print("- Judge 1 measures: Clinical profile adherence (fidelity)")
print("- Δ = 0.000: Model performs identically on both patients (most reliable)")
print("- Top tier: Score ≥ 0.77 (production ready)")
print("- Consistency: How stable is the model across different patient profiles?")

# ==================== SINGLE PATIENT FOCUSED ====================
# Patient 1 detailed breakdown
fig2 = plt.figure(figsize=(18, 7))
fig2.suptitle('Judge 1 (Fidelity) - Detailed Patient Analysis', fontsize=16, fontweight='bold', y=0.995)
fig2.subplots_adjust(top=0.90, bottom=0.12, left=0.08, right=0.96, hspace=0.4, wspace=0.3)

ax1 = plt.subplot(1, 3, 1)
scores = list(patient1_judge1.values())
colors = ['gold' if s >= 0.77 else 'silver' if s >= 0.66 else 'lightcoral' for s in scores]
bars = ax1.bar(range(len(models)), scores, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax1.set_xticks(range(len(models)))
ax1.set_xticklabels(models, rotation=45, ha='right')
ax1.set_ylabel('Fidelity Score', fontsize=12, fontweight='bold')
ax1.set_title('Patient 1 - All Models', fontsize=13, fontweight='bold')
ax1.set_ylim(0, 1.0)
ax1.axhline(y=0.77, color='gold', linestyle='--', linewidth=1.5, alpha=0.5)
ax1.grid(axis='y', alpha=0.3)
for bar, score in zip(bars, scores):
    ax1.text(bar.get_x() + bar.get_width()/2., score + 0.02,
            f'{score:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

ax2 = plt.subplot(1, 3, 2)
scores = list(patient2_judge1.values())
colors = ['gold' if s >= 0.77 else 'silver' if s >= 0.66 else 'lightcoral' for s in scores]
bars = ax2.bar(range(len(models)), scores, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax2.set_xticks(range(len(models)))
ax2.set_xticklabels(models, rotation=45, ha='right')
ax2.set_ylabel('Fidelity Score', fontsize=12, fontweight='bold')
ax2.set_title('Patient 2 - All Models', fontsize=13, fontweight='bold')
ax2.set_ylim(0, 1.0)
ax2.axhline(y=0.77, color='gold', linestyle='--', linewidth=1.5, alpha=0.5)
ax2.grid(axis='y', alpha=0.3)
for bar, score in zip(bars, scores):
    ax2.text(bar.get_x() + bar.get_width()/2., score + 0.02,
            f'{score:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

# Statistics
ax3 = plt.subplot(1, 3, 3)
ax3.axis('off')

all_scores = list(patient1_judge1.values()) + list(patient2_judge1.values())
stats_text = f"""
JUDGE 1 (FIDELITY) STATISTICS

Patient 1:
  Mean:      {np.mean(list(patient1_judge1.values())):.3f}
  Median:    {np.median(list(patient1_judge1.values())):.3f}
  Std Dev:   {np.std(list(patient1_judge1.values())):.3f}
  Range:     {min(patient1_judge1.values()):.3f} - {max(patient1_judge1.values()):.3f}

Patient 2:
  Mean:      {np.mean(list(patient2_judge1.values())):.3f}
  Median:    {np.median(list(patient2_judge1.values())):.3f}
  Std Dev:   {np.std(list(patient2_judge1.values())):.3f}
  Range:     {min(patient2_judge1.values()):.3f} - {max(patient2_judge1.values()):.3f}

Combined:
  Overall Mean: {np.mean(all_scores):.3f}
  Overall Std:  {np.std(all_scores):.3f}
  
Best Consistency:
  • GPT-5.2    (Δ={abs(patient1_judge1['gpt52']-patient2_judge1['gpt52']):.3f})
  • Llama 3.1  (Δ={abs(patient1_judge1['llama31']-patient2_judge1['llama31']):.3f})

Avg Top Performers:
  • GPT-5.2:    {(patient1_judge1['gpt52']+patient2_judge1['gpt52'])/2:.3f}
  • Llama 3.1:  {(patient1_judge1['llama31']+patient2_judge1['llama31'])/2:.3f}
  • Llama 3.3:  {(patient1_judge1['llama33']+patient2_judge1['llama33'])/2:.3f}
"""

ax3.text(0.05, 0.95, stats_text, fontsize=10, verticalalignment='top',
         family='monospace', bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

plt.savefig('../v2.5_results/judge1_fidelity_detailed_v2.5.png', dpi=150, bbox_inches='tight')
print("✓ Saved: judge1_fidelity_detailed_v2.5.png")
plt.close()

print("\n✅ Judge 1 (Fidelity) visualizations complete!")
print("   - judge1_fidelity_analysis_v2.5.png (6-panel comprehensive)")
print("   - judge1_fidelity_detailed_v2.5.png (detailed patient breakdown)")
