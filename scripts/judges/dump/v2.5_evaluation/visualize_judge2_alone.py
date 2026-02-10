#!/usr/bin/env python3
"""
Visualize Judge 2 (Realism) scores alone for v2.5 results.
"""

import matplotlib.pyplot as plt
import numpy as np

# Judge 2 (Realism) scores extracted from v2.5 results
patient1_judge2 = {
    'eeyore': 0.68,
    'gpt52': 0.78,
    'qwen': 0.555,
    'llama31': 0.78,
    'llama33': 0.675
}

patient2_judge2 = {
    'eeyore': 0.68,
    'gpt52': 0.68,
    'qwen': 0.675,
    'llama31': 0.78,
    'llama33': 0.78
}

models = ['eeyore', 'gpt52', 'qwen', 'llama31', 'llama33']

# ==================== COMPREHENSIVE 6-PANEL ANALYSIS ====================
fig = plt.figure(figsize=(18, 14))
fig.suptitle('Judge 2 (Realism) Scores: All 5 Models × 2 Patients', fontsize=16, fontweight='bold', y=0.995)
fig.subplots_adjust(top=0.93, bottom=0.08, left=0.08, right=0.96, hspace=0.45, wspace=0.35)

# 1. Side-by-side comparison
ax1 = plt.subplot(2, 3, 1)
x = np.arange(len(models))
width = 0.35
p1_vals = [patient1_judge2[m] for m in models]
p2_vals = [patient2_judge2[m] for m in models]
bars1 = ax1.bar(x - width/2, p1_vals, width, label='Patient 1', alpha=0.8, color='steelblue', edgecolor='black', linewidth=1)
bars2 = ax1.bar(x + width/2, p2_vals, width, label='Patient 2', alpha=0.8, color='coral', edgecolor='black', linewidth=1)
ax1.set_ylabel('Realism Score', fontsize=12, fontweight='bold')
ax1.set_title('Patient 1 vs Patient 2\nRealism Scores by Model', fontsize=13, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(models, rotation=45, ha='right')
ax1.legend(fontsize=10)
ax1.set_ylim(0, 1.0)
ax1.axhline(y=0.75, color='orange', linestyle='--', linewidth=1.5, alpha=0.5, label='Optimal (0.75+)')
ax1.grid(axis='y', alpha=0.3)
for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9, fontweight='bold')

# 2. Patient 1 ranking
ax2 = plt.subplot(2, 3, 2)
p1_sorted = sorted(patient1_judge2.items(), key=lambda x: x[1], reverse=True)
p1_names = [x[0] for x in p1_sorted]
p1_vals_ranked = [x[1] for x in p1_sorted]
colors_p1 = ['gold' if i < 2 else 'silver' if i < 3 else 'lightblue' for i in range(len(p1_vals_ranked))]
bars = ax2.barh(p1_names, p1_vals_ranked, color=colors_p1, alpha=0.8, edgecolor='black', linewidth=1)
ax2.set_xlabel('Realism Score', fontsize=12, fontweight='bold')
ax2.set_title('Patient 1: Model Ranking', fontsize=13, fontweight='bold')
ax2.set_xlim(0, 1.0)
for i, (bar, val) in enumerate(zip(bars, p1_vals_ranked)):
    medal = '🥇' if i == 0 else '🥈' if i == 1 else '🥉' if i == 2 else '  '
    ax2.text(val + 0.02, i, f'{val:.3f}', va='center', fontsize=10, fontweight='bold')
    ax2.text(-0.08, i, medal, va='center', fontsize=13)
ax2.grid(axis='x', alpha=0.3)

# 3. Patient 2 ranking
ax3 = plt.subplot(2, 3, 3)
p2_sorted = sorted(patient2_judge2.items(), key=lambda x: x[1], reverse=True)
p2_names = [x[0] for x in p2_sorted]
p2_vals_ranked = [x[1] for x in p2_sorted]
colors_p2 = ['gold' if i < 2 else 'silver' if i < 3 else 'lightblue' for i in range(len(p2_vals_ranked))]
bars = ax3.barh(p2_names, p2_vals_ranked, color=colors_p2, alpha=0.8, edgecolor='black', linewidth=1)
ax3.set_xlabel('Realism Score', fontsize=12, fontweight='bold')
ax3.set_title('Patient 2: Model Ranking', fontsize=13, fontweight='bold')
ax3.set_xlim(0, 1.0)
for i, (bar, val) in enumerate(zip(bars, p2_vals_ranked)):
    medal = '🥇' if i == 0 else '🥈' if i == 1 else '🥉' if i == 2 else '  '
    ax3.text(val + 0.02, i, f'{val:.3f}', va='center', fontsize=10, fontweight='bold')
    ax3.text(-0.08, i, medal, va='center', fontsize=13)
ax3.grid(axis='x', alpha=0.3)

# 4. Consistency analysis (delta between patients)
ax4 = plt.subplot(2, 3, 4)
deltas = [abs(patient1_judge2[m] - patient2_judge2[m]) for m in models]
colors_delta = ['red' if d > 0.15 else 'orange' if d > 0.05 else 'green' for d in deltas]
bars = ax4.bar(models, deltas, color=colors_delta, alpha=0.7, edgecolor='black', linewidth=1)
ax4.set_ylabel('Score Difference |P1 - P2|', fontsize=12, fontweight='bold')
ax4.set_title('Model Consistency\n(Lower = More Reliable)', fontsize=13, fontweight='bold')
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
p1_vals_radar = [patient1_judge2[m] for m in models]
angles += angles[:1]
p1_vals_radar += p1_vals_radar[:1]
ax5.plot(angles, p1_vals_radar, 'o-', linewidth=3, label='Patient 1', color='steelblue', markersize=8)
ax5.fill(angles, p1_vals_radar, alpha=0.25, color='steelblue')
ax5.set_xticks(angles[:-1])
ax5.set_xticklabels(models, fontsize=11, fontweight='bold')
ax5.set_ylim(0, 1.0)
ax5.set_title('Patient 1: Realism Profile', fontsize=13, fontweight='bold', pad=20)
ax5.grid(True)

# 6. Radar chart for Patient 2
ax6 = plt.subplot(2, 3, 6, projection='polar')
p2_vals_radar = [patient2_judge2[m] for m in models]
p2_vals_radar += p2_vals_radar[:1]
ax6.plot(angles, p2_vals_radar, 'o-', linewidth=3, label='Patient 2', color='coral', markersize=8)
ax6.fill(angles, p2_vals_radar, alpha=0.25, color='coral')
ax6.set_xticks(angles[:-1])
ax6.set_xticklabels(models, fontsize=11, fontweight='bold')
ax6.set_ylim(0, 1.0)
ax6.set_title('Patient 2: Realism Profile', fontsize=13, fontweight='bold', pad=20)
ax6.grid(True)

plt.savefig('../v2.5_results/judge2_realism_analysis_v2.5.png', dpi=150, bbox_inches='tight')
print("✓ Saved: judge2_realism_analysis_v2.5.png")

# ==================== DETAILED ANALYSIS TABLE ====================
print("\n" + "="*80)
print("JUDGE 2 (REALISM) - DETAILED ANALYSIS")
print("="*80)

# Create detailed comparison table
print(f"\n{'Model':<15} {'Patient 1':<12} {'Patient 2':<12} {'Δ (Delta)':<12} {'Consistency':<20}")
print("-" * 80)

for model in sorted(models, key=lambda m: (patient1_judge2[m] + patient2_judge2[m])/2, reverse=True):
    p1 = patient1_judge2[model]
    p2 = patient2_judge2[model]
    delta = abs(p1 - p2)
    
    if delta < 0.05:
        consistency = "PERFECT ✓✓"
    elif delta < 0.15:
        consistency = "EXCELLENT ✓"
    else:
        consistency = "UNRELIABLE ✗"
    
    print(f"{model:<15} {p1:<12.3f} {p2:<12.3f} {delta:<12.3f} {consistency:<20}")

# Score ranges
print(f"\nKEY FINDINGS:")
all_scores = list(patient1_judge2.values()) + list(patient2_judge2.values())
print(f"  Patient 1:")
print(f"    Range:     {min(patient1_judge2.values()):.3f} - {max(patient1_judge2.values()):.3f}")
print(f"    Mean:      {np.mean(list(patient1_judge2.values())):.3f}")
print(f"    Median:    {np.median(list(patient1_judge2.values())):.3f}")

print(f"  Patient 2:")
print(f"    Range:     {min(patient2_judge2.values()):.3f} - {max(patient2_judge2.values()):.3f}")
print(f"    Mean:      {np.mean(list(patient2_judge2.values())):.3f}")
print(f"    Median:    {np.median(list(patient2_judge2.values())):.3f}")

print(f"\n  Top performers:")
print(f"  • GPT-5.2    (Δ={abs(patient1_judge2['gpt52']-patient2_judge2['gpt52']):.3f})")
print(f"  • Llama 3.1  (Δ={abs(patient1_judge2['llama31']-patient2_judge2['llama31']):.3f})")
print(f"  • Llama 3.3  (Δ={abs(patient1_judge2['llama33']-patient2_judge2['llama33']):.3f})")

print(f"\n  Average scores (across both patients):")
print(f"  • GPT-5.2:    {(patient1_judge2['gpt52']+patient2_judge2['gpt52'])/2:.3f}")
print(f"  • Llama 3.1:  {(patient1_judge2['llama31']+patient2_judge2['llama31'])/2:.3f}")
print(f"  • Llama 3.3:  {(patient1_judge2['llama33']+patient2_judge2['llama33'])/2:.3f}")
print(f"  • Eeyore:     {(patient1_judge2['eeyore']+patient2_judge2['eeyore'])/2:.3f}")
print(f"  • Qwen:       {(patient1_judge2['qwen']+patient2_judge2['qwen'])/2:.3f}")

# ==================== DETAILED PATIENT BREAKDOWN ====================
fig2 = plt.figure(figsize=(18, 10))
fig2.suptitle('Judge 2 (Realism): Detailed Model Comparison', fontsize=16, fontweight='bold', y=0.995)
fig2.subplots_adjust(top=0.93, bottom=0.08, left=0.08, right=0.96, hspace=0.45, wspace=0.35)

# 1. Distribution comparison
ax1 = plt.subplot(2, 3, 1)
ax1.hist(p1_vals, bins=5, alpha=0.6, label='Patient 1', color='steelblue', edgecolor='black')
ax1.hist(p2_vals, bins=5, alpha=0.6, label='Patient 2', color='coral', edgecolor='black')
ax1.axvline(np.mean(p1_vals), color='steelblue', linestyle='--', linewidth=2, alpha=0.7)
ax1.axvline(np.mean(p2_vals), color='coral', linestyle='--', linewidth=2, alpha=0.7)
ax1.set_xlabel('Realism Score', fontsize=12, fontweight='bold')
ax1.set_ylabel('Frequency', fontsize=12, fontweight='bold')
ax1.set_title('Score Distribution\nBoth Patients', fontsize=13, fontweight='bold')
ax1.legend(fontsize=10)
ax1.grid(axis='y', alpha=0.3)

# 2. Top performers highlight
ax2 = plt.subplot(2, 3, 2)
top_performers = ['gpt52', 'llama31', 'llama33']
top_p1 = [patient1_judge2[m] for m in top_performers]
top_p2 = [patient2_judge2[m] for m in top_performers]
x_pos = np.arange(len(top_performers))
width = 0.35
ax2.bar(x_pos - width/2, top_p1, width, label='Patient 1', alpha=0.8, color='steelblue', edgecolor='black')
ax2.bar(x_pos + width/2, top_p2, width, label='Patient 2', alpha=0.8, color='coral', edgecolor='black')
ax2.set_ylabel('Realism Score', fontsize=12, fontweight='bold')
ax2.set_title('Top 3 Performers\nRealism Comparison', fontsize=13, fontweight='bold')
ax2.set_xticks(x_pos)
ax2.set_xticklabels(top_performers)
ax2.set_ylim(0, 1.0)
ax2.legend(fontsize=10)
ax2.grid(axis='y', alpha=0.3)

# 3. Model consistency
ax3 = plt.subplot(2, 3, 3)
consistency_data = [(m, abs(patient1_judge2[m] - patient2_judge2[m])) for m in models]
consistency_data.sort(key=lambda x: x[1])
models_sorted = [x[0] for x in consistency_data]
deltas_sorted = [x[1] for x in consistency_data]
colors_consistency = ['green' if d < 0.05 else 'orange' if d < 0.15 else 'red' for d in deltas_sorted]
bars = ax3.barh(models_sorted, deltas_sorted, color=colors_consistency, alpha=0.7, edgecolor='black')
ax3.set_xlabel('Consistency Delta (|P1 - P2|)', fontsize=12, fontweight='bold')
ax3.set_title('Model Reliability\n(Lower = Better)', fontsize=13, fontweight='bold')
ax3.grid(axis='x', alpha=0.3)
for bar, delta in zip(bars, deltas_sorted):
    ax3.text(delta + 0.01, bar.get_y() + bar.get_height()/2., f'{delta:.3f}',
            va='center', fontsize=10, fontweight='bold')

# 4. Average score comparison
ax4 = plt.subplot(2, 3, 4)
avg_scores = [(m, (patient1_judge2[m] + patient2_judge2[m])/2) for m in models]
avg_scores.sort(key=lambda x: x[1], reverse=True)
models_by_avg = [x[0] for x in avg_scores]
avg_vals = [x[1] for x in avg_scores]
colors_avg = ['gold' if s >= 0.75 else 'silver' if s >= 0.67 else 'coral' for s in avg_vals]
bars = ax4.bar(range(len(models_by_avg)), avg_vals, color=colors_avg, alpha=0.8, edgecolor='black')
ax4.set_xticks(range(len(models_by_avg)))
ax4.set_xticklabels(models_by_avg, rotation=45, ha='right')
ax4.set_ylabel('Average Realism Score', fontsize=12, fontweight='bold')
ax4.set_title('Average Performance\nAcross Both Patients', fontsize=13, fontweight='bold')
ax4.set_ylim(0, 1.0)
ax4.axhline(y=0.75, color='gold', linestyle='--', linewidth=1.5, alpha=0.5, label='Optimal')
ax4.axhline(y=0.67, color='silver', linestyle='--', linewidth=1.5, alpha=0.5, label='Acceptable')
ax4.legend(fontsize=9)
ax4.grid(axis='y', alpha=0.3)
for bar, val in zip(bars, avg_vals):
    ax4.text(bar.get_x() + bar.get_width()/2., val + 0.02, f'{val:.3f}',
            ha='center', va='bottom', fontsize=10, fontweight='bold')

# 5. Patient 1 individual scores
ax5 = plt.subplot(2, 3, 5)
p1_sorted_for_panel = sorted(patient1_judge2.items(), key=lambda x: x[1], reverse=True)
p1_names_panel = [x[0] for x in p1_sorted_for_panel]
p1_vals_panel = [x[1] for x in p1_sorted_for_panel]
colors_p1_panel = ['gold', 'silver', 'lightcoral', 'lightblue', 'lightgray']
bars = ax5.barh(p1_names_panel, p1_vals_panel, color=colors_p1_panel, alpha=0.8, edgecolor='black')
ax5.set_xlabel('Realism Score', fontsize=12, fontweight='bold')
ax5.set_title('Patient 1 Ranking', fontsize=13, fontweight='bold')
ax5.set_xlim(0, 1.0)
ax5.grid(axis='x', alpha=0.3)
for bar, val in zip(bars, p1_vals_panel):
    ax5.text(val + 0.02, bar.get_y() + bar.get_height()/2., f'{val:.3f}',
            va='center', fontsize=10, fontweight='bold')

# 6. Patient 2 individual scores
ax6 = plt.subplot(2, 3, 6)
p2_sorted_for_panel = sorted(patient2_judge2.items(), key=lambda x: x[1], reverse=True)
p2_names_panel = [x[0] for x in p2_sorted_for_panel]
p2_vals_panel = [x[1] for x in p2_sorted_for_panel]
colors_p2_panel = ['gold', 'silver', 'lightcoral', 'lightblue', 'lightgray']
bars = ax6.barh(p2_names_panel, p2_vals_panel, color=colors_p2_panel, alpha=0.8, edgecolor='black')
ax6.set_xlabel('Realism Score', fontsize=12, fontweight='bold')
ax6.set_title('Patient 2 Ranking', fontsize=13, fontweight='bold')
ax6.set_xlim(0, 1.0)
ax6.grid(axis='x', alpha=0.3)
for bar, val in zip(bars, p2_vals_panel):
    ax6.text(val + 0.02, bar.get_y() + bar.get_height()/2., f'{val:.3f}',
            va='center', fontsize=10, fontweight='bold')

plt.savefig('../v2.5_results/judge2_realism_detailed_v2.5.png', dpi=150, bbox_inches='tight')
print("✓ Saved: judge2_realism_detailed_v2.5.png")

print("\n✅ Judge 2 (Realism) visualizations complete!")
print("   - judge2_realism_analysis_v2.5.png (6-panel comprehensive)")
print("   - judge2_realism_detailed_v2.5.png (detailed patient breakdown)")
