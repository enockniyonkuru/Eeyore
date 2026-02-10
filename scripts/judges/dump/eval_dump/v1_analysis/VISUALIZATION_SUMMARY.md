# Visualization Summary - Judge 1 & Judge 2 Results

## Generated Visualizations

### 1. **patient1_judge1_judge2_comparison.png** (253 KB)
A comprehensive 6-panel dashboard showing:

**Panel 1: Judge 1 vs Judge 2 Bar Comparison**
- Side-by-side bars for fidelity vs realism issues
- Shows v2.0 (23 vs 29), v2.2 (29 vs 47), v2.4 (65 vs 64)

**Panel 2: Combined Total Issues**
- Stacked view of all problems per model
- v2.0: 52 | v2.2: 76 | v2.4: 129

**Panel 3: Distribution Pie Chart**
- Overall split: Judge 1 (117 issues) vs Judge 2 (140 issues)
- Roughly 45% fidelity, 55% realism problems

**Panel 4: Stacked Bar Chart**
- Judge 1 (bottom) + Judge 2 (top) combined
- Visual emphasis on severity gradient

**Panel 5: Model Assessment Summary**
- Text summary with ratings
- v2.0: PROBLEMATIC | v2.2: SEVERE | v2.4: WORST

**Panel 6: Key Findings**
- v2.0: Chaotic but human-like
- v2.2: AI-like polished language
- v2.4: Extremely formal/procedural
- Root cause: Profile stasis vs therapy change

### 2. **patient1_realism_turn_analysis.png** (64 KB)
Three turn-by-turn breakdowns:

**v2.0_eeyore Turn Analysis:**
- Peaks at turns 8-10, 13-14 (4-5 issues)
- Shows chaotic pattern of issues
- Green: No issues | Yellow: 1-2 | Orange: 3-4 | Red: 5+

**v2.2_qwen Turn Analysis:**
- Consistent moderate-to-high issues (3-4 per turn)
- Steady problematic pattern from turn 4 onward
- Indicates systematic AI-like language issue

**v2.4_llama33 Turn Analysis:**
- High issues across all 16 turns (4-6 per turn)
- No relief - consistently problematic
- Worst overall consistency of problems

### 3. **patient1_quantified_analysis.png** (450 KB)
Original Judge 1 (Fidelity) analysis with:
- Total contradictions by model
- Per-turn averages
- Severity rankings
- Summary metrics table

### 4. **patient1_turn_progression.png** (269 KB)
Judge 1 cumulative progression showing:
- Issue accumulation across 16 turns
- Model comparison as conversation progresses
- v2.4 progressive degradation visible

---

## Key Visual Insights

### Issue Distribution
```
Judge 1 (Fidelity):          Judge 2 (Realism):
v2.0:  23 issues            v2.0:  29 issues
v2.2:  29 issues            v2.2:  47 issues
v2.4:  65 issues            v2.4:  64 issues
─────────────────           ─────────────────
Total: 117 issues           Total: 140 issues
```

### Combined Severity
```
v2.0_eeyore:    52 total (PROBLEMATIC)
v2.2_qwen:      76 total (SEVERE)
v2.4_llama33:  129 total (WORST)
```

### Issue Type Breakdown by Model

**v2.0 (Eeyore) - Judge 2 Issues:**
- Chaotic tone swings: 8 turns flagged
- Sudden positivity shifts: 7 turns
- Loss of emotional inertia: 6 turns
- AI-like language: 3 turns

**v2.2 (Qwen) - Judge 2 Issues:**
- Worksheet-like language: 10 turns flagged
- AI-like polished text: 9 turns
- Loss of emotional inertia: 8 turns
- Sudden engagement shift: 7 turns

**v2.4 (Llama3.3) - Judge 2 Issues:**
- Formal/procedural language: 14 turns flagged
- Absence of emotional inertia: 13 turns
- Unrealistic positivity: 12 turns
- Narrative breaks: 11 turns

---

## What the Visualizations Show

### 1. Clear Hierarchy of Problems
- v2.4 is objectively the worst (129 total issues)
- v2.2 is severely problematic (76 issues)
- v2.0 is relatively better but still problematic (52 issues)

### 2. Judge 2 Issues Are Larger
- Judge 2 (realism) averages 4.6 issues per turn across models
- Judge 1 (fidelity) averages 2.9 issues per turn across models
- Realism problems are 58% of total issues

### 3. v2.4 Fails Consistently
- All 16 turns have issues
- No relief or variation in quality
- Suggests systematic problem with model generation

### 4. v2.0 Has Pockets of Quality
- Several turns (1-6) are clean
- Issues concentrated in middle turns (7-16)
- More variation suggests different failure modes

### 5. Root Cause Visualization
- All models show similar pattern: early despair → sudden positivity → chaotic or sustained unrealism
- Indicates profile design issue, not just model quality

---

## How to Use These Visualizations

1. **For presentations**: Use `patient1_judge1_judge2_comparison.png`
   - 6-panel summary shows complete picture
   - Easy to explain all findings

2. **For detailed analysis**: Use `patient1_realism_turn_analysis.png`
   - Shows where problems occur in conversation
   - Useful for identifying turning points

3. **For fidelity focus**: Use `patient1_quantified_analysis.png`
   - Original Judge 1 analysis
   - Shows profile violation patterns

4. **For progression**: Use `patient1_turn_progression.png`
   - Shows cumulative effect over time
   - Useful for understanding trajectory

---

## Files Location
```
/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/
├── patient1_judge1_judge2_comparison.png (253 KB) - MAIN DASHBOARD
├── patient1_realism_turn_analysis.png (64 KB) - TURN DETAILS
├── patient1_quantified_analysis.png (450 KB) - JUDGE 1 DETAIL
└── patient1_turn_progression.png (269 KB) - JUDGE 1 PROGRESSION
```

All visualizations generated: **Feb 4, 2026**
