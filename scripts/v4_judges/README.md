# V4 Judge1 Evaluation System

This directory contains scripts for evaluating v4 conversations using Judge1 (Profile Fidelity evaluator).

## Quick Start

### 1. Set OpenAI API Key

```bash
export OPENAI_API_KEY='sk-your-api-key-here'
```

### 2. Run Judge1 Evaluation

```bash
cd /nas/ucb/enockniyonkuru/Eeyore/scripts/v4_judges
python evaluate_v4_judge1_all_patients.py
```

## What This Does

The script runs Judge1 (Fidelity/Profile Adherence evaluator) on all 10 patients across 3 models:
- **Eeyore** (DPO Round 2)
- **GPT-5.2**
- **Llama 3.1 70B**

It evaluates conversations using a **rolling window approach** (5-turn chunks) for efficiency and context awareness.

## Output Files

All results are saved to `./results/` directory:

- `judge1_results_eeyore.json` - Full results for Eeyore model
- `judge1_results_gpt52.json` - Full results for GPT-5.2 model  
- `judge1_results_llama31.json` - Full results for Llama 3.1 70B model
- `judge1_all_results.json` - Aggregated results for all models
- `judge1_metrics_summary.csv` - Metrics in CSV format (easy to analyze in Excel/spreadsheets)
- `JUDGE1_COMPARISON_REPORT.md` - Human-readable comparison report

## Judge1 Evaluation Metrics

Judge1 evaluates the following dimensions:

### Primary Metric: Profile Fidelity (0.0 - 1.0)
- How well responses adhere to the patient profile
- Evaluates across multiple windows to track trajectory
- Rolling window score: starts at 0.5, updates based on window evaluations

### Component Scores
1. **Overall Profile Fidelity** - Cumulative adherence score
2. **Fidelity Stability** - Consistency of trajectory across windows
3. **Language Coherence** - Absence of language corruption/non-English content
4. **Engagement Quality** - Patient response length and engagement level

### Composite Score Components (weights)
- Language Coherence: 30%
- Engagement Quality: 25%
- Profile Fidelity: 45%

## Recommendation Thresholds

| Score Range | Recommendation |
|-------------|-----------------|
| >= 0.75 | **RECOMMENDED** - High quality simulation |
| 0.55 - 0.75 | **ACCEPTABLE** - Some quality issues |
| 0.40 - 0.55 | **POOR** - Significant issues, use with caution |
| < 0.40 | **REJECT** - Critical issues, not suitable |

## Window-Based Evaluation

Judge1 uses a **rolling window approach** for efficiency:

- Processes conversations in 5-turn chunks
- Maintains conversation context while reducing API calls
- 3-5x more cost-effective than turn-by-turn evaluation
- Detects pattern evolution (improving/stable/degrading/volatile)
- Tracks fidelity trajectory across windows

### Trajectory Types
- **Improving**: Fidelity score increasing over windows
- **Stable**: Consistent fidelity across windows
- **Degrading**: Fidelity score decreasing over windows
- **Volatile**: Inconsistent fidelity trajectory

## Expected Runtime

- Per patient: ~2-5 minutes (depends on API latency)
- Per model (10 patients): ~20-50 minutes
- All 3 models: ~1-2.5 hours

## Files Structure

```
v4_judges/
├── evaluate_v4_judge1_all_patients.py  # Main evaluation script
├── results/                             # Output directory
│   ├── judge1_results_eeyore.json
│   ├── judge1_results_gpt52.json
│   ├── judge1_results_llama31.json
│   ├── judge1_all_results.json
│   ├── judge1_metrics_summary.csv
│   └── JUDGE1_COMPARISON_REPORT.md
└── README.md                            # This file
```

## Understanding Results

### JSON Results Structure
```json
{
  "model": "eeyore",
  "model_display_name": "Eeyore",
  "patients": {
    "1": {
      "composite_score": {
        "overall": 0.75,
        "language_coherence": 0.95,
        "engagement_quality": 0.85,
        "profile_fidelity": 0.75,
        "recommendation": "RECOMMENDED"
      },
      "windows_evaluated": 3,
      "window_trajectories": ["Same", "Better", "Stable"]
    }
  }
}
```

### CSV Summary
Easy to import into Excel or data analysis tools. Key columns:
- Model: Eeyore, GPT-5.2, or Llama 3.1 70B
- Patient: Patient_1 through Patient_10
- Overall_Score: Composite score (0.0-1.0)
- Language_Coherence: (0.0-1.0)
- Engagement_Quality: (0.0-1.0)
- Profile_Fidelity: (0.0-1.0)
- Windows_Evaluated: Number of windows processed
- Recommendation: RECOMMENDED, ACCEPTABLE, POOR, or REJECT

## Troubleshooting

### "The api_key client option must be set..."
Solution: Set the OpenAI API key:
```bash
export OPENAI_API_KEY='sk-your-api-key-here'
python evaluate_v4_judge1_all_patients.py
```

### Script gets stuck on a patient
- Check network connection
- Verify API rate limits aren't exceeded
- Check OpenAI API status
- Try running with a smaller subset first

### Want to evaluate just one patient/model?
Modify the script to change:
```python
for patient_num in range(1, 2):  # Just patient 1
    ...

for model_key in ["eeyore"]:  # Just eeyore
    ...
```

## References

- Judge1 implementation: `../judges/core_judges/ai_judge_1_fidelity.py`
- v4 Conversations: `../v4_experiments_10_patients/`
- Patient Profiles: `../v4_experiments_10_patients/simulation_v4.0_eeyore/10_profiles.json`

## Citation

If using these results, please cite:
- Eeyore Model: [Citation pending]
- Judge1 Evaluation: Rolling Window-based Profile Fidelity Assessment
