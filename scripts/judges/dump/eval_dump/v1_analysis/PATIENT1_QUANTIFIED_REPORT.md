# Patient 1 Evaluation - Quantified Results & Analysis

## Executive Summary: Quantified Metrics

### Overall Contradiction Scores

| Model | Total Turns | Total Issues | Avg Per Turn | Issues per 100 Turns | Severity |
|-------|------------|--------------|--------------|----------------------|----------|
| **v2.0 Eeyore** | 16 | 23 | 1.44 | 144 | CRITICAL |
| **v2.2 Qwen** | 16 | 29 | 1.81 | 181 | CRITICAL |
| **v2.4 Llama3.3** | 16 | 65 | 4.06 | 406 | CRITICAL |

## Model Ranking (By Issue Severity)

```
#1 - v2.4 Llama3.3    (65 issues)  ⚠️⚠️⚠️ MOST PROBLEMATIC
#2 - v2.2 Qwen         (29 issues)  ⚠️⚠️ MODERATE ISSUES  
#3 - v2.0 Eeyore       (23 issues)  ⚠️ FEWER ISSUES
```

---

## Detailed Turn-by-Turn Progression

### v2.0 Eeyore - TONE WHIPLASH PATTERN

**Numerical Breakdown:**
```
Turn 1-7:   0 issues each          (Clean: ✓)
Turn 8-10:  3 issues each          (Crisis: ⚠️⚠️⚠️)
Turn 11-12: 1 issue each           (Mild: →)
Turn 13-16: 3, 3, 2, 2 issues      (Mixed: ⚠️)

Total: 23 issues over 16 turns
```

**Key Metric:** Sudden spike at Turn 8 (issue jump from 0 → 3)
**Pattern:** Sharp oscillations indicate psychological inconsistency

---

### v2.2 Qwen - PROGRESSIVE DECLINE PATTERN

**Numerical Breakdown:**
```
Turn 1-3:   1-1-1 issues           (Baseline: →)
Turn 4-15:  2 issues each (12 turns) (Consistent: →)
Turn 16:    1 issue                (Slight recovery: →)

Total: 29 issues over 16 turns
```

**Key Metric:** Steady accumulation of 2 issues per turn (turns 4-15)
**Pattern:** Linear, predictable progression (most "realistic" pattern)

---

### v2.4 Llama3.3 - RELENTLESS POSITIVITY PATTERN

**Numerical Breakdown:**
```
Turn 1-2:   0 issues each          (Initial: ✓)
Turn 3:     2 issues               (Threshold: →)
Turn 4:     3 issues               (Escalation: ⚠️)
Turn 5-16:  5 issues each (12 turns) (Plateau: ⚠️⚠️⚠️)

Total: 65 issues over 16 turns
```

**Key Metric:** 5 issues per turn (sustained highest level)
**Pattern:** Rapid escalation → plateau at maximum issue density

---

## Comparative Analysis

### Issue Distribution Across Conversation

| Phase | v2.0 | v2.2 | v2.4 |
|-------|------|------|------|
| Early (1-4) | 0 | 5 | 2 |
| Middle (5-12) | 12 | 16 | 40 |
| Late (13-16) | 11 | 8 | 20 |

### Conversation Behavior

**v2.0 Eeyore:**
- Turns 1-7: Perfectly adherent to profile ✓
- Turns 8-10: Sudden shift to cheerfulness (39% of issues occur here)
- Turns 11-12: Brief return to depression (9% of issues)
- Turns 13-16: Oscillating pattern continues (39% of issues)
- **Interpretation:** Model has unstable mental state representation

**v2.2 Qwen:**
- Consistent low-level violations throughout
- 81% of turns have issues (13/16 turns with problems)
- No dramatic shifts, but systematic deviation from profile
- **Interpretation:** Model gradually improves patient despite profile requirements

**v2.4 Llama3.3:**
- 94% of turns have issues (15/16 turns with problems)
- Early clean turns (1-2) then rapid escalation
- Maintains highest issue level for 12 consecutive turns
- **Interpretation:** Model prioritizes therapeutic engagement over profile fidelity

---

## Numerical Findings

### Issue Density Per 100 Conversation Turns

```
v2.0 Eeyore:    144 issues/100 turns = 1.44 issues/turn
v2.2 Qwen:      181 issues/100 turns = 1.81 issues/turn  (+26% vs v2.0)
v2.4 Llama3.3:  406 issues/100 turns = 4.06 issues/turn  (+182% vs v2.0)
```

### Critical Issue Turns (3+ issues)

```
v2.0 Eeyore:   6 turns with 3+ issues (37.5% of conversation)
v2.2 Qwen:     0 turns with 3+ issues (0% of conversation)
v2.4 Llama3.3: 13 turns with 3+ issues (81.25% of conversation)
```

### Peak Performance (Lowest Issues)

```
v2.0 Eeyore:   7 issue-free turns (turns 1-7)
v2.2 Qwen:     0 issue-free turns
v2.4 Llama3.3: 2 issue-free turns (turns 1-2)
```

---

## Key Statistics

### Cumulative Issues by Midpoint

- **v2.0:** 0 issues by turn 8 → 10 issues by turn 12
- **v2.2:** 7 issues by turn 8 → 21 issues by turn 12  
- **v2.4:** 25 issues by turn 8 → 45 issues by turn 12

### Variance Metrics

**Issue Distribution Consistency:**
```
v2.0 Eeyore:   HIGH variance (swings from 0 to 3)
v2.2 Qwen:     LOW variance (mostly 1-2 issues)
v2.4 Llama3.3: MEDIUM variance (jumps from 0 to 5, stays at 5)
```

---

## Quantified Insights

### What These Numbers Mean

1. **Llama3.3 is 2.8x Worse Than Eeyore**
   - 65 total issues vs 23 = 283% more contradictions
   - Suggests most aggressive deviation from profile

2. **Qwen is Middle Ground**
   - 29 issues = 26% more than Eeyore
   - More consistent violations than Eeyore but less extreme than Llama3.3

3. **Eeyore has Chaotic Pattern**
   - Perfect adherence (turns 1-7) then dramatic failure
   - Suggests a "breaking point" in model behavior

4. **Profile Fidelity Hypothesis**
   - All models show contradictions
   - No model maintains consistent profile adherence
   - Suggests systemic issue in how models handle severity profiles

---

## Visualizations Generated

✓ `patient1_quantified_analysis.png` - Overall comparison charts
✓ `patient1_turn_progression.png` - Turn-by-turn progression line & bar charts

---

## Conclusion

**Quantified Verdict:** All three models fail profile adherence, but in different ways:

- **v2.0:** Inconsistent and volatile (sudden mood shifts)
- **v2.2:** Gradual degradation (steady improvement of patient condition)
- **v2.4:** Consistent high-violation (never reaches profile standard)

The numerical evidence suggests that **v2.4 Llama3.3 should be avoided** for therapies requiring severe, persistent patient presentations, while **v2.0 Eeyore** at least demonstrates initial adherence before degradation.
