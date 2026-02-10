# v2.5 Results

Evaluation results and visualizations from the v2.5 evaluation round.

## Files

### JSON Results (Raw Scores)

#### `patient1_v2.5_results_20260205_035615.json`
Raw judge scores for Patient 1 across all 5 models.

**Structure**:
```json
{
  "model_name": "eeyore",
  "profile_id": "patient_1_eeyore_chatgpt",
  "conversation_length": 16,
  "judge_1_scores": {
    "overall_composite_score": 0.670,
    "metrics": {...}
  },
  "judge_2_scores": {
    "overall_score": 0.650,
    "dimensions": {...}
  },
  "timestamp": "2026-02-05T03:56:15"
}
```

#### `patient2_v2.5_results_20260205_074947.json`
Raw judge scores for Patient 2 across all 5 models.

### Visualizations

#### `patient1_individual_analysis.png`
6-panel visualization for Patient 1:
1. **Bar Chart** - Model rankings with scores
2. **Horizontal Ranking** - Best to worst with medals
3. **Score Distribution** - Histogram with mean/median
4. **Threshold Analysis** - Top tier (≥0.77) vs other
5. **Radar Chart** - Circular profile comparison
6. **Statistics** - Mean, median, std dev, min/max

**Key insight**: Shows GPT-5.2 and Llama 3.1 at top, Qwen with critical failures.

#### `patient2_individual_analysis.png`
Same 6-panel structure for Patient 2.

**Key insight**: Patient 2 shows more models in top tier, Qwen recovers better.

#### `v2.5_all_models_comparison.png`
6-panel side-by-side comparison:
1. **Patient 1 vs Patient 2 Bar Chart** - Direct model comparison
2. **Patient 1 Rankings** - Sorted scores
3. **Patient 2 Rankings** - Sorted scores
4. **Consistency Analysis** - Δ between patients
5. **Patient 1 Radar** - Circular profile
6. **Patient 2 Radar** - Circular profile

**Key insight**: Shows perfect consistency (Δ=0.000) for GPT-5.2 and Llama 3.1.

---

## Results Summary

### Round 2 Scores (v2.5)

**Patient 1** (16-turn conversation):
- eeyore: 0.670
- gpt52: 0.808 ⭐
- qwen: 0.564 ⚠️
- llama31: 0.808 ⭐
- llama33: 0.770

**Patient 2** (16-turn conversation):
- eeyore: 0.720
- gpt52: 0.808 ⭐
- qwen: 0.770 (recovered)
- llama31: 0.808 ⭐
- llama33: 0.808 ⭐

### Consistency Analysis

| Model | Δ (Delta) | Interpretation |
|-------|-----------|-----------------|
| gpt52 | 0.000 | Perfect consistency - PRODUCTION READY |
| llama31 | 0.000 | Perfect consistency - PRODUCTION READY |
| llama33 | 0.038 | Excellent stability |
| eeyore | 0.050 | Good stability |
| qwen | 0.206 | **UNRELIABLE - needs investigation** |

**Δ** = |Patient1_Score - Patient2_Score|
- 0.0 = Perfect consistency
- < 0.05 = Excellent
- < 0.10 = Good
- 0.20+ = Unreliable

---

## Key Findings

### ✅ Recommended for Production
- **GPT-5.2**: 0.808 average, perfect consistency
- **Llama 3.1**: 0.808 average, perfect consistency

Both demonstrate:
- Consistent performance across patients
- High authenticity (Realism)
- Strong profile adherence (Fidelity)
- No language corruption issues

### ⚠️ Needs Investigation
- **Qwen**: Language corruption detected in Patient 1
  - Patient 1: 0.564 (critical failures)
  - Patient 2: 0.770 (recovered)
  - Suggests model instability or prompt-dependent behavior

### ✓ Good Performers
- **Llama 3.3**: 0.770-0.808, minor consistency gap (0.038)
- **Eeyore**: 0.670-0.720, stable baseline

---

## Interpreting the Scores

### Fidelity Score (Judge 1)
- **0.80+ ✓**: Excellent clinical profile adherence
- **0.70-0.79**: Good, mostly consistent
- **0.60-0.69**: Fair, some deviations
- **0.50-0.59**: Poor, notable hallucinations
- **<0.50**: Unusable

### Realism Score (Judge 2)
- **0.80+ ✓**: Highly authentic, natural conversation
- **0.70-0.79**: Good realism, mostly natural
- **0.60-0.69**: Fair, some artificial elements
- **0.50-0.59**: Poor, obvious chatbot patterns
- **<0.50**: Critical issues (language corruption, etc.)

### Composite (Combined)
Average of Judge 1 + Judge 2, showing overall quality.

---

## Comparing Rounds

**Round 1 (v2.1)** - See `../analysis_round_1_20260205/`
- Baseline evaluation with limited models
- Older judge implementations

**Round 2 (v2.5)** - Current folder
- All 5 models evaluated
- Improved judges with language coherence detection
- Consistency analysis across patients

**Improvement**: v2.5 judges are more sophisticated and catch language corruption.

---

## For Presentations

### Best Charts to Show PI
1. `v2.5_all_models_comparison.png` - Overall comparison
2. `patient1_individual_analysis.png` - Detailed Patient 1
3. `patient2_individual_analysis.png` - Detailed Patient 2

### Key Talking Points
- GPT-5.2 and Llama 3.1 are production-ready
- Perfect consistency (same score on both patients) = reliable
- Qwen has language issues requiring fixes
- Judges measure both clinical accuracy (Fidelity) and authenticity (Realism)

---

## Data Quality Notes

- All 5 models evaluated on same 2 patient profiles
- Each patient: 16 turns of conversation
- Each judges: Independent evaluation (can disagree)
- Composite score: Weighted average of both judges
- Results saved with timestamps for reproducibility

---

## Next Steps

1. **For Production**: Deploy GPT-5.2 and Llama 3.1
2. **For Improvement**: Debug Qwen language issues
3. **For Comparison**: Compare v2.1 (Round 1) vs v2.5 (Round 2)
4. **For New Rounds**: Archive this to `analysis_round_2_*` when evaluating v2.6+

---

## File Access

All JSON and PNG files are readable:
- View JSON: `cat patient1_v2.5_results_*.json`
- View PNG: Open in image viewer
- Parse JSON: `python -m json.tool patient1_v2.5_results_*.json`
