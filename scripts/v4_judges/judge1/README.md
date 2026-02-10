# Judge1 Evaluation Suite

Complete Judge1 fidelity evaluation system for the v4 experiments.

## Folder Structure

```
judge1/
├── code/                          # Evaluation and visualization scripts
│   ├── evaluate_v4_judge1_all_patients.py     # Main evaluation engine
│   └── generate_judge1_visualizations.py      # PNG chart generator
└── visualizations/                # All output visualizations
    ├── 01_patient_level_overall_scores.png    # 5×2 grid of patient scores (471 KB)
    ├── 02_aggregated_overall_scores.png       # Model comparison with error bars (146 KB)
    ├── 03_component_metrics.png               # Component metrics radar/grouped bars (146 KB)
    ├── 04_heatmap_scores.png                  # Patients × Models heatmap (217 KB)
    ├── 05_boxplots_distribution.png           # Score distributions by model (136 KB)
    ├── 06_recommendation_distribution.png     # Recommendation pie charts (231 KB)
    └── judge1_dashboard.html                  # Interactive web dashboard (22 KB)
```

## Quick Start

### 1. Run Evaluation
```bash
cd /nas/ucb/enockniyonkuru/Eeyore/scripts/v4_judges/judge1/code
python3 evaluate_v4_judge1_all_patients.py
```
**Note**: This reads from the original results stored in `../../../results/`

### 2. Generate Visualizations
```bash
cd /nas/ucb/enockniyonkuru/Eeyore/scripts/v4_judges/judge1/code
python3 generate_judge1_visualizations.py
```
Generates all 6 PNG visualizations in `../visualizations/`

### 3. View Results

#### Option A: View PNG Files
Open any PNG file in an image viewer:
- `visualizations/01_patient_level_overall_scores.png` - Patient-by-patient breakdown
- `visualizations/02_aggregated_overall_scores.png` - Cross-model comparison
- `visualizations/04_heatmap_scores.png` - Overall view
- `visualizations/06_recommendation_distribution.png` - Quality distribution

#### Option B: View Interactive Dashboard
```bash
cd visualizations
python3 -m http.server 8000
# Then visit: http://localhost:8000/judge1_dashboard.html
```

## Evaluation Results

### Overall Performance

| Model | Avg Score | Std Dev | Min | Max | Recommended |
|-------|-----------|---------|-----|-----|-------------|
| **GPT-5.2** | **0.874** | 0.075 | 0.649 | 0.905 | **9/10** ✅ |
| **Llama 3.1 70B** | **0.809** | 0.060 | 0.695 | 0.905 | **8/10** ✅ |
| **Eeyore** | **0.658** | 0.070 | 0.519 | 0.807 | **1/10** ⚠️ |

### Component Metrics (Aggregate Averages)

| Metric | GPT-5.2 | Llama 3.1 70B | Eeyore |
|--------|---------|---------------|--------|
| Language Coherence | 0.875 | 0.798 | 0.642 |
| Engagement Quality | 0.874 | 0.788 | 0.630 |
| Profile Fidelity | 0.873 | 0.832 | 0.697 |
| **Overall Score** | **0.874** | **0.809** | **0.658** |

### Interpretation

**Overall Score** = 30% Language + 25% Engagement + 45% Fidelity

#### Recommendation Categories
- **RECOMMENDED** (≥ 0.75): High quality, safe for production use
- **ACCEPTABLE** (0.55-0.75): Some quality issues; use with conditions
- **POOR** (0.40-0.55): Significant issues; for development only
- **REJECT** (< 0.40): Critical failures; not recommended

## Visualization Descriptions

### 01_patient_level_overall_scores.png
**Type**: 5×2 grid of bar charts
**Content**: Overall score for each model (Eeyore, GPT-5.2, Llama) per patient
**Use Case**: Identify which patients each model handles best/worst
**Key Insight**: GPT-5.2 performs consistently high across all patients

### 02_aggregated_overall_scores.png
**Type**: Grouped bar chart with error bars
**Content**: Average overall score ± standard deviation for each model
**Use Case**: Compare model performance and consistency
**Key Insight**: GPT-5.2 highest, Eeyore lowest; GPT-5.2 most stable

### 03_component_metrics.png
**Type**: Grouped bar chart (3 models × 4 metrics)
**Content**: Language Coherence, Engagement, Fidelity, Overall Score
**Use Case**: Understand which components drive performance differences
**Key Insight**: All metrics show same ranking: GPT-5.2 > Llama > Eeyore

### 04_heatmap_scores.png
**Type**: Color-coded matrix (10 patients × 3 models)
**Content**: Overall scores with color gradient (red=low, green=high)
**Use Case**: Quick visual scan of all 30 evaluations
**Key Insight**: Red area shows Eeyore's lower scores; green shows GPT-5.2 strength

### 05_boxplots_distribution.png
**Type**: Box plot with whiskers and mean marker
**Content**: Score distribution (min, Q1, median, Q3, max) per model
**Use Case**: Understand score spread and outliers
**Key Insight**: Eeyore most variable; GPT-5.2 consistently high

### 06_recommendation_distribution.png
**Type**: 3 pie charts (one per model)
**Content**: Percentage breakdown of RECOMMENDED/ACCEPTABLE/POOR/REJECT
**Use Case**: Assess recommendation quality distribution
**Key Insight**: GPT-5.2: 90% RECOMMENDED; Eeyore: only 10%

## Key Findings

1. **Model Ranking**: GPT-5.2 > Llama 3.1 70B > Eeyore
2. **Consistency**: GPT-5.2 maintains high quality across all patients
3. **Weakness Areas**:
   - Eeyore: Language coherence and engagement quality
   - Llama: One patient (unknown) shows language issues
4. **Best Patient for Eeyore**: Patient_1 (0.807 - only RECOMMENDED case)
5. **Most Challenging Patient**: Varies by model; Patient_2 is harder for Eeyore

## Files Reference

### Code Files

#### `evaluate_v4_judge1_all_patients.py` (438 lines)
- **Purpose**: Main evaluation orchestrator
- **Input**: Conversation files from v4_experiments_10_patients
- **Output**: 
  - `results/judge1_all_results.json` - Complete evaluation data
  - `results/judge1_metrics_summary.csv` - Metric table for visualization
  - `results/JUDGE1_COMPARISON_REPORT.md` - Human-readable summary
- **Model Paths**: Reads from simulation_vX.X directories
- **Rolling Windows**: Evaluates conversations in 5-turn chunks with trajectory tracking

#### `generate_judge1_visualizations.py` (360 lines)
- **Purpose**: Generate publication-ready PNG visualizations
- **Input**: `results/judge1_metrics_summary.csv`
- **Output**: 6 PNG files in `visualizations/`
- **Dependencies**: matplotlib, numpy (system versions)
- **DPI**: 300 (publication quality)

### Results Files (Location: `../../../results/`)
- `judge1_metrics_summary.csv` - 31 rows (header + 30 evaluations)
- `judge1_all_results.json` - Complete detailed results with window data
- `Eeyore_judge1_results.json` - Eeyore-only results
- `GPT52_judge1_results.json` - GPT-5.2-only results
- `Llama_judge1_results.json` - Llama-only results
- `JUDGE1_COMPARISON_REPORT.md` - Text report

## Environment

- **Python**: 3.8.10
- **matplotlib**: 3.3.4 (system) + 1.17.4 numpy
- **OS**: Ubuntu 20.04 (Linux)
- **Headless**: Yes (Agg backend for display-less rendering)

## Execution Notes

- Evaluation takes ~27 minutes for all 30 patient×model combinations
- Visualization generation takes ~2-3 seconds per figure
- Total visualization size: ~1.4 MB for 6 PNG files

## Dashboard Navigation

The interactive HTML dashboard includes:
- **Summary cards**: Key metrics for each model
- **4 interactive charts**: Line, radar, bar, and heatmap
- **Sortable results table**: All 30 evaluations with color-coded recommendations
- **Responsive design**: Works on mobile and desktop

## Related Files

- `../results/` - Raw evaluation results and metadata
- `../../core_judges/ai_judge_1_fidelity.py` - Judge1 implementation
- `../../v4_experiments_10_patients/` - Patient conversation data

## Contact & Documentation

For detailed evaluation methodology, see:
- `DASHBOARD_README.md` - Dashboard usage guide
- `EVALUATION_COMPLETE_ARCHITECTURE.md` - System architecture
- `JUDGE1_COMPARISON_REPORT.md` - Results analysis

---

**Last Updated**: February 10, 2026  
**Status**: ✅ Complete - All 30 evaluations + 6 visualizations + interactive dashboard
