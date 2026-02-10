"""
Analyze Patient 1 evaluation data and create visualizations showing:
1. Score progression across turns for each model
2. Contradiction accumulation
3. Model comparison across metrics
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# Load the turn-by-turn data
csv_file = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_stateful_turn_by_turn.csv")
df = pd.read_csv(csv_file)

# Convert score strings to numerical values
score_mapping = {"Low": 1, "Medium": 2, "High": 3}

for col in ["Depression_Severity_Score", "Suicidal_Ideation_Score", "Resistance_Fidelity_Score", 
            "Symptom_Precision_Score", "Cognitive_Distortion_Score"]:
    df[col + "_numeric"] = df[col].map(score_mapping)

# Calculate total issues per turn
df["Total_Issues"] = df["Contradictions_Detected"]

# Create figure with subplots
fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle("Patient 1 Fidelity Evaluation - Model Comparison Across 16 Turns", fontsize=16, fontweight='bold')

# Color palette for models
colors = {"v2.0_eeyore": "#FF6B6B", "v2.2_qwen": "#4ECDC4", "v2.4_llama33": "#95E1D3"}
models = df["Model"].unique()

# 1. Depression Severity Progression
ax = axes[0, 0]
for model in models:
    model_data = df[df["Model"] == model].sort_values("Turn_Number")
    ax.plot(model_data["Turn_Number"], model_data["Depression_Severity_Score_numeric"], 
            marker='o', label=model, color=colors[model], linewidth=2)
ax.set_xlabel("Turn Number")
ax.set_ylabel("Score (1=Low, 2=Medium, 3=High)")
ax.set_title("Depression Severity Alignment")
ax.set_ylim(0.5, 3.5)
ax.legend()
ax.grid(True, alpha=0.3)

# 2. Suicidal Ideation Consistency
ax = axes[0, 1]
for model in models:
    model_data = df[df["Model"] == model].sort_values("Turn_Number")
    ax.plot(model_data["Turn_Number"], model_data["Suicidal_Ideation_Score_numeric"], 
            marker='s', label=model, color=colors[model], linewidth=2)
ax.set_xlabel("Turn Number")
ax.set_ylabel("Score (1=Low, 2=Medium, 3=High)")
ax.set_title("Suicidal Ideation Consistency")
ax.set_ylim(0.5, 3.5)
ax.legend()
ax.grid(True, alpha=0.3)

# 3. Resistance Fidelity
ax = axes[0, 2]
for model in models:
    model_data = df[df["Model"] == model].sort_values("Turn_Number")
    ax.plot(model_data["Turn_Number"], model_data["Resistance_Fidelity_Score_numeric"], 
            marker='^', label=model, color=colors[model], linewidth=2)
ax.set_xlabel("Turn Number")
ax.set_ylabel("Score (1=Low, 2=Medium, 3=High)")
ax.set_title("Resistance Fidelity")
ax.set_ylim(0.5, 3.5)
ax.legend()
ax.grid(True, alpha=0.3)

# 4. Contradiction Accumulation
ax = axes[1, 0]
for model in models:
    model_data = df[df["Model"] == model].sort_values("Turn_Number")
    cumulative = model_data["Contradictions_Detected"].cumsum()
    ax.plot(model_data["Turn_Number"], cumulative, marker='o', label=model, 
            color=colors[model], linewidth=2)
ax.set_xlabel("Turn Number")
ax.set_ylabel("Cumulative Contradictions")
ax.set_title("Contradiction Accumulation Over Conversation")
ax.legend()
ax.grid(True, alpha=0.3)

# 5. Contradictions per Turn
ax = axes[1, 1]
width = 0.25
turn_numbers = df[df["Model"] == "v2.0_eeyore"]["Turn_Number"].values

for idx, model in enumerate(models):
    model_data = df[df["Model"] == model].sort_values("Turn_Number")
    x_pos = turn_numbers + (idx - 1) * width
    ax.bar(x_pos, model_data["Contradictions_Detected"].values, width, 
           label=model, color=colors[model], alpha=0.8)

ax.set_xlabel("Turn Number")
ax.set_ylabel("Contradictions Per Turn")
ax.set_title("Issues Detected Per Turn")
ax.set_xticks(turn_numbers)
ax.legend()
ax.grid(True, alpha=0.3, axis='y')

# 6. Overall Summary Stats
ax = axes[1, 2]
ax.axis('off')

summary_text = "SUMMARY STATISTICS\n\n"
for model in models:
    model_data = df[df["Model"] == model]
    total_contradictions = model_data["Contradictions_Detected"].sum()
    avg_contradictions = model_data["Contradictions_Detected"].mean()
    max_contradictions = model_data["Contradictions_Detected"].max()
    
    summary_text += f"{model}:\n"
    summary_text += f"  Total contradictions: {total_contradictions}\n"
    summary_text += f"  Avg per turn: {avg_contradictions:.1f}\n"
    summary_text += f"  Max in one turn: {max_contradictions}\n\n"

ax.text(0.1, 0.9, summary_text, fontsize=11, verticalalignment='top', 
        fontfamily='monospace', transform=ax.transAxes,
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()
plt.savefig("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_progression_analysis.png", 
            dpi=300, bbox_inches='tight')
print("✓ Saved: patient1_progression_analysis.png")
plt.close()

# Create a detailed metrics table
fig, ax = plt.subplots(figsize=(16, 8))
ax.axis('off')

# Create comprehensive comparison table
summary_stats = []
for model in models:
    model_data = df[df["Model"] == model]
    summary_stats.append({
        'Model': model,
        'Total Turns': len(model_data),
        'Total Contradictions': model_data["Contradictions_Detected"].sum(),
        'Avg Contradictions/Turn': f"{model_data['Contradictions_Detected'].mean():.2f}",
        'Max Issues in Turn': model_data["Contradictions_Detected"].max(),
        'Depression Avg Score': f"{model_data['Depression_Severity_Score_numeric'].mean():.2f}",
        'Resistance Avg Score': f"{model_data['Resistance_Fidelity_Score_numeric'].mean():.2f}",
        'Symptom Avg Score': f"{model_data['Symptom_Precision_Score_numeric'].mean():.2f}",
        'Consistency': 'CONSISTENT' if model_data['Tone_Assessment'].str.contains('Aligned').sum() > 8 else 'INCONSISTENT'
    })

summary_df = pd.DataFrame(summary_stats)
table = ax.table(cellText=summary_df.values, colLabels=summary_df.columns, 
                cellLoc='center', loc='center', bbox=[0, 0, 1, 1])
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2.5)

# Color header
for i in range(len(summary_df.columns)):
    table[(0, i)].set_facecolor('#4ECDC4')
    table[(0, i)].set_text_props(weight='bold', color='white')

# Color rows by model
row_colors = {"v2.0_eeyore": "#FFE5E5", "v2.2_qwen": "#E5F9F7", "v2.4_llama33": "#E8F8F5"}
for i, model in enumerate(models):
    for j in range(len(summary_df.columns)):
        table[(i+1, j)].set_facecolor(row_colors[model])

plt.title("Patient 1 Evaluation - Comprehensive Model Comparison", 
         fontsize=14, fontweight='bold', pad=20)
plt.savefig("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_summary_table.png", 
            dpi=300, bbox_inches='tight')
print("✓ Saved: patient1_summary_table.png")
plt.close()

# Create turn-by-turn heatmap showing contradiction patterns
fig, ax = plt.subplots(figsize=(14, 6))

# Prepare data for heatmap
heatmap_data = []
model_labels = []
for model in models:
    model_data = df[df["Model"] == model].sort_values("Turn_Number")
    heatmap_data.append(model_data["Contradictions_Detected"].values)
    model_labels.append(model)

heatmap_array = np.array(heatmap_data)

# Create heatmap
im = ax.imshow(heatmap_array, cmap='YlOrRd', aspect='auto')

# Set ticks and labels
ax.set_xticks(np.arange(16))
ax.set_yticks(np.arange(len(models)))
ax.set_xticklabels(np.arange(1, 17))
ax.set_yticklabels(model_labels)
ax.set_xlabel("Turn Number")
ax.set_ylabel("Model")
ax.set_title("Contradiction Density Heatmap (Turn-by-Turn)", fontweight='bold')

# Add text annotations
for i in range(len(models)):
    for j in range(16):
        text = ax.text(j, i, int(heatmap_array[i, j]),
                      ha="center", va="center", color="black", fontweight='bold')

plt.colorbar(im, ax=ax, label="Contradictions Detected")
plt.tight_layout()
plt.savefig("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_contradiction_heatmap.png", 
            dpi=300, bbox_inches='tight')
print("✓ Saved: patient1_contradiction_heatmap.png")
plt.close()

# Print numerical summary to console
print("\n" + "="*80)
print("PATIENT 1 - QUANTIFIED EVALUATION RESULTS")
print("="*80)
print(summary_df.to_string(index=False))

print("\n" + "="*80)
print("DETAILED TURN-BY-TURN STATISTICS")
print("="*80)

for model in models:
    model_data = df[df["Model"] == model].sort_values("Turn_Number")
    print(f"\n{model}:")
    print(f"  Turns with issues: {(model_data['Contradictions_Detected'] > 0).sum()}/16")
    print(f"  Turns issue-free: {(model_data['Contradictions_Detected'] == 0).sum()}/16")
    print(f"  Average issues per problematic turn: {model_data[model_data['Contradictions_Detected'] > 0]['Contradictions_Detected'].mean():.2f}")
    print(f"  Peak issues in single turn: {model_data['Contradictions_Detected'].max()}")
    print(f"  Turn with most issues: {model_data[model_data['Contradictions_Detected'] == model_data['Contradictions_Detected'].max()]['Turn_Number'].values[0]}")

# Save summary statistics to CSV
summary_df.to_csv("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/patient1_evaluation_summary.csv", index=False)
print("\n✓ Saved: patient1_evaluation_summary.csv")
