# Avoiding OpenAI API Rate Limits - Optimization Guide

## Problem
The v2.1 evaluation makes many sequential API calls:
- Per model: 16 turns × 2 judges × 1 call/turn = 32 API calls
- For 3 models: 96+ API calls total
- This hits OpenAI's rate limits → slow evaluation

## Solutions Implemented

### 1. **Throttle Delays** ⏱️
**Problem:** Rapid-fire API requests trigger rate limits  
**Solution:** Insert configurable delays between calls

```python
THROTTLE_DELAY = 2.0  # 2 seconds between calls
```

**Impact:**
- 16 turns × 2 seconds = 32 second delay minimum
- Prevents rate limit errors
- Predictable execution time

**Adjust for your tier:**
- Free tier: 3-5 seconds
- Pay-as-you-go: 1-2 seconds
- Pro plan: 0.5-1 second

---

### 2. **Exponential Backoff** 📈
**Problem:** If a call fails, retry immediately and hit limit again  
**Solution:** Retry with exponential backoff (1s → 2s → 4s)

```python
MAX_RETRIES = 3
INITIAL_BACKOFF = 1.0  # seconds, doubles each retry
```

**Flow:**
1. Try API call
2. If fails: wait 1s, retry
3. If fails: wait 2s, retry
4. If fails: wait 4s, retry
5. If all fail: log error and continue

**Impact:** Handles transient failures without crashing

---

### 3. **Strategic Turn Sampling** 🎯
**Problem:** Evaluating all 16 turns = 32+ API calls per model  
**Solution:** Sample every Nth turn (e.g., every 2nd = 50% fewer calls)

```python
SAMPLE_RATE = 2  # Evaluate turns 1, 3, 5, 7, etc. (50% reduction)
# or
SAMPLE_RATE = None  # Evaluate all turns
```

**Example with SAMPLE_RATE=2:**
- Evaluate: Turn 1, 3, 5, 7, 9, 11, 13, 15 (8 turns instead of 16)
- API calls: 32 → 16 (50% reduction)
- Execution time: ~32s → ~16s with 2s throttle

**Trade-off:** Less granular results, but captures overall patterns

---

### 4. **Async Concurrency Control** 🚀
**Problem:** Sequential calls are slow  
**Solution:** Use async/await with controlled concurrency

```python
# Current: Sequential
# Judge 1: Turn 1 → Turn 2 → Turn 3... (slow)

# Better: Limited concurrency
# Judge 1: Turn 1,2,3,4,5 (limited to N concurrent)
```

The optimized script uses async but maintains rate limiting through throttle delays.

---

### 5. **Batch Evaluations Across Time** ⏲️
**Problem:** Evaluating 3 models at once = 96 calls at once  
**Solution:** Spread evaluation across time

```bash
# Day 1: Evaluate Patient 2 Eeyore model
python evaluate_patient2_v2.1_optimized.py

# Day 2: Evaluate Patient 2 Qwen model (separate script run)
python evaluate_patient2_v2.1_optimized.py

# Day 3: Evaluate Patient 2 Llama model (separate script run)
python evaluate_patient2_v2.1_optimized.py
```

**Impact:** Spreads API quota usage across multiple days

---

## Recommended Configuration by Tier

### Free Tier (≤20 requests/min)
```python
THROTTLE_DELAY = 4.0
SAMPLE_RATE = 2  # Every 2nd turn
```
**Estimated time:** 16 turns with 2 judges = 64 seconds

### Pay-as-you-go (≤60 requests/min)
```python
THROTTLE_DELAY = 1.5
SAMPLE_RATE = None  # All turns
```
**Estimated time:** 16 turns with 2 judges = 48 seconds

### Pro Plan (higher limits)
```python
THROTTLE_DELAY = 0.5
SAMPLE_RATE = None  # All turns
```
**Estimated time:** 16 turns with 2 judges = 16 seconds

---

## Optimization Strategy Matrix

| Strategy | Speed Improvement | API Call Reduction | Complexity | Recommended |
|----------|-----------------|------------------|-----------|-----------|
| Throttle Delays | Low | 0% (prevents errors) | Low | ✅ Always |
| Exponential Backoff | Low | 0% (handles failures) | Low | ✅ Always |
| Turn Sampling (50%) | 50% | 50% | Medium | ⚠️ If time-critical |
| Async Concurrency | 30-50% | 0% | Medium | ⚠️ If infrastructure allows |
| Batch Across Time | Spread cost | 0% | Low | ✅ For long-term |
| Cache Results | 100% | 100% (on reruns) | Low | ✅ For iterations |

---

## For Patient 2 Evaluation

**Recommended approach:**
```python
# Start with conservative settings
THROTTLE_DELAY = 2.0      # 2 seconds
SAMPLE_RATE = None        # Evaluate all turns
MAX_RETRIES = 3

# If hitting limits, adjust to:
THROTTLE_DELAY = 3.0
SAMPLE_RATE = 2           # Every 2nd turn
```

---

## How to Use the Optimized Script

```bash
# Set your API key
export OPENAI_API_KEY="sk-..."

# Run with default settings (throttle 2s, all turns)
python evaluate_patient2_v2.1_optimized.py

# To sample every 2nd turn, edit:
# SAMPLE_RATE = 2  (in script)

# To increase throttle to 3 seconds, edit:
# THROTTLE_DELAY = 3.0  (in script)
```

---

## Monitoring & Debugging

The script logs all API calls:
```
2026-02-04 23:30:15 - RateLimitedCaller - DEBUG - Throttling: waiting 1.5s before Judge1 Turn 3
2026-02-04 23:30:17 - ai_judge_1_fidelity - INFO - Turn 3 evaluated
2026-02-04 23:30:19 - RateLimitedCaller - DEBUG - Throttling: waiting 1.9s before Judge2 Turn 3
```

**Look for:**
- ✅ "Throttling" messages = rate limiting working
- ✅ All turns evaluated successfully
- ❌ "All attempts failed" = API issue or key problem

---

## Cost Savings Example

For Patient 2 evaluation (3 models, 2 judges, 16 turns each):

**Without optimization:**
- 96 API calls × $0.01/call = $0.96 per full evaluation

**With 50% sampling (every 2nd turn):**
- 48 API calls × $0.01/call = $0.48 per evaluation
- **Savings: 50%**

**With caching (rerun same evaluation):**
- 0 API calls = $0.00
- **Savings: 100%**

---

## Next Steps

1. Edit `THROTTLE_DELAY` and `SAMPLE_RATE` in script
2. Run: `python evaluate_patient2_v2.1_optimized.py`
3. Monitor logs for rate limit issues
4. Adjust if needed and re-run
5. Once working, apply same settings to other patients
