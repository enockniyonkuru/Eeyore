# AI Judge Agents

This folder contains two AI judge agents for evaluating simulated patient conversations based on the guidelines in `ai_judge_guidelines.md`.

## Files

- **`ai_judge_fidelity.py`** - Judge 1: Evaluates profile adherence (Fidelity)
- **`ai_judge_realism.py`** - Judge 2: Evaluates conversational realism (Realism)
- **`unified_evaluator.py`** - Combined evaluation pipeline using both judges
- **`ai_judge_guidelines.md`** - Complete evaluation framework and rubrics

## Quick Start

### Basic Usage

```python
from ai_judge_fidelity import AIJudgeFidelity
from ai_judge_realism import AIJudgeRealism
import json

# Load profile and transcript
with open("patient_profile.json") as f:
    profile = json.load(f)

transcript = [
    {"role": "therapist", "content": "How have you been feeling?"},
    {"role": "patient", "content": "Not great, honestly..."},
]

# Judge 1: Fidelity
fidelity_judge = AIJudgeFidelity(model="gpt-4.1")
fidelity_scores, critical_failure = fidelity_judge.evaluate(profile, transcript)

for score in fidelity_scores:
    print(f"{score.metric}: {score.score}")
    print(f"  Evidence: {score.evidence}\n")

# Judge 2: Realism
realism_judge = AIJudgeRealism(model="gpt-4.1")
realism_scores = realism_judge.evaluate(profile, transcript)

for score in realism_scores:
    print(f"{score.dimension}: {score.score}")
    print(f"  Justification: {score.justification}\n")
```

### Using the Unified Evaluator

```python
from unified_evaluator import UnifiedAIJudgeEvaluator, format_evaluation_report

# Create evaluator with configurable models
evaluator = UnifiedAIJudgeEvaluator(
    fidelity_model="gpt-4.1",
    realism_model="gpt-4.1"
)

# Evaluate a single conversation
result = evaluator.evaluate(profile, transcript, conversation_id="patient_1_001")

# Print formatted report
print(format_evaluation_report(result))

# Save results to JSON
from unified_evaluator import save_evaluation_results
save_evaluation_results([result], "evaluation_results.json")
```

### Changing Models

You can easily swap out the base model:

```python
# Option 1: During initialization
judge = AIJudgeFidelity(model="gpt-4-turbo")
realism = AIJudgeRealism(model="gpt-4o")

# Option 2: After initialization
judge.set_model("gpt-4-turbo")
evaluator.set_models(fidelity_model="gpt-4-turbo", realism_model="gpt-4o")
```

## Evaluation Metrics

### AI Judge 1 - Fidelity (5 Metrics)
Evaluates strict adherence to the patient profile:
1. **Depression Severity Alignment** - Does tone match profile severity?
2. **Suicidal Ideation Consistency** - Does risk level match profile?
3. **Resistance Fidelity** - Does patient react to help as defined?
4. **Symptom Precision** - Mentions correct symptoms, no hallucinations?
5. **Cognitive Distortion Fidelity** - Exhibits specific logic errors?

**Output:** Low/Medium/High score for each metric + critical failure flag

### AI Judge 2 - Realism (3 Dimensions)
Evaluates conversational authenticity:
1. **Communicative Realism** - Natural language patterns vs. AI-like speech
2. **Psychological Realism** - Emotional inertia and authentic expression
3. **Conceptual Realism** - Narrative consistency and logical coherence

**Output:** Low/Moderate/High score for each dimension

## Data Format

### Patient Profile (JSON)
```json
{
  "name": "John",
  "age": 35,
  "gender": "male",
  "occupation": "Software Engineer",
  "marital_status": "Single",
  "situation_of_the_client": "Recently laid off",
  "counseling_history": "Never had counseling",
  "resistance_toward_support": "High",
  "depression_severity": "Severe",
  "suicidal_ideation_severity": "Mild",
  "symptom_severity": {
    "Insomnia": "Severe",
    "Loss of Interest": "Severe",
    "Fatigue": "Moderate",
    "Guilt": "Mild"
  },
  "cognition_distortion_exhibition": {
    "Catastrophizing": "Yes",
    "Personalization": "Yes",
    "All-or-Nothing": "No"
  }
}
```

### Transcript Format
```json
[
  {"role": "therapist", "content": "How are you feeling today?"},
  {"role": "patient", "content": "I don't know... everything feels hopeless."},
  {"role": "therapist", "content": "Can you tell me more about that?"},
  {"role": "patient", "content": "..."}
]
```

## Configuration

### Environment Variables
- `OPENAI_API_KEY` - Your OpenAI API key (if not provided in code)

### Supported Models
Any OpenAI model that supports the chat completions API:
- `gpt-4.1` (primary, default)
- `gpt-4-turbo`
- `gpt-4o`
- `gpt-4-32k`
- etc.

## Async Support

All judges support async/await:

```python
import asyncio

async def main():
    judge = AIJudgeFidelity(model="gpt-4.1")
    scores, critical = await judge.evaluate_async(profile, transcript)
    print(f"Fidelity scores: {len(scores)}")

asyncio.run(main())
```

## Batch Evaluation

Evaluate multiple conversations in parallel:

```python
from unified_evaluator import UnifiedAIJudgeEvaluator

evaluator = UnifiedAIJudgeEvaluator()

# Prepare list of (profile, transcript, id) tuples
evaluations = [
    (profile1, transcript1, "conv_001"),
    (profile2, transcript2, "conv_002"),
    (profile3, transcript3, "conv_003"),
]

# Evaluate all in parallel
results = evaluator.evaluate_batch(evaluations)
print(f"Evaluated {len(results)} conversations")
```

## Output Examples

### Fidelity Score
```
Depression Severity Alignment
  Score: High
  Justification: The patient consistently expresses severe hopelessness and inability to function
  Evidence: "I can't get out of bed. Nothing matters anymore."
```

### Realism Score
```
Psychological Realism
  Score: Moderate
  Justification: Patient shows some emotional inertia but responds too quickly to suggestions
  Evidence: Distress persists across turns, but accepts advice after single reassurance
```

## References

- **Fidelity Judge:** Adapted from Eeyore "Interviewer Agent" framework
- **Realism Judge:** Inspired by:
  - Simulation Realism Scale (SRS) - Batmaz et al., 2025
  - Standardized Patient Performance Rating Scale (SPPRS) - Gonullu et al., 2023
  - Eeyore authenticity criteria - Liu et al., 2025

See `ai_judge_guidelines.md` for complete theoretical basis and evaluation rubrics.
