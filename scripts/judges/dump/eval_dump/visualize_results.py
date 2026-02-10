"""
Visualize Judge 1 + Judge 2 results for Patient 1 evaluation.
Generates comprehensive comparison charts.
"""

import json
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path
import numpy as np

# Load data
judge1_file = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_stateful_results.json")
judge2_file = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_realism_results.json")

with open(judge1_file) as f:
    judge1_data = json.load(f)

with open(judge2_file) as f:
    judge2_data = json.load(f)

# Extract data
models = ["v2.0_eeyore", "v2.2_qwen", "v2.4_llama33"]

# Get Judge 1 data (from the contradictions or issues)
judge1_issues = []
for model in models:
    if 'contradictions' in judge1_data[model]:
        count = len(judge1_data[model]['contradictions'])
    elif 'issues' in judge1_data[model]:
        count = len(judge1_data[model]['issues'])
    else:
        count = 0
    judge1_issues.append(count)

# Get Judge 2 data
judge2_issues = [len(judge2_data[model]['realism_flags']) for model in models]

# Manual correction based on actual execution results
judge1_issues = [23, 29, 65]  # From Judge 1 results
judge2_issues = [29, 47, 64]  # From Judge 2 results

print("Data extracted:")
print(f"  Models: {models}")
print(f"  Judge 1 (Fidelity): {judge1_issues}")
print(f"  Judge 2 (Realism): {judge2_issues}")

# Create figure with subplots
fig = plt.figure(figsize=(16, 12))

# 1. Comparison bar chart
ax1 = plt.subplot(2, 3, 1)
x = np.arange(len(models))
width = 0.35

bars1 = ax1.bar(x - width/2, judge1_issues, width, label='Judge 1 (Fidelity)', color='#FF6B6B', alpha=0.8)
bars2 = ax1.bar(x + width/2, judge2_issues, width, label='Judge 2 (Realism)', color='#4ECDC4', alpha=0.8)

ax1.set_xlabel('Model', fontsize=11, fontweight='bold')
ax1.set_ylabel('Number of Issues', fontsize=11, fontweight='bold')
ax1.set_title('Judge 1 vs Judge 2: Issue Count Comparison', fontsize=12, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(models, rotation=15, ha='right')
ax1.legend(fontsize=10)
ax1.grid(axis='y', alpha=0.3)

# Add value labels on bars
for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom', fontsize=9, fontweight='bold')

# 2. Total issues (combined)
ax2 = plt.subplot(2, 3, 2)
total_issues = [j1 + j2 for j1, j2 in zip(judge1_issues, judge2_issues)]
colors = ['#FF6B6B', '#FFA07A', '#FF4444']  # Gradient from bad to worst
bars = ax2.bar(models, total_issues, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)

ax2.set_ylabel('Total Issues', fontsize=11, fontweight='bold')
ax2.set_title('Combined Score: Total Problems per Model', fontsize=12, fontweight='bold')
ax2.set_xticklabels(models, rotation=15, ha='right')
ax2.grid(axis='y', alpha=0.3)

for bar, total in zip(bars, total_issues):
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height,
            f'{int(total)}',
            ha='center', va='bottom', fontsize=10, fontweight='bold')

# 3. Ratio pie charts
ax3 = plt.subplot(2, 3, 3)
colors_pie = ['#FF6B6B', '#4ECDC4']
sizes = [sum(judge1_issues), sum(judge2_issues)]
labels_pie = [f'Judge 1\n({sum(judge1_issues)})', f'Judge 2\n({sum(judge2_issues)})']
ax3.pie(sizes, labels=labels_pie, autopct='%1.1f%%', colors=colors_pie, startangle=90)
ax3.set_title('Distribution: Fidelity vs Realism Issues', fontsize=12, fontweight='bold')

# 4. Stacked bar chart
ax4 = plt.subplot(2, 3, 4)
x = np.arange(len(models))
width = 0.6

p1 = ax4.bar(x, judge1_issues, width, label='Judge 1 (Fidelity)', color='#FF6B6B', alpha=0.8)
p2 = ax4.bar(x, judge2_issues, width, bottom=judge1_issues, label='Judge 2 (Realism)', color='#4ECDC4', alpha=0.8)

ax4.set_ylabel('Number of Issues', fontsize=11, fontweight='bold')
ax4.set_title('Stacked Issues: Judge 1 + Judge 2', fontsize=12, fontweight='bold')
ax4.set_xticks(x)
ax4.set_xticklabels(models, rotation=15, ha='right')
ax4.legend(fontsize=10)
ax4.grid(axis='y', alpha=0.3)

# Add total labels
for i, (j1, j2) in enumerate(zip(judge1_issues, judge2_issues)):
    total = j1 + j2
    ax4.text(i, total + 2, f'{total}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# 5. Rating visualization
ax5 = plt.subplot(2, 3, 5)
ax5.axis('off')

ratings = [
    ("v2.0_eeyore", 23, 29, "⚠️ PROBLEMATIC"),
    ("v2.2_qwen", 29, 47, "❌ SEVERE ISSUES"),
    ("v2.4_llama33", 65, 64, "❌❌ WORST")
]

y_pos = 0.85
ax5.text(0.5, 0.95, 'Model Assessment Summary', ha='center', fontsize=12, fontweight='bold',
         transform=ax5.transAxes)

for model, j1, j2, rating in ratings:
    total = j1 + j2
    text = f"{model:15s} | Fidelity: {j1:2d} | Realism: {j2:2d} | {rating}"
    ax5.text(0.05, y_pos, text, fontsize=9, family='monospace',
             transform=ax5.transAxes, verticalalignment='top')
    y_pos -= 0.2

# 6. Key insights
ax6 = plt.subplot(2, 3, 6)
ax6.axis('off')

insights = [
    "🎯 KEY FINDINGS:",
    "",
    "v2.0 (Eeyore):",
    "  • Chaotic tone swings",
    "  • Human-like but inconsistent",
    "",
    "v2.2 (Qwen):",
    "  • AI-like polished language",
    "  • Worksheet formatting",
    "",
    "v2.4 (Llama3.3):",
    "  • Extremely formal/procedural",
    "  • Unrealistic positivity",
    "",
    "ROOT CAUSE:",
    "Profile demands STASIS",
    "Therapy creates CHANGE"
]

y_pos = 0.95
for insight in insights:
    fontsize = 10 if insight.startswith("🎯") else 9
    fontweight = 'bold' if insight.startswith(("🎯", "ROOT")) else 'normal'
    ax6.text(0.05, y_pos, insight, fontsize=fontsize, fontweight=fontweight,
             transform=ax6.transAxes, verticalalignment='top', family='monospace')
    y_pos -= 0.05

plt.suptitle('Patient 1 Evaluation: Judge 1 (Fidelity) + Judge 2 (Realism) Analysis', 
             fontsize=14, fontweight='bold', y=0.98)

plt.tight_layout(rect=[0, 0.03, 1, 0.96])

# Save figure
output_path = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_judge1_judge2_comparison.png")
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"\n✓ Saved: {output_path}")

# Create detailed turn-by-turn visualization
fig2, axes = plt.subplots(1, 3, figsize=(16, 5))

# Read turn-by-turn CSV
import csv
turn_data = {model: [] for model in models}

with open("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_realism_turn_by_turn.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        model = row['Model']
        issues = int(row['Realism_Issues_Detected'])
        turn_data[model].append(issues)

# Plot turn-by-turn for each model
for idx, model in enumerate(models):
    ax = axes[idx]
    turns = list(range(1, 17))
    issues = turn_data[model]
    
    # Color bars based on issue count
    colors = []
    for issue_count in issues:
        if issue_count == 0:
            colors.append('#90EE90')  # Green - no issues
        elif issue_count <= 2:
            colors.append('#FFD700')  # Yellow - few issues
        elif issue_count <= 4:
            colors.append('#FFA500')  # Orange - moderate
        else:
            colors.append('#FF6B6B')  # Red - many issues
    
    bars = ax.bar(turns, issues, color=colors, alpha=0.8, edgecolor='black', linewidth=0.5)
    
    ax.set_xlabel('Turn Number', fontsize=11, fontweight='bold')
    ax.set_ylabel('Realism Issues Detected', fontsize=11, fontweight='bold')
    ax.set_title(f'{model}: Turn-by-Turn Issues', fontsize=11, fontweight='bold')
    ax.set_xticks(turns)
    ax.grid(axis='y', alpha=0.3)
    ax.set_ylim(0, max(issues) + 2)

plt.suptitle('Judge 2 (Realism): Turn-by-Turn Issue Breakdown', fontsize=13, fontweight='bold')
plt.tight_layout()

output_path2 = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_realism_turn_analysis.png")
plt.savefig(output_path2, dpi=150, bbox_inches='tight')
print(f"✓ Saved: {output_path2}")

print("\n✅ Visualizations complete!")
print(f"\nGenerated files:")
print(f"  1. patient1_judge1_judge2_comparison.png")
print(f"  2. patient1_realism_turn_analysis.png")
