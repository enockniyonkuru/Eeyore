# AI Judge Agents - Quick Reference Card

## 🚀 Quick Start (30 seconds)

```python
from unified_evaluator import UnifiedAIJudgeEvaluator

evaluator = UnifiedAIJudgeEvaluator()
result = evaluator.evaluate(profile, transcript, "conversation_id")

print(f"Fidelity scores: {len(result.fidelity_scores)}")
print(f"Realism scores: {len(result.realism_scores)}")
```

## 📋 What Each Judge Evaluates

### Judge 1: Fidelity (Profile Adherence)
✅ Checks strict compliance to patient profile  
✅ 5 metrics with Low/Medium/High scores  
✅ Detects critical failures (hallucinated facts)  

**Metrics:**
- Depression Severity Alignment
- Suicidal Ideation Consistency
- Resistance Fidelity
- Symptom Precision
- Cognitive Distortion Fidelity

### Judge 2: Realism (Conversational Quality)
✅ Evaluates authenticity vs. AI-like behavior  
✅ 3 dimensions with Low/Moderate/High scores  
✅ Based on validated research scales  

**Dimensions:**
- Communicative Realism (SRS Factor 1)
- Psychological Realism (SRS Factor 3)
- Conceptual Realism (SRS Factor 4)

## 🔧 How to Change Models

### During Creation
```python
judge = AIJudgeFidelity(model="gpt-4-turbo")
evaluator = UnifiedAIJudgeEvaluator(
    fidelity_model="gpt-4-turbo",
    realism_model="gpt-4o"
)
```

### After Creation
```python
judge.set_model("gpt-4-turbo")
evaluator.set_models(fidelity_model="gpt-4o", realism_model="gpt-4-turbo")
```

## 📊 Usage Patterns

### Pattern A: Single Judge (Fidelity Only)
```python
from ai_judge_fidelity import AIJudgeFidelity

judge = AIJudgeFidelity(model="gpt-4.1")
scores, critical_failure = judge.evaluate(profile, transcript)
```

### Pattern B: Single Judge (Realism Only)
```python
from ai_judge_realism import AIJudgeRealism

judge = AIJudgeRealism(model="gpt-4.1")
scores = judge.evaluate(profile, transcript)
```

### Pattern C: Both Judges (Unified)
```python
from unified_evaluator import UnifiedAIJudgeEvaluator

evaluator = UnifiedAIJudgeEvaluator()
result = evaluator.evaluate(profile, transcript, "conv_id")
```

### Pattern D: Async Evaluation (Faster)
```python
import asyncio
from ai_judge_fidelity import AIJudgeFidelity

async def evaluate():
    judge = AIJudgeFidelity()
    scores, critical = await judge.evaluate_async(profile, transcript)
    return scores

asyncio.run(evaluate())
```

### Pattern E: Batch Processing
```python
evaluations = [
    (profile1, transcript1, "conv_001"),
    (profile2, transcript2, "conv_002"),
    (profile3, transcript3, "conv_003"),
]

results = evaluator.evaluate_batch(evaluations)
```

## 💾 Saving Results

```python
from unified_evaluator import save_evaluation_results

results = [result1, result2, result3]
save_evaluation_results(results, "evaluation_results.json")
```

## 📈 Accessing Results

```python
result = evaluator.evaluate(profile, transcript, "conv_id")

# Fidelity results
for score in result.fidelity_scores:
    print(f"{score.metric}: {score.score}")
    print(f"  Evidence: {score.evidence}")

# Realism results
for score in result.realism_scores:
    print(f"{score.dimension}: {score.score}")
    print(f"  Justification: {score.justification}")

# Critical failure check
if result.has_critical_failure:
    print("⚠️  Critical failure detected!")

# Convert to JSON
data = result.to_dict()
```

## 🎯 Model Options

Supported models (tested with GPT-4.1):
- `gpt-4.1` ← Default (primary judge model)
- `gpt-4-turbo`
- `gpt-4o`
- `gpt-4-32k`
- Any OpenAI chat completion model

## 📁 File Guide

| File | What to Use |
|------|-------------|
| `ai_judge_fidelity.py` | When you need profile adherence evaluation |
| `ai_judge_realism.py` | When you need conversational quality evaluation |
| `unified_evaluator.py` | When you need both (recommended) |
| `example_usage.py` | For working examples of all patterns |
| `README.md` | Full documentation |

## ⚙️ Configuration

**Environment Variables:**
```bash
export OPENAI_API_KEY="sk-..."
```

**Temperature Setting:**
- Currently set to 0.3 (low randomness)
- Change in source code if needed

**Max Tokens:**
- Currently set to 2000 per response
- Change in source code if needed

## 🔍 Output Structure

### Fidelity Score Object
```python
FidelityScore(
    metric="Depression Severity Alignment",
    score="High",  # Low / Medium / High
    justification="...",
    evidence="..."  # Direct quote
)
```

### Realism Score Object
```python
RealismScore(
    dimension="Communicative Realism",
    score="High",  # Low / Moderate / High
    justification="...",
    evidence="..."  # Key observations
)
```

### Evaluation Result Object
```python
EvaluationResult(
    conversation_id="conv_001",
    timestamp="2026-02-04T14:57:00",
    fidelity_scores=[...],
    has_critical_failure=False,
    realism_scores=[...],
    notes=""
)
```

## 🚨 Common Issues

**Issue:** `ModuleNotFoundError: No module named 'openai'`  
**Solution:** `pip install openai`

**Issue:** `No API key found`  
**Solution:** Set `OPENAI_API_KEY` environment variable or pass `api_key` parameter

**Issue:** Response parsing fails  
**Solution:** Check that transcript format is correct (list of dicts with "role" and "content")

## 📚 Next Steps

1. Load real conversation data
2. Run initial test evaluation
3. Review output formats
4. Integrate with your pipeline
5. Compare results across different models
6. Fine-tune system prompts if needed

## 💡 Pro Tips

- Use async for batch processing (much faster)
- Save results to JSON for analysis
- Compare fidelity vs realism scores
- Critical failures need manual review
- Test with small dataset first
- Keep API key in environment, not code

---

**Need Help?** See `README.md` or `example_usage.py`
