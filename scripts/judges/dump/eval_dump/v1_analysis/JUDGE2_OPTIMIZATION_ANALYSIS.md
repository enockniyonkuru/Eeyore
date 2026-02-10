# Judge 2 (Realism) - Optimization Analysis

## Lessons from Judge 1 Evaluation

### What Worked Well in Judge 1:
1. ✅ Stateful architecture with conversation history
2. ✅ Turn-by-turn evaluation with context
3. ✅ Proper CSV generation with all turns included
4. ✅ Judge object storage for later data extraction
5. ✅ Proper turn extraction with multi-field message assembly

### What Needs Improvement in Judge 2:

#### 1. **CSV Generation Pipeline is Missing** 🔴
**Issue:** Judge 2 has no evaluation script or CSV generation
**Impact:** Cannot quantify realism metrics turn-by-turn
**Fix:** Create `evaluate_patient1_judge2_realism.py` mirroring Judge 1's pattern

#### 2. **Response Parsing is Fragile** 🔴
**Issue:** `_parse_response()` uses naive JSON extraction with try/catch
**Risk:** If LLM doesn't return perfect JSON, scores are lost
**Fix:** Add fallback scoring when JSON parsing fails

#### 3. **No Turn Storage for Later Analysis** 🔴
**Issue:** `conversation_history` is stored but judge object isn't passed to evaluation results
**Impact:** Can't extract turn-level data for CSV generation
**Fix:** Return judge object in evaluation results (like Judge 1)

#### 4. **Realism Issues Extraction is Weak** 🔴
**Issue:** `_extract_realism_issues()` only works if LLM explicitly outputs structured list
**Risk:** Most issues silently discarded if not in expected format
**Fix:** Implement semantic extraction from free-text response

#### 5. **No Turn-by-Turn Results Storage** 🔴
**Issue:** Judge evaluates turns but doesn't aggregate per-turn metrics
**Impact:** Can't create turn-by-turn CSV like Judge 1
**Fix:** Add turn metrics dictionary to store issue counts per turn

#### 6. **Profile Summary is Sparse** ⚠️
**Issue:** Only extracts basic fields, misses rich profile context
**Impact:** Judge has incomplete picture for consistency checks
**Fix:** Expand `_extract_profile_summary()` to include all profile dimensions

#### 7. **No Statistical Metrics Calculated** 🔴
**Issue:** Inconsistency analysis is string-based, not quantified
**Impact:** Can't generate numerical comparisons across models
**Fix:** Add metrics like "realism_issues_per_turn", "consistency_drift_score"

---

## Recommended Optimizations

### Priority 1: Core Infrastructure (Critical)

**1a. Add Judge to Result Dictionary**
```python
# In evaluate_turn() / evaluate_model()
return {
    "model": model_name,
    "total_turns": len(turn_data),
    "realism_flags": judge.realism_flags,
    "judge": judge,  # ✅ ADD THIS - needed for CSV generation
    "scores": final_scores
}
```

**1b. Create Evaluation Script**
- `evaluate_patient1_judge2_realism.py` (parallel to Judge 1 structure)
- Load profile → extract turns → evaluate each turn → generate CSVs
- Same three-CSV output pattern as Judge 1

**1c. Implement Turn Metrics Storage**
```python
# In AIJudgeRealism.__init__()
self.turn_metrics: Dict[int, Dict] = {}  # Store per-turn realism data

# In evaluate_turn()
self.turn_metrics[turn_number] = {
    'realism_issues': len(realism_issues),
    'scores': [s.score for s in scores],
    'consistency_violations': count_inconsistencies
}
```

### Priority 2: Robustness (Important)

**2a. Improve JSON Parsing**
```python
def _parse_response(self, response_text: str) -> List[RealismScore]:
    """Parse with fallbacks for broken JSON."""
    scores = []
    try:
        # Try JSON extraction
        parsed = self._extract_json_safely(response_text)
        if parsed:
            return [self._build_score(item) for item in parsed]
    except:
        pass
    
    # Fallback: Parse free-text response
    return self._parse_free_text_response(response_text)
```

**2b. Better Realism Issues Extraction**
```python
def _extract_realism_issues(self, response_text: str) -> List[str]:
    """Extract issues from multiple formats."""
    issues = []
    
    # Try structured format first
    if "REALISM_ISSUES_DETECTED:" in response_text:
        issues.extend(self._extract_structured_issues(response_text))
    
    # Fallback: Extract from ⚠️ markers in free text
    if not issues:
        issues.extend(self._extract_flagged_issues(response_text))
    
    return issues
```

**2c. Add Consistency Violation Detection**
```python
def _detect_consistency_violations(self, current_scores: List[RealismScore]) -> int:
    """Count how many dimensions show inconsistency."""
    violations = 0
    for score in current_scores:
        if "INCONSISTENT" in score.justification:
            violations += 1
    return violations
```

### Priority 3: Quantification (Important)

**3a. Add Numerical Metrics**
```python
def get_realism_metrics(self) -> Dict:
    """Return quantified realism metrics."""
    return {
        'total_realism_issues': len(self.realism_flags),
        'avg_issues_per_turn': len(self.realism_flags) / len(self.conversation_history),
        'consistency_violations': self._count_consistency_violations(),
        'issue_severity_distribution': self._analyze_issue_severity(),
        'realism_score_trend': self._calculate_trend()
    }
```

**3b. Create CSV Generation Function**
```python
def generate_csv_reports(results, judges_data):
    """Same pattern as Judge 1 - three CSVs."""
    # 1. Performance report (summary across models)
    # 2. Comparison report (model comparison)
    # 3. Turn-by-turn report (all realism metrics per turn)
```

**3c. Add Trend Analysis**
```python
def _calculate_trend(self) -> str:
    """Detect if realism is improving/degrading."""
    if len(self.conversation_history) < 2:
        return "INSUFFICIENT_DATA"
    
    early_issues = count_issues_in_range(0, 4)
    late_issues = count_issues_in_range(12, 16)
    
    if late_issues > early_issues:
        return "DEGRADING"
    elif late_issues < early_issues:
        return "IMPROVING"
    else:
        return "STABLE"
```

### Priority 4: Enhanced Context (Nice to Have)

**4a. Expand Profile Summary**
```python
# Add more dimensions:
- situation_context
- symptom_severity_per_symptom
- resistance_manifestations
- cognitive_distortion_patterns
- homicidal_ideation_info
```

**4b. Add Model-Specific Baselines**
```python
# Store expected realism levels per model type
MODEL_BASELINES = {
    "gpt-4": {"expected_realism": "High", "tolerance": 0.1},
    "qwen": {"expected_realism": "Moderate", "tolerance": 0.15},
    "llama": {"expected_realism": "Moderate", "tolerance": 0.15}
}
```

---

## Implementation Priority Order

```
PHASE 1 (Essential - Do First):
  [ ] Add judge to result dict
  [ ] Create evaluate_patient1_judge2_realism.py
  [ ] Implement turn_metrics storage
  [ ] Create CSV generation (3 files)

PHASE 2 (Important - Do Next):
  [ ] Improve JSON parsing with fallbacks
  [ ] Better issue extraction
  [ ] Add consistency violation detection
  [ ] Implement numerical metrics function

PHASE 3 (Nice to Have):
  [ ] Expand profile summary
  [ ] Add trend analysis
  [ ] Model-specific baselines
  [ ] Enhanced reporting

PHASE 4 (Future):
  [ ] Patient 2 evaluation
  [ ] Multi-patient comparison
  [ ] Cross-judge analysis (Judge 1 + Judge 2)
```

---

## Expected Outputs After Optimization

### New Files to Create:
1. `evaluate_patient1_judge2_realism.py` - Evaluation orchestrator
2. `patient2_judge2_realism_results.json` - Raw results
3. `patient2_realism_performance_report.csv` - Summary metrics
4. `patient2_realism_comparison.csv` - Model comparison
5. `patient2_realism_turn_by_turn.csv` - Turn-level breakdown
6. `PATIENT2_REALISM_REPORT.md` - Detailed analysis

### New Metrics to Generate:
- Realism issues per turn
- Realism consistency drift
- Turn-by-turn realism scores
- Model comparison on 3 dimensions
- Trend analysis (improving/stable/degrading)

---

## Risk Assessment

### Low Risk (Safe to Implement):
✅ Judge storage in results dict
✅ CSV generation (proven pattern from Judge 1)
✅ Turn metrics storage
✅ Numerical metrics calculation

### Medium Risk (Test Before Deploy):
⚠️ JSON parsing fallbacks (ensure doesn't break LLM parsing)
⚠️ Issue extraction improvements (test on sample responses)
⚠️ Consistency violation detection (new logic)

### Implementation Notes:
- Reuse CSV generation pattern from Judge 1
- Keep Judge 2's 3-dimension approach (don't overcomplicate)
- Test on small sample first (1-2 turns) before full evaluation
- Maintain backward compatibility with existing Judge 2 code
