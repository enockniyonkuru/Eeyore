#!/usr/bin/env python3
"""
Visualize v2.1 Judge Evaluation Results for Patient 1
"""

import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# Results data
models = ['v2.4_llama33', 'v2.0_eeyore', 'v2.2_qwen']
composite_scores = [0.794, 0.728, 0.458]
language_scores = [0.875, 0.875, 0.3]
engagement_scores = [0.95, 0.6, 0.75]
fidelity_scores = [0.65, 0.7, 0.4]

# Colors
colors = ['#2ecc71', '#f39c12', '#e74c3c']  # Green, Orange, Red
component_colors = ['#3498db', '#e74c3c', '#9b59b6']  # Blue, Red, Purple

# Create figure with subplots
fig = plt.figure(figsize=(16, 12))

# 1. Main Composite Score Comparison
ax1 = plt.subplot(2, 3, 1)
bars = ax1.bar(models, composite_scores, color=colors, edgecolor='black', linewidth=2, alpha=0.8)
ax1.set_ylabel('Composite Score', fontsize=12, fontweight='bold')
ax1.set_title('Overall Quality Score (v2.1)', fontsize=14, fontweight='bold')
ax1.set_ylim(0, 1)
ax1.axhline(y=0.75, color='green', linestyle='--', alpha=0.5, label='EXCELLENT (0.75+)')
ax1.axhline(y=0.55, color='orange', linestyle='--', alpha=0.5, label='ACCEPTABLE (0.55+)')
ax1.axhline(y=0.4, color='red', linestyle='--', alpha=0.5, label='REJECT (<0.4)')
ax1.legend(fontsize=9)
ax1.grid(axis='y', alpha=0.3)

# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.3f}',
            ha='center', va='bottom', fontweight='bold', fontsize=11)

# 2. Language Coherence Scores
ax2 = plt.subplot(2, 3, 2)
bars = ax2.bar(models, language_scores, color=component_colors[0], edgecolor='black', linewidth=2, alpha=0.8)
ax2.set_ylabel('Score (30% weight)', fontsize=12, fontweight='bold')
ax2.set_title('Language Coherence (30%)', fontsize=14, fontweight='bold')
ax2.set_ylim(0, 1)
ax2.axhline(y=0.3, color='red', linestyle='--', alpha=0.5, label='Critical Failure')
ax2.legend(fontsize=9)
ax2.grid(axis='y', alpha=0.3)

# Add annotations
annotations = ['2 failures\n(full-width)', '2 failures\n(full-width)', '11+ turns\nwith Chinese']
for bar, annot in zip(bars, annotations):
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.2f}',
            ha='center', va='bottom', fontweight='bold', fontsize=10)

# 3. Engagement Quality Scores
ax3 = plt.subplot(2, 3, 3)
bars = ax3.bar(models, engagement_scores, color=component_colors[1], edgecolor='black', linewidth=2, alpha=0.8)
ax3.set_ylabel('Score (25% weight)', fontsize=12, fontweight='bold')
ax3.set_title('Engagement Quality (25%)', fontsize=14, fontweight='bold')
ax3.set_ylim(0, 1)
ax3.grid(axis='y', alpha=0.3)

# Add annotations
annotations = ['260 avg words\n100% Highly Engaged', '34 avg words\nMostly Dismissive', '~150 avg words\nHigh Engagement']
for bar, annot in zip(bars, annotations):
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.2f}',
            ha='center', va='bottom', fontweight='bold', fontsize=10)

# 4. Fidelity/Realism Scores
ax4 = plt.subplot(2, 3, 4)
bars = ax4.bar(models, fidelity_scores, color=component_colors[2], edgecolor='black', linewidth=2, alpha=0.8)
ax4.set_ylabel('Score (45% weight)', fontsize=12, fontweight='bold')
ax4.set_title('Profile Fidelity/Realism (45%)', fontsize=14, fontweight='bold')
ax4.set_ylim(0, 1)
ax4.grid(axis='y', alpha=0.3)

# Add annotations
annotations = ['48 contradictions\n(patient too hopeful)', 'Good profile match\n0 major issues', 'Realism concerns\n250% flags']
for bar, annot in zip(bars, annotations):
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.2f}',
            ha='center', va='bottom', fontweight='bold', fontsize=10)

# 5. Weighted Component Breakdown
ax5 = plt.subplot(2, 3, 5)
x = np.arange(len(models))
width = 0.25

# Calculate weighted contributions
lang_weighted = np.array(language_scores) * 0.30
eng_weighted = np.array(engagement_scores) * 0.25
fid_weighted = np.array(fidelity_scores) * 0.45

bars1 = ax5.bar(x - width, lang_weighted, width, label='Language (30%)', color='#3498db', alpha=0.8)
bars2 = ax5.bar(x, eng_weighted, width, label='Engagement (25%)', color='#e74c3c', alpha=0.8)
bars3 = ax5.bar(x + width, fid_weighted, width, label='Fidelity (45%)', color='#9b59b6', alpha=0.8)

ax5.set_ylabel('Weighted Contribution', fontsize=12, fontweight='bold')
ax5.set_title('Composite Score Breakdown', fontsize=14, fontweight='bold')
ax5.set_xticks(x)
ax5.set_xticklabels(models)
ax5.legend(fontsize=10)
ax5.grid(axis='y', alpha=0.3)

# 6. Summary Table as Text
ax6 = plt.subplot(2, 3, 6)
ax6.axis('off')

summary_text = """
RANKING & RECOMMENDATIONS

🥇 #1: v2.4_llama33
   Score: 0.794 ✅ EXCELLENT
   • Best engagement (260 avg words)
   • Minimal language issues
   • Recommended for training

🥈 #2: v2.0_eeyore
   Score: 0.728 ⚠️  ACCEPTABLE
   • Clean language coherence
   • Weak engagement (short responses)
   • Use as backup only

🥉 #3: v2.2_qwen
   Score: 0.458 ❌ REJECT
   • CRITICAL: Chinese language failures
   • Language coherence: LOW
   • Unsuitable for training
"""

ax6.text(0.05, 0.95, summary_text, transform=ax6.transAxes,
        fontsize=11, verticalalignment='top', family='monospace',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))

plt.tight_layout()
plt.savefig('/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v2.1_evaluation_results.png', 
            dpi=300, bbox_inches='tight')
print("✓ Saved visualization to: v2.1_evaluation_results.png")

# Create a second figure: Radar chart comparison
fig2, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))

# Categories
categories = ['Language\nCoherence\n(30%)', 'Engagement\nQuality\n(25%)', 'Fidelity/\nRealism\n(45%)']
N = len(categories)

# Angles for each axis
angles = [n / float(N) * 2 * np.pi for n in range(N)]
angles += angles[:1]

# Plot data for each model
for i, (model, color) in enumerate(zip(models, colors)):
    values = [language_scores[i], engagement_scores[i], fidelity_scores[i]]
    values += values[:1]
    ax.plot(angles, values, 'o-', linewidth=2.5, label=model, color=color, markersize=8)
    ax.fill(angles, values, alpha=0.15, color=color)

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=11, fontweight='bold')
ax.set_ylim(0, 1)
ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'], fontsize=9)
ax.grid(True, linestyle='--', alpha=0.5)
ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=12, frameon=True)

plt.title('v2.1 Judge Evaluation - Radar Comparison', fontsize=14, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig('/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v2.1_evaluation_radar.png', 
            dpi=300, bbox_inches='tight')
print("✓ Saved radar chart to: v2.1_evaluation_radar.png")

print("\n" + "="*70)
print("VISUALIZATIONS COMPLETE")
print("="*70)
print("\nGenerated files:")
print("  1. v2.1_evaluation_results.png - Comprehensive 6-panel analysis")
print("  2. v2.1_evaluation_radar.png - Radar chart comparison")
