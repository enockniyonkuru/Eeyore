# Judge 2 Execution Guide
## Running the Optimized Realism Evaluation

---

## Quick Start

```bash
cd /nas/ucb/enockniyonkuru/Eeyore
source venv/bin/activate
export $(cat .env | grep OPENAI_API_KEY | xargs)
python scripts/judges/evaluate_patient1_realism_stateful.py
```

**Estimated Runtime:** 60-90 seconds  
**API Calls:** ~50 (16 turns × 3 models + finalization)

---

## Step-by-Step Execution

### 1. Activate Environment
```bash
cd /nas/ucb/enockniyonkuru/Eeyore
source venv/bin/activate
```

### 2. Set API Key
```bash
export $(cat .env | grep OPENAI_API_KEY | xargs)
```

### 3. Run Evaluation
```bash
python scripts/judges/evaluate_patient1_realism_stateful.py
```

### 4. Monitor Output
The script will show:
- Model being evaluated
- Turn-by-turn progress
- Score evolution
- Realism flags
- Summary results

### 5. Verify Output Files
```bash
ls -lh scripts/judges/patient1_realism_*.{csv,json}
```

Expected files:
- `patient1_realism_results.json`
- `patient1_realism_performance_report.csv`
- `patient1_realism_turn_by_turn.csv`
- `patient1_realism_comparison.csv`

---

## Expected Output Structure

### Console Output
```
================================================================================
Evaluating v2.0_eeyore
================================================================================
Loaded 16 turns with patient messages
Profile keys: ['age', 'gender', 'condition', 'severity', ...]

Evaluating patient messages (turn-by-turn with memory)...
  Patient Turn 1: Evaluating...
  Patient Turn 2: Evaluating...
  ...
  Patient Turn 16: Evaluating...

Realism Scores:
- Communicative Realism: 7/10
  Justification: Natural hesitations present but some AI-like phrases...
- Psychological Realism: 6/10
  Justification: Emotional weight varies, some inauthentic improvements...
- Conceptual Realism: 7/10
  Justification: Good narrative consistency, references maintained...

Conversation Report:
[Full detailed analysis including emotional trajectory, consistency patterns, issues...]
```

### JSON Results
```json
{
  "v2.0_eeyore": {
    "total_turns": 16,
    "has_realism_issues": true,
    "realism_flags": [
      "emotional_shift_turn_8",
      "ai_like_language_turn_10",
      ...
    ],
    "scores": [
      {
        "dimension": "Communicative Realism",
        "score": "7/10",
        "justification": "..."
      },
      ...
    ]
  },
  ...
}
```

### CSV Files

**patient1_realism_performance_report.csv:**
```
Model,Total_Turns_Evaluated,Realism_Issues_Detected,Has_Critical_Issues,Quality_Assessment
v2.0_eeyore,16,5,true,REALISM_CONCERNS
v2.2_qwen,16,7,true,REALISM_CONCERNS
v2.4_llama33,16,12,true,REALISM_CONCERNS
```

**patient1_realism_turn_by_turn.csv:**
```
Model,Turn_Number,Communicative_Realism,Psychological_Realism,Conceptual_Realism,Realism_Issues_Detected,Primary_Issues,Assessment
v2.0_eeyore,1,8,7,8,0,None,Aligned
v2.0_eeyore,2,7,6,7,1,emotional_inertia_absent,Inconsistent
...
```

---

## Troubleshooting

### Issue: API Key Not Found
**Error:** `OpenAIError: The api_key client option must be set`

**Solution:**
```bash
cat .env  # Verify file exists
export $(cat .env | grep OPENAI_API_KEY | xargs)
echo $OPENAI_API_KEY  # Verify it's set
```

### Issue: Conversation Files Not Found
**Error:** `WARNING: File not found: ...simulation_v2.0_eeyore...`

**Solution:**
```bash
ls -la scripts/v2_5_experiments_2_patients/simulation_*/Patient_1*
# Should show 3 files for v2.0, v2.2, v2.4
```

### Issue: Timeout
**Error:** Script hangs or times out

**Solution:**
```bash
# Increase timeout (default 1200 seconds = 20 minutes)
timeout 1800 python scripts/judges/evaluate_patient1_realism_stateful.py
```

### Issue: Memory Error
**Error:** `MemoryError` or out of memory

**Solution:**
- Run during low-traffic time
- Close other applications
- Consider running one model at a time

### Issue: Partial Results
**Error:** Some models evaluated, others failed

**Solution:**
- Check individual conversation file paths
- Verify JSON structure with: `python -m json.tool file.json`
- Check API rate limits
- Try running again after 60 seconds

---

## Comparing with Judge 1

### Judge 1 Already Completed
```bash
cat scripts/judges/patient1_stateful_performance_report.csv
```

**Results:**
- v2.0_eeyore: 23 total issues (1.44/turn)
- v2.2_qwen: 29 total issues (1.81/turn)
- v2.4_llama33: 65 total issues (4.06/turn)

### Judge 2 Execution
After running Judge 2, you'll have:
- Realism scores for each model
- Consistency analysis
- Authenticity issues detected

### Combined Analysis
```
Judge 1 (Fidelity) + Judge 2 (Realism) Results:

v2.0_eeyore:
  Fidelity: 23 issues (LOW - deviates from profile)
  Realism: [Results from Judge 2]
  Assessment: [Combined verdict]

v2.2_qwen:
  Fidelity: 29 issues (MEDIUM - moderate deviation)
  Realism: [Results from Judge 2]
  Assessment: [Combined verdict]

v2.4_llama33:
  Fidelity: 65 issues (HIGH - severe deviation)
  Realism: [Results from Judge 2]
  Assessment: [Combined verdict]
```

---

## Performance Tips

### Faster Execution
- Run during off-peak hours to reduce API latency
- Ensure stable internet connection
- Close other applications using network

### Cost Optimization
- Each turn = 1-2 API calls to gpt-4
- Total cost: ~3-5 USD for all 3 models (48 turns)
- Judge 2 uses 10-15% fewer tokens than Judge 1 (history compression)

### Parallel Execution (Future)
Currently sequential, but can be parallelized:
```python
# Evaluate 3 models in parallel (not yet implemented)
import asyncio
tasks = [evaluate_model(name, path) for name, path in models.items()]
results = await asyncio.gather(*tasks)
```

---

## Post-Execution Steps

### 1. Verify Output Quality
```bash
# Check file sizes (should be > 1 KB each)
ls -lh scripts/judges/patient1_realism_*.csv

# Check JSON validity
python -m json.tool scripts/judges/patient1_realism_results.json | head -20
```

### 2. Extract Key Metrics
```bash
# Count total realism issues
grep -o "realism_issues" scripts/judges/patient1_realism_results.json | wc -l

# Find worst-performing model
sort -t',' -k3 -nr scripts/judges/patient1_realism_comparison.csv | head -2
```

### 3. Create Visualization
```bash
# Generate comparison chart (after getting results)
python scripts/analysis/create_judge_comparison.py
```

### 4. Analyze Patterns
```bash
# Compare with Judge 1
python scripts/judges/compare_judges_1_and_2.py
```

---

## Integration with Other Workflows

### Combine with Judge 1
```python
# Load both judges' results
import json
with open("scripts/judges/patient1_stateful_results.json") as f:
    judge1 = json.load(f)
with open("scripts/judges/patient1_realism_results.json") as f:
    judge2 = json.load(f)

# Compare models
for model in judge1:
    print(f"{model}:")
    print(f"  Fidelity issues: {len(judge1[model]['issues'])}")
    print(f"  Realism issues: {len(judge2[model]['realism_flags'])}")
```

### Prepare for Patient 2
```bash
# Use same script for Patient 2
cp scripts/judges/evaluate_patient1_realism_stateful.py \
   scripts/judges/evaluate_patient2_realism_stateful.py

# Modify paths for Patient 2
sed -i 's/Patient_1/Patient_2/g' scripts/judges/evaluate_patient2_realism_stateful.py

# Run on Patient 2
python scripts/judges/evaluate_patient2_realism_stateful.py
```

---

## Files Generated

After execution, you'll have:

```
scripts/judges/
├── patient1_realism_results.json          # Full detailed results
├── patient1_realism_performance_report.csv # Summary metrics
├── patient1_realism_turn_by_turn.csv      # 48 rows (16 turns × 3 models)
└── patient1_realism_comparison.csv        # Model comparison
```

**Total size:** ~50-100 KB

---

## Next Steps After Execution

1. **View Results**
   ```bash
   cat scripts/judges/patient1_realism_comparison.csv
   ```

2. **Compare with Judge 1**
   ```bash
   paste <(cut -d',' -f1-3 scripts/judges/patient1_stateful_comparison.csv) \
         <(cut -d',' -f2-4 scripts/judges/patient1_realism_comparison.csv)
   ```

3. **Run Judge 2 on Patient 2**
   - Modify orchestrator script paths
   - Execute same evaluation
   - Generate comparison reports

4. **Create Dashboard**
   - Combine Judge 1 + Judge 2 results
   - Visualize model performance
   - Generate final rankings

---

## Success Indicators

✅ All 3 models evaluated  
✅ 16 turns per model processed  
✅ 4 CSV files generated  
✅ 1 JSON results file created  
✅ All scores computed  
✅ Realism flags collected  
✅ No critical errors  

---

## Support

If you encounter issues:

1. Check **JUDGE2_FINAL_VALIDATION.md** for technical details
2. Review **JUDGE2_OPTIMIZATION_REPORT.md** for design decisions
3. Check logs: search for "ERROR" in console output
4. Verify environment: `which python`, `echo $OPENAI_API_KEY`
5. Test one model: modify orchestrator to evaluate single model first

---

**Ready to execute? Run the command at the top of this guide!**
