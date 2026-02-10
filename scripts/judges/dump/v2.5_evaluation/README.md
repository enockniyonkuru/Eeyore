# v2.5 Evaluation Pipeline

Scripts for evaluating therapy simulation models using the dual-judge system.

## Files

### `evaluate_patient1_v2.5_all_models.py`
Evaluates all 5 models on Patient 1 profile.

**Models evaluated**:
- simulation_v2.0_eeyore (baseline)
- simulation_v2.1_gpt52
- simulation_v2.2_qwen
- simulation_v2.3_llama31_70b
- simulation_v2.4_llama33

**Output**: `../v2.5_results/patient1_v2.5_results_*.json`

**Run**:
```bash
python evaluate_patient1_v2.5_all_models.py
```

**What it does**:
1. Loads Patient 1 profile from data/
2. Loads conversation data for each model
3. Runs both judges on each model
4. Saves results to JSON with timestamps
5. Prints summary table

### `evaluate_patient2_v2.5_all_models.py`
Evaluates all 5 models on Patient 2 profile.

**Output**: `../v2.5_results/patient2_v2.5_results_*.json`

**Run**:
```bash
python evaluate_patient2_v2.5_all_models.py
```

### `analyze_v2.5_results.py`
Comprehensive analysis of v2.5 results.

**Input**: JSON result files from both patient evaluations

**Output**: 
- Text summary with rankings and statistics
- Consistency analysis across patients
- Detailed insights

**Run**:
```bash
python analyze_v2.5_results.py
```

### `visualize_individual_patients.py`
Generates 6-panel individual patient visualizations.

**Panels per patient**:
1. Bar chart of model rankings
2. Horizontal ranking with medals
3. Score distribution histogram
4. Threshold analysis (top tier vs other)
5. Radar chart of all model scores
6. Statistics summary

**Output**: 
- `../v2.5_results/patient1_individual_analysis.png`
- `../v2.5_results/patient2_individual_analysis.png`

**Run**:
```bash
python visualize_individual_patients.py
```

---

## Complete Evaluation Workflow

To evaluate all models from start to finish:

```bash
# Step 1: Evaluate Patient 1
python evaluate_patient1_v2.5_all_models.py
# → Generates patient1_v2.5_results_*.json

# Step 2: Evaluate Patient 2
python evaluate_patient2_v2.5_all_models.py
# → Generates patient2_v2.5_results_*.json

# Step 3: Analyze results
python analyze_v2.5_results.py
# → Prints comprehensive analysis & rankings

# Step 4: Create visualizations
python visualize_individual_patients.py
# → Generates PNG charts for each patient
```

**Total time**: ~10 minutes (depends on API latency)

---

## Expected Results Structure

After running all scripts, you'll have:

```
v2.5_results/
├── patient1_v2.5_results_20260205_035615.json  ← Raw scores
├── patient2_v2.5_results_20260205_074947.json
├── patient1_individual_analysis.png             ← Charts
├── patient2_individual_analysis.png
└── v2.5_all_models_comparison.png

v2.5_evaluation/
├── analyze_v2.5_results.py
├── evaluate_patient1_v2.5_all_models.py
├── evaluate_patient2_v2.5_all_models.py
└── visualize_individual_patients.py
```

---

## Latest v2.5 Results Summary

| Model | Patient 1 | Patient 2 | Consistency |
|-------|-----------|-----------|-------------|
| eeyore | 0.670 | 0.720 | Δ=0.050 |
| **gpt52** | **0.808** | **0.808** | **Δ=0.000 ✓✓** |
| qwen | 0.564 | 0.770 | Δ=0.206 |
| **llama31** | **0.808** | **0.808** | **Δ=0.000 ✓✓** |
| llama33 | 0.770 | 0.808 | Δ=0.038 |

**Interpretation**:
- ✅ **GPT-5.2 & Llama 3.1**: Production-ready (perfect consistency)
- ⚠️ **Qwen**: Language corruption issues (needs investigation)
- ✓ **Llama 3.3**: Strong performer
- ~ **Eeyore**: Reliable baseline but lower scores

---

## For New Evaluations

To evaluate additional models or patients:

1. **Create new evaluation script** based on `evaluate_patient1_v2.5_all_models.py`
2. **Update model list** with new model paths
3. **Run evaluation** following the workflow above
4. **Save results** with clear timestamp: `patientX_vX.X_results_YYYYMMDD_HHMMSS.json`
5. **Create analysis scripts** if comparing multiple rounds

---

## Dependencies

- `asyncio` - Async evaluation
- `openai` - API calls to judges
- `json` - Result serialization
- `matplotlib` - Visualizations
- `numpy` - Statistics

All required for running evaluations.

---

## Troubleshooting

**API Rate Limits**: 
- Judges use 2.0-second throttle between calls
- Should handle most cases without 429 errors

**Missing Data**:
- Check `../../data/` for required profile/conversation files
- Ensure file paths match model structure

**Visualization Issues**:
- GDK errors are non-blocking (X server not available)
- PNG files still generate correctly

---

## Next Steps

- Compare with Round 1 results (in `../analysis_round_1_20260205/`)
- Archive this round when moving to v2.6
- Update PI explanation with latest findings
