# Quick Start Guide - Judge 2 Evaluation

## TL;DR - Execute Judge 2 on Patient 1

```bash
cd /nas/ucb/enockniyonkuru/Eeyore
source venv/bin/activate
export $(cat .env | grep OPENAI_API_KEY | xargs)
python scripts/judges/evaluate_patient1_realism_stateful.py
```

**Time:** 60-90 seconds  
**Output:** 4 CSV files + JSON results

---

## What's Done ✅

| Component | Status | Details |
|-----------|--------|---------|
| **Judge 1** | ✅ COMPLETE | Fidelity evaluation on Patient 1 |
| **Judge 2** | ✅ READY | Realism evaluation (code ready to execute) |
| **Judge 1 Reports** | ✅ GENERATED | 4 CSVs + JSON + Visualizations |
| **Judge 2 Reports** | ⏳ PENDING | Will generate after execution |
| **Documentation** | ✅ COMPLETE | 10+ detailed guides |

---

## Judge 1 Results (Already Complete)

**v2.0_eeyore:** 23 issues (1.44/turn) - Chaotic  
**v2.2_qwen:** 29 issues (1.81/turn) - Declining  
**v2.4_llama33:** 65 issues (4.06/turn) - Worst  

📊 View: `scripts/judges/patient1_stateful_comparison.csv`

---

## Judge 2 - Ready to Execute

**Purpose:** Check if patient responses sound authentically human

**Dimensions:**
- Communicative Realism (40%) - Does language sound human?
- Psychological Realism (35%) - Is emotional weight authentic?
- Conceptual Realism (25%) - Is narrative consistent?

**Status:** Code complete, syntax validated, ready to run

---

## Files to Read

### For Quick Understanding
1. **FINAL_SESSION_SUMMARY.md** - What was built
2. **EVALUATION_COMPLETE_ARCHITECTURE.md** - How it works
3. **JUDGE2_EXECUTION_GUIDE.md** - How to run

### For Execution
Just run the command above!

### After Execution
Compare results:
```bash
# View Judge 2 results
cat scripts/judges/patient1_realism_comparison.csv

# Compare both judges
paste <(cut -d',' -f1-3 scripts/judges/patient1_stateful_comparison.csv) \
      <(cut -d',' -f2-4 scripts/judges/patient1_realism_comparison.csv)
```

---

## What Happens When You Execute

1. **Loads conversations** (v2.0, v2.2, v2.4)
2. **Evaluates 16 turns each** with full memory
3. **Tracks emotional trajectory** across conversation
4. **Detects realism issues** (sudden mood shifts, AI patterns, etc.)
5. **Generates reports:**
   - `patient1_realism_results.json`
   - `patient1_realism_performance_report.csv`
   - `patient1_realism_turn_by_turn.csv`
   - `patient1_realism_comparison.csv`

---

## Expected Output

Console will show:
```
================================================================================
Evaluating v2.0_eeyore
================================================================================
Loaded 16 turns with patient messages

Evaluating patient messages (turn-by-turn with memory)...
  Patient Turn 1: Evaluating...
  Patient Turn 2: Evaluating...
  ...

Realism Scores:
- Communicative Realism: 7/10
- Psychological Realism: 6/10
- Conceptual Realism: 7/10

[Full detailed report...]

================================================================================
COMPARATIVE SUMMARY
================================================================================

v2.0_eeyore:
  Total turns evaluated: 16
  Has realism issues: true
  Flags (first 5): [...]
```

---

## Troubleshooting

### Error: API Key not set
```bash
export $(cat .env | grep OPENAI_API_KEY | xargs)
echo $OPENAI_API_KEY  # Should show key
```

### Error: Files not found
```bash
ls scripts/v2_5_experiments_2_patients/simulation_*/Patient_1*
# Should show 3 JSON files
```

### Error: Timeout
```bash
# Run with longer timeout
timeout 1800 python scripts/judges/evaluate_patient1_realism_stateful.py
```

---

## Next Steps After Execution

1. ✅ Review realism reports
2. ✅ Compare with Judge 1 results
3. ✅ Prepare Patient 2 evaluation
4. ✅ Create unified dashboard

---

## File Organization

```
scripts/judges/
├── ai_judge_1_fidelity.py              ✅ Judge 1 code
├── ai_judge_2_realism.py               ✅ Judge 2 code
├── evaluate_patient1_stateful.py        ✅ Judge 1 executor
├── evaluate_patient1_realism_stateful.py ✅ Judge 2 executor
│
├── patient1_stateful_*.csv              ✅ Judge 1 results
├── patient1_stateful_*.json             ✅ Judge 1 data
│
├── patient1_realism_*.csv               ⏳ Judge 2 results (pending)
├── patient1_realism_*.json              ⏳ Judge 2 data (pending)
│
└── *.md                                 ✅ Documentation
```

---

## Ready? Execute Now!

```bash
cd /nas/ucb/enockniyonkuru/Eeyore
source venv/bin/activate
export $(cat .env | grep OPENAI_API_KEY | xargs)
python scripts/judges/evaluate_patient1_realism_stateful.py
```

---

**Status:** ✅ Ready to Execute  
**Estimated Time:** 60-90 seconds  
**Expected Output:** 4 CSV + 1 JSON file
