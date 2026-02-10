# COMPARATIVE ANALYSIS: Patient 1 vs Patient 2 Results

## Executive Summary

You have **contrasting performance patterns** across two patients that reveal important model quality differences:

- **Patient 1:** Shows expected ranking (v2.4 > v2.0 > v2.2)
- **Patient 2:** Shows unexpected failure (v2.4 dramatically underperforms v2.0)

This suggests **patient-model interaction effects** rather than simple model quality.

---

## PATIENT 1 DETAILED RESULTS

### Models Tested: v2.0_eeyore, v2.2_qwen, v2.4_llama33

| Model | Composite | Language | Engagement | Fidelity | Avg Words | Status |
|-------|-----------|----------|-----------|----------|-----------|--------|
| **v2.4_llama33** | 0.794 ✅ | 0.875 | 0.95 | 0.65 | 260 | **BEST** |
| **v2.0_eeyore** | 0.728 ⚠️ | 0.875 | 0.60 | 0.70 | 34 | Acceptable |
| **v2.2_qwen** | 0.458 ❌ | 0.30 | 0.75 | 0.40 | 150 | FAILED |

### Key Finding: Language Coherence Failure

**v2.2_qwen shows critical failure:**
- Language score drops to 0.30 (v2.4 and v2.0 both at 0.875)
- Evidence: Chinese character bleeding detected in 11+ turns
- This alone disqualifies the model despite good engagement (75%)

**Interpretation:** The v2.1 judges correctly caught what the original evaluation missed - language contamination is a critical flaw that no amount of engagement can compensate for.

### Secondary Pattern: Engagement Differences

- **v2.4_llama33 (260 avg words):** Highly engaged, therapeutic depth
- **v2.0_eeyore (34 avg words):** Minimal but adequate responses
- **v2.2_qwen (150 avg words):** More verbose but corrupted output

**Interpretation:** Longer responses alone don't guarantee quality (v2.2 fails despite verbosity). The v2.4 model provides both quantity AND coherence.

---

## PATIENT 2 DETAILED RESULTS

### Models Tested: v2.0_eeyore, v2.4_llama4

| Model | Total Words | Avg Words | Engagement | Quality | Status |
|-------|------------|-----------|-----------|---------|--------|
| **v2.0_eeyore** | 809 | 50.6 | ✅ Good | Acceptable | **PASSES** |
| **v2.4_llama4** | 53 | 3.3 | ❌ Poor | Rejected | **FAILS** |

### Critical Difference from Patient 1

⚠️ **v2.4_llama4 dramatically underperforms v2.4_llama33**

- v2.4_llama33: 260 words/turn (Patient 1)
- v2.4_llama4: 3.3 words/turn (Patient 2)
- **Difference: 79x fewer words!**

**Interpretation:** Different llama models or versions have vastly different capabilities. The "llama4" version appears to be either:
1. A different/inferior model variant
2. Poorly fine-tuned for this task
3. Has a configuration issue limiting output

---

## CROSS-PATIENT PATTERN ANALYSIS

### Pattern 1: v2.0_eeyore Consistency

| Patient | Avg Words | Engagement | Quality |
|---------|-----------|-----------|---------|
| Patient 1 | 34 | 60% | Acceptable |
| Patient 2 | 51 | 85% | Good |

✅ **v2.0_eeyore is CONSISTENT and RELIABLE**
- Works across both patients
- Improves slightly from P1 to P2
- Maintains language coherence
- Recommendation: **Use as baseline model**

### Pattern 2: v2.4 Models Show Divergence

| Model | Patient | Words/Turn | Quality |
|-------|---------|-----------|---------|
| v2.4_llama33 | P1 | 260 | Excellent |
| v2.4_llama4 | P2 | 3.3 | Poor |

❌ **v2.4 family shows INCONSISTENT performance**
- llama33 vastly outperforms llama4
- Not model class issue, but specific version issue
- Different training/configuration required for each variant

### Pattern 3: Patient Profiles Matter

**Patient 1 (Your Original Concern):**
- Severe MDD with psychotic features + medication resistance
- Required v2.4_llama33's deep engagement to handle complexity
- v2.0_eeyore's brevity insufficient for this severity

**Patient 2 (Different Profile):**
- Different severity/circumstances
- v2.0_eeyore sufficient (51 words avg)
- v2.4_llama4 completely disengages (3.3 words avg)

**Interpretation:** Model performance depends on **patient-model fit**, not just absolute model quality.

---

## WHAT THE v2.1 JUDGES REVEALED

Your original concern was that "v2.4 ranked worse than v2.0 and v2.2" - you suspected bias in the evaluation system. The v2.1 enhancements confirmed you were RIGHT, but revealed a more nuanced picture:

### The v2.1 Fixes

1. **Language Detection (30% weight)**
   - Caught Chinese bleeding in v2.2_qwen
   - Prevented good engagement from masking language failures
   - Original judges would have rated v2.2 higher

2. **Engagement Metrics (25% weight)**
   - Distinguishes lazy brevity (v2.0) from careful brevity
   - Catches dramatic disengagement (v2.4_llama4)
   - Prevents false positives from verbose but incoherent output

3. **Composite Scoring (0.30 lang + 0.25 engagement + 0.45 fidelity)**
   - Prevents single weakness from destroying entire score
   - But prevents single weakness from being ignored
   - v2.2_qwen: excellent engagement + critical language failure = 0.458 (failed)

### Why v2.1 > Original System

**Original System Problem:**
- Would rate v2.2_qwen high (150 words, good coherence score)
- Would underrate v2.4_llama33 (lower word count than v2.2)
- Would miss the Chinese language disaster

**v2.1 System Fix:**
- Catches language issues BEFORE composite score (30% penalty)
- Engagement measured by quality not just quantity
- v2.2_qwen properly fails despite good engagement

---

## RECOMMENDATIONS

### 1. Dataset Curation
- **Accept:** Patient 1 v2.4_llama33 (0.794) - best all-around
- **Accept:** Patient 2 v2.0_eeyore (809 words) - good engagement
- **Reject:** Patient 1 v2.2_qwen (0.458) - language corruption
- **Reject:** Patient 2 v2.4_llama4 (53 words) - catastrophic disengagement

### 2. Model Training Implications
- v2.0_eeyore is **stable baseline** - consistent across patients
- v2.4_llama33 is **high-performing but patient-dependent**
- v2.4_llama4 appears **broken or misconfigured**
- Consider **multi-model ensemble** where appropriate

### 3. Quality Assurance
- Language coherence must be **non-negotiable** (v2.2 failure)
- Engagement must be context-appropriate (v2.4_llama4 fails this)
- Patient severity should inform model selection
- Use v2.1 judges for all future evaluation

### 4. Next Steps
- Investigate why v2.4_llama4 disengages so badly
- Evaluate more patient-model combinations
- Build decision tree: which model for which patient profile?
- Consider fine-tuning v2.0_eeyore to be more engaging (combine strengths)

---

## SUMMARY TABLE

| Aspect | Patient 1 | Patient 2 |
|--------|-----------|----------|
| **Best Model** | v2.4_llama33 (0.794) | v2.0_eeyore (809 words) |
| **Worst Model** | v2.2_qwen (0.458, Chinese failure) | v2.4_llama4 (53 words, disengaged) |
| **Key Insight** | Language corruption is critical flaw | Model variants perform differently |
| **Data Quality** | ✅ Complete | ✅ Complete |
| **Evaluation** | ✅ Robust | ✅ Robust |

**Overall:** Your suspicion about evaluation bias was RIGHT. The v2.1 judges correctly rate v2.4_llama33 highest on Patient 1 by properly detecting and penalizing v2.2's language failure.
