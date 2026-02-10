# Core Judges

The production implementations of the two judges used to evaluate therapy simulations.

## Files

### `ai_judge_1_fidelity.py`
**Judge 1: Fidelity (Profile Adherence)**

Evaluates whether the simulated patient adheres to their clinical profile throughout the conversation.

**Key Features**:
- Turn-by-turn evaluation with conversation history tracking
- Contradiction detection across turns
- Hallucination detection (new symptoms not in profile)
- 5 metrics: severity alignment, SI consistency, resistance, symptom precision, cognitive distortions
- Language coherence checks

**Output**: Composite fidelity score (0.0-1.0)

**Usage**:
```python
from ai_judge_1_fidelity import AIJudgeFidelityStateful

judge = AIJudgeFidelityStateful()
score = await judge.evaluate_full_conversation(
    patient_responses=[...],
    therapist_responses=[...],
    profile={...}
)
```

### `ai_judge_2_realism.py`
**Judge 2: Realism (Conversational Quality)**

Evaluates whether the simulated patient's responses feel authentic and realistic.

**Key Features**:
- Multi-dimensional analysis (5 key dimensions)
- Language coherence detection (CRITICAL filter)
- Engagement quality metrics
- Psychological authenticity assessment
- Natural language pattern evaluation

**Output**: Composite realism score (0.0-1.0)

**Usage**:
```python
from ai_judge_2_realism import AIJudgeRealism

judge = AIJudgeRealism()
score = await judge.evaluate_full_conversation(
    patient_responses=[...],
    therapist_responses=[...],
    profile={...}
)
```

---

## Key Differences

| Feature | Judge 1 | Judge 2 |
|---------|---------|---------|
| Focus | Clinical accuracy | Authentic/natural |
| Detects contradictions | YES | NO |
| Detects hallucinations | YES | NO |
| Language issues | Secondary | PRIMARY |
| Turn-by-turn | YES | YES |

---

## Integration

Both judges are used together in evaluation scripts:
- See `../v2.5_evaluation/` for example usage
**See `../documentation/JUDGE_EXPLANATION.md` for detailed explanation.

---

## Modifications

**DO NOT modify** these files without:
1. Understanding the full evaluation framework
2. Testing changes on sample conversations
3. Validating that scores don't drift
4. Documenting the changes

These judges are critical to simulation quality assessment.
