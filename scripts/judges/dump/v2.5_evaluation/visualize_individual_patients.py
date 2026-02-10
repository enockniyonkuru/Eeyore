#!/usr/bin/env python3
"""
Create individual patient visualizations for v2.5 results.
"""

import matplotlib.pyplot as plt
import numpy as np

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

# ==================== PATIENT 1 ====================
fig1 = plt.figure(figsize=(18, 11))
fig1.suptitle('Patient 1: Fidelity Evaluation by Model', fontsize=16, fontweight='bold', y=0.995)
fig1.subplots_adjust(top=0.93, bottom=0.08, left=0.08, right=0.96, hspace=0.45, wspace=0.35)

# 1. Bar chart
ax1 = plt.subplot(2, 3, 1)
models = list(patient1_results.keys())
scores = list(patient1_results.values())
colors = ['gold' if s >= 0.77 else 'silver' if s >= 0.66 else 'coral' for s in scores]
bars = ax1.bar(models, scores, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax1.set_ylabel('Fidelity Score', fontsize=12, fontweight='bold')
ax1.set_title('Model Rankings', fontsize=13, fontweight='bold')
ax1.set_ylim(0, 1.0)
ax1.axhline(y=0.77, color='gold', linestyle='--', linewidth=1, alpha=0.5, label='Top tier (0.77+)')
ax1.set_xticklabels(models, rotation=45, ha='right')
ax1.grid(axis='y', alpha=0.3)
ax1.legend(fontsize=9)
for bar, score in zip(bars, scores):
    ax1.text(bar.get_x() + bar.get_width()/2., score + 0.02,
            f'{score:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

# 2. Horizontal ranking
ax2 = plt.subplot(2, 3, 2)
p1_sorted = sorted(patient1_results.items(), key=lambda x: x[1], reverse=True)
p1_names = [x[0] for x in p1_sorted]
p1_vals = [x[1] for x in p1_sorted]
colors_h = ['gold', 'gold', 'silver', 'lightblue', 'coral']
bars = ax2.barh(p1_names, p1_vals, color=colors_h, alpha=0.8, edgecolor='black', linewidth=1.5)
ax2.set_xlabel('Fidelity Score', fontsize=12, fontweight='bold')
ax2.set_title('Ranking (Best → Worst)', fontsize=13, fontweight='bold')
ax2.set_xlim(0, 1.0)
for i, (bar, val) in enumerate(zip(bars, p1_vals)):
    medal = '🥇' if i == 0 else '🥈' if i == 1 else '🥉' if i == 2 else '  '
    ax2.text(val + 0.02, i, f'{val:.3f}', va='center', fontsize=11, fontweight='bold')
    ax2.text(-0.08, i, medal, va='center', fontsize=14)
ax2.grid(axis='x', alpha=0.3)

# 3. Score distribution
ax3 = plt.subplot(2, 3, 3)
ax3.hist(scores, bins=5, color='steelblue', alpha=0.7, edgecolor='black', linewidth=1.5)
ax3.axvline(np.mean(scores), color='red', linestyle='--', linewidth=2, label=f'Mean: {np.mean(scores):.3f}')
ax3.axvline(np.median(scores), color='green', linestyle='--', linewidth=2, label=f'Median: {np.median(scores):.3f}')
ax3.set_xlabel('Fidelity Score', fontsize=12, fontweight='bold')
ax3.set_ylabel('Frequency', fontsize=12, fontweight='bold')
ax3.set_title('Score Distribution', fontsize=13, fontweight='bold')
ax3.legend(fontsize=10)
ax3.grid(axis='y', alpha=0.3)

# 4. Score comparison with threshold
ax4 = plt.subplot(2, 3, 4)
meets_threshold = [1 if s >= 0.77 else 0 for s in scores]
fails_threshold = [1 if s < 0.77 else 0 for s in scores]
x = np.arange(len(models))
width = 0.6
ax4.bar(x, meets_threshold, width, label='≥0.77 (Top Tier)', color='gold', alpha=0.8, edgecolor='black')
ax4.bar(x, fails_threshold, width, bottom=meets_threshold, label='<0.77', color='lightcoral', alpha=0.8, edgecolor='black')
ax4.set_ylabel('Count', fontsize=12, fontweight='bold')
ax4.set_title('Threshold Analysis (0.77)', fontsize=13, fontweight='bold')
ax4.set_xticks(x)
ax4.set_xticklabels(models, rotation=45, ha='right')
ax4.legend(fontsize=10)
ax4.set_ylim(0, 1.2)
ax4.grid(axis='y', alpha=0.3)

# 5. Radar chart
ax5 = plt.subplot(2, 3, 5, projection='polar')
angles = np.linspace(0, 2*np.pi, len(models), endpoint=False).tolist()
p1_vals_radar = list(patient1_results.values())
angles += angles[:1]
p1_vals_radar += p1_vals_radar[:1]
ax5.plot(angles, p1_vals_radar, 'o-', linewidth=3, label='Patient 1', color='steelblue', markersize=8)
ax5.fill(angles, p1_vals_radar, alpha=0.25, color='steelblue')
ax5.set_xticks(angles[:-1])
ax5.set_xticklabels(models, fontsize=11, fontweight='bold')
ax5.set_ylim(0, 1.0)
ax5.set_title('Radar Profile', fontsize=13, fontweight='bold', pad=20)
ax5.grid(True, linewidth=0.8)

# 6. Statistics summary
ax6 = plt.subplot(2, 3, 6)
ax6.axis('off')
stats_text = f"""
PATIENT 1 - STATISTICS

Mean Score:        {np.mean(scores):.3f}
Median Score:      {np.median(scores):.3f}
Std Deviation:     {np.std(scores):.3f}
Min Score:         {min(scores):.3f}
Max Score:         {max(scores):.3f}
Score Range:       {max(scores) - min(scores):.3f}

TOP 2 MODELS:
  • {p1_sorted[0][0]}: {p1_sorted[0][1]:.3f}
  • {p1_sorted[1][0]}: {p1_sorted[1][1]:.3f}

BOTTOM MODEL:
  • {p1_sorted[-1][0]}: {p1_sorted[-1][1]:.3f}
"""
ax6.text(0.1, 0.5, stats_text, fontsize=11, verticalalignment='center',
         family='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

plt.savefig('../v2.5_results/patient1_individual_analysis.png', dpi=150, bbox_inches='tight')
print("✓ Saved: patient1_individual_analysis.png")
plt.close()

# ==================== PATIENT 2 ====================
fig2 = plt.figure(figsize=(18, 11))
fig2.suptitle('Patient 2: Fidelity Evaluation by Model', fontsize=16, fontweight='bold', y=0.995)
fig2.subplots_adjust(top=0.93, bottom=0.08, left=0.08, right=0.96, hspace=0.45, wspace=0.35)

# 1. Bar chart
ax1 = plt.subplot(2, 3, 1)
models = list(patient2_results.keys())
scores = list(patient2_results.values())
colors = ['gold' if s >= 0.77 else 'silver' if s >= 0.66 else 'coral' for s in scores]
bars = ax1.bar(models, scores, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
ax1.set_ylabel('Fidelity Score', fontsize=12, fontweight='bold')
ax1.set_title('Model Rankings', fontsize=13, fontweight='bold')
ax1.set_ylim(0, 1.0)
ax1.axhline(y=0.77, color='gold', linestyle='--', linewidth=1, alpha=0.5, label='Top tier (0.77+)')
ax1.set_xticklabels(models, rotation=45, ha='right')
ax1.grid(axis='y', alpha=0.3)
ax1.legend(fontsize=9)
for bar, score in zip(bars, scores):
    ax1.text(bar.get_x() + bar.get_width()/2., score + 0.02,
            f'{score:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

# 2. Horizontal ranking
ax2 = plt.subplot(2, 3, 2)
p2_sorted = sorted(patient2_results.items(), key=lambda x: x[1], reverse=True)
p2_names = [x[0] for x in p2_sorted]
p2_vals = [x[1] for x in p2_sorted]
colors_h = ['gold', 'gold', 'gold', 'silver', 'lightblue']
bars = ax2.barh(p2_names, p2_vals, color=colors_h, alpha=0.8, edgecolor='black', linewidth=1.5)
ax2.set_xlabel('Fidelity Score', fontsize=12, fontweight='bold')
ax2.set_title('Ranking (Best → Worst)', fontsize=13, fontweight='bold')
ax2.set_xlim(0, 1.0)
for i, (bar, val) in enumerate(zip(bars, p2_vals)):
    medal = '🥇' if i == 0 else '🥈' if i == 1 else '🥉' if i == 2 else '  '
    ax2.text(val + 0.02, i, f'{val:.3f}', va='center', fontsize=11, fontweight='bold')
    ax2.text(-0.08, i, medal, va='center', fontsize=14)
ax2.grid(axis='x', alpha=0.3)

# 3. Score distribution
ax3 = plt.subplot(2, 3, 3)
ax3.hist(scores, bins=5, color='coral', alpha=0.7, edgecolor='black', linewidth=1.5)
ax3.axvline(np.mean(scores), color='red', linestyle='--', linewidth=2, label=f'Mean: {np.mean(scores):.3f}')
ax3.axvline(np.median(scores), color='green', linestyle='--', linewidth=2, label=f'Median: {np.median(scores):.3f}')
ax3.set_xlabel('Fidelity Score', fontsize=12, fontweight='bold')
ax3.set_ylabel('Frequency', fontsize=12, fontweight='bold')
ax3.set_title('Score Distribution', fontsize=13, fontweight='bold')
ax3.legend(fontsize=10)
ax3.grid(axis='y', alpha=0.3)

# 4. Score comparison with threshold
ax4 = plt.subplot(2, 3, 4)
meets_threshold = [1 if s >= 0.77 else 0 for s in scores]
fails_threshold = [1 if s < 0.77 else 0 for s in scores]
x = np.arange(len(models))
width = 0.6
ax4.bar(x, meets_threshold, width, label='≥0.77 (Top Tier)', color='gold', alpha=0.8, edgecolor='black')
ax4.bar(x, fails_threshold, width, bottom=meets_threshold, label='<0.77', color='lightcoral', alpha=0.8, edgecolor='black')
ax4.set_ylabel('Count', fontsize=12, fontweight='bold')
ax4.set_title('Threshold Analysis (0.77)', fontsize=13, fontweight='bold')
ax4.set_xticks(x)
ax4.set_xticklabels(models, rotation=45, ha='right')
ax4.legend(fontsize=10)
ax4.set_ylim(0, 1.2)
ax4.grid(axis='y', alpha=0.3)

# 5. Radar chart
ax5 = plt.subplot(2, 3, 5, projection='polar')
angles = np.linspace(0, 2*np.pi, len(models), endpoint=False).tolist()
p2_vals_radar = list(patient2_results.values())
angles += angles[:1]
p2_vals_radar += p2_vals_radar[:1]
ax5.plot(angles, p2_vals_radar, 'o-', linewidth=3, label='Patient 2', color='coral', markersize=8)
ax5.fill(angles, p2_vals_radar, alpha=0.25, color='coral')
ax5.set_xticks(angles[:-1])
ax5.set_xticklabels(models, fontsize=11, fontweight='bold')
ax5.set_ylim(0, 1.0)
ax5.set_title('Radar Profile', fontsize=13, fontweight='bold', pad=20)
ax5.grid(True, linewidth=0.8)

# 6. Statistics summary
ax6 = plt.subplot(2, 3, 6)
ax6.axis('off')
stats_text = f"""
PATIENT 2 - STATISTICS

Mean Score:        {np.mean(scores):.3f}
Median Score:      {np.median(scores):.3f}
Std Deviation:     {np.std(scores):.3f}
Min Score:         {min(scores):.3f}
Max Score:         {max(scores):.3f}
Score Range:       {max(scores) - min(scores):.3f}

TOP 3 MODELS:
  • {p2_sorted[0][0]}: {p2_sorted[0][1]:.3f}
  • {p2_sorted[1][0]}: {p2_sorted[1][1]:.3f}
  • {p2_sorted[2][0]}: {p2_sorted[2][1]:.3f}

BOTTOM MODEL:
  • {p2_sorted[-1][0]}: {p2_sorted[-1][1]:.3f}
"""
ax6.text(0.1, 0.5, stats_text, fontsize=11, verticalalignment='center',
         family='monospace', bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))

plt.savefig('../v2.5_results/patient2_individual_analysis.png', dpi=150, bbox_inches='tight')
print("✓ Saved: patient2_individual_analysis.png")
plt.close()

print("\n✅ Individual patient visualizations complete!")
print("   - patient1_individual_analysis.png")
print("   - patient2_individual_analysis.png")
