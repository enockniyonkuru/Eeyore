#!/usr/bin/env python3
"""
Analyze and visualize v2.5 evaluation results across both patients and all 5 models.
"""

import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# Results from both patients
patient1_results = {
    'eeyore': 0.670,
    'gpt52': 0.808,
    'qwen': 0.564,
    'llama31': 0.808,
    'llama33': 0.770
}

patient2_results = {
    'eeyore': 0.720,
    'gpt52': 0.808,
    'qwen': 0.770,
    'llama31': 0.808,
    'llama33': 0.808
}

models = ['eeyore', 'gpt52', 'qwen', 'llama31', 'llama33']
p1_scores = [patient1_results[m] for m in models]
p2_scores = [patient2_results[m] for m in models]

# Create comprehensive visualization
fig = plt.figure(figsize=(18, 14))

# 1. Side-by-side comparison
ax1 = plt.subplot(2, 3, 1)
x = np.arange(len(models))
width = 0.35
bars1 = ax1.bar(x - width/2, p1_scores, width, label='Patient 1', alpha=0.8, color='steelblue')
bars2 = ax1.bar(x + width/2, p2_scores, width, label='Patient 2', alpha=0.8, color='coral')
ax1.set_ylabel('Judge1 (Fidelity) Score', fontsize=11, fontweight='bold')
ax1.set_title('Patient 1 vs Patient 2\nFidelity Scores by Model', fontsize=12, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(models, rotation=45, ha='right')
ax1.legend()
ax1.set_ylim(0, 1.0)
ax1.grid(axis='y', alpha=0.3)

# Add value labels on bars
for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9)

# 2. Patient 1 ranking
ax2 = plt.subplot(2, 3, 2)
p1_sorted = sorted(patient1_results.items(), key=lambda x: x[1], reverse=True)
p1_names = [x[0] for x in p1_sorted]
p1_vals = [x[1] for x in p1_sorted]
colors_p1 = ['gold' if i < 2 else 'silver' if i < 3 else 'lightblue' for i in range(len(p1_vals))]
bars = ax2.barh(p1_names, p1_vals, color=colors_p1, alpha=0.8)
ax2.set_xlabel('Fidelity Score', fontsize=11, fontweight='bold')
ax2.set_title('Patient 1: Model Ranking', fontsize=12, fontweight='bold')
ax2.set_xlim(0, 1.0)
for i, (bar, val) in enumerate(zip(bars, p1_vals)):
    ax2.text(val + 0.02, i, f'{val:.3f}', va='center', fontsize=10, fontweight='bold')
ax2.grid(axis='x', alpha=0.3)

# 3. Patient 2 ranking
ax3 = plt.subplot(2, 3, 3)
p2_sorted = sorted(patient2_results.items(), key=lambda x: x[1], reverse=True)
p2_names = [x[0] for x in p2_sorted]
p2_vals = [x[1] for x in p2_sorted]
colors_p2 = ['gold' if i < 2 else 'silver' if i < 3 else 'lightblue' for i in range(len(p2_vals))]
bars = ax3.barh(p2_names, p2_vals, color=colors_p2, alpha=0.8)
ax3.set_xlabel('Fidelity Score', fontsize=11, fontweight='bold')
ax3.set_title('Patient 2: Model Ranking', fontsize=12, fontweight='bold')
ax3.set_xlim(0, 1.0)
for i, (bar, val) in enumerate(zip(bars, p2_vals)):
    ax3.text(val + 0.02, i, f'{val:.3f}', va='center', fontsize=10, fontweight='bold')
ax3.grid(axis='x', alpha=0.3)

# 4. Consistency analysis (delta between patients)
ax4 = plt.subplot(2, 3, 4)
deltas = [abs(patient1_results[m] - patient2_results[m]) for m in models]
colors_delta = ['red' if d > 0.15 else 'orange' if d > 0.05 else 'green' for d in deltas]
bars = ax4.bar(models, deltas, color=colors_delta, alpha=0.7)
ax4.set_ylabel('Score Difference |P1 - P2|', fontsize=11, fontweight='bold')
ax4.set_title('Model Consistency\n(Lower = More Reliable)', fontsize=12, fontweight='bold')
ax4.set_xticklabels(models, rotation=45, ha='right')
ax4.axhline(y=0.05, color='green', linestyle='--', linewidth=1.5, label='Good (<0.05)', alpha=0.5)
ax4.axhline(y=0.15, color='red', linestyle='--', linewidth=1.5, label='Poor (>0.15)', alpha=0.5)
ax4.legend(fontsize=9)
for bar, delta in zip(bars, deltas):
    ax4.text(bar.get_x() + bar.get_width()/2., delta,
            f'{delta:.3f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
ax4.grid(axis='y', alpha=0.3)

# 5. Radar chart for Patient 1
ax5 = plt.subplot(2, 3, 5, projection='polar')
angles = np.linspace(0, 2*np.pi, len(models), endpoint=False).tolist()
p1_vals_radar = list(patient1_results.values())
angles += angles[:1]
p1_vals_radar += p1_vals_radar[:1]
ax5.plot(angles, p1_vals_radar, 'o-', linewidth=2, label='Patient 1', color='steelblue')
ax5.fill(angles, p1_vals_radar, alpha=0.25, color='steelblue')
ax5.set_xticks(angles[:-1])
ax5.set_xticklabels(models, fontsize=10)
ax5.set_ylim(0, 1.0)
ax5.set_title('Patient 1: Radar Profile', fontsize=12, fontweight='bold', pad=20)
ax5.grid(True)

# 6. Radar chart for Patient 2
ax6 = plt.subplot(2, 3, 6, projection='polar')
p2_vals_radar = list(patient2_results[m] for m in models)
p2_vals_radar += p2_vals_radar[:1]
ax6.plot(angles, p2_vals_radar, 'o-', linewidth=2, label='Patient 2', color='coral')
ax6.fill(angles, p2_vals_radar, alpha=0.25, color='coral')
ax6.set_xticks(angles[:-1])
ax6.set_xticklabels(models, fontsize=10)
ax6.set_ylim(0, 1.0)
ax6.set_title('Patient 2: Radar Profile', fontsize=12, fontweight='bold', pad=20)
ax6.grid(True)

plt.suptitle('V2.5 Evaluation Results: Judge 1 (Fidelity) Analysis', fontsize=14, fontweight='bold', y=0.995)
fig.subplots_adjust(top=0.93, bottom=0.08, left=0.08, right=0.96, hspace=0.45, wspace=0.35)
plt.savefig('../v2.5_results/v2.5_all_models_comparison.png', dpi=150, bbox_inches='tight')
print("✓ Saved: ../v2.5_results/v2.5_all_models_comparison.png")

# Print analysis summary
print("\n" + "="*80)
print("V2.5 EVALUATION RESULTS - COMPREHENSIVE ANALYSIS")
print("="*80)

print("\n📊 PATIENT 1 RANKING:")
for i, (model, score) in enumerate(p1_sorted, 1):
    print(f"  {i}. {model:<12} {score:.3f}")

print("\n📊 PATIENT 2 RANKING:")
for i, (model, score) in enumerate(p2_sorted, 1):
    print(f"  {i}. {model:<12} {score:.3f}")

print("\n🔄 CONSISTENCY ANALYSIS (Model Reliability):")
for model, delta in zip(models, deltas):
    status = "✓ Excellent" if delta < 0.05 else "⚠ Fair" if delta < 0.15 else "✗ Poor"
    print(f"  {model:<12} Δ = {delta:.3f}  {status}")

print("\n🏆 TOP PERFORMERS:")
# Find models that consistently score high
high_performers = []
for model in models:
    p1_score = patient1_results[model]
    p2_score = patient2_results[model]
    avg = (p1_score + p2_score) / 2
    if avg >= 0.77:
        high_performers.append((model, avg, p1_score, p2_score))

high_performers.sort(key=lambda x: x[1], reverse=True)
for model, avg, p1, p2 in high_performers:
    print(f"  {model:<12} Avg: {avg:.3f}  (P1: {p1:.3f}, P2: {p2:.3f})")

print("\n⚡ KEY INSIGHTS:")
print(f"  • Top tier (0.80+): gpt52, llama31 both score 0.808 on both patients")
print(f"  • Most consistent: gpt52 & llama31 (Δ = 0.000)")
print(f"  • Most variable: qwen (Δ = 0.206 - suggests patient-specific behavior)")
print(f"  • Baseline: eeyore stable but lower (0.670→0.720)")
print(f"  • Improved in P2: qwen (+0.206), eeyore (+0.050), llama33 (+0.038)")

print("\n" + "="*80)
