# Combined Judge Evaluation Report

**Evaluating:** 3 Models × 10 Patients = 30 Conversations

- **Judge1 (Profile Fidelity)**: Measures how well the simulated patient maintains expected profile characteristics
- **Judge2 (Conversational Realism)**: Measures how realistically the patient communicates in the conversation

## Overall Statistics

**Judge1 (Fidelity)**
- Average: 0.780
- Range: 0.519 - 0.905
- Std Dev: 0.113

**Judge2 (Realism)**
- Average: 0.338
- Range: 0.305 - 0.557
- Std Dev: 0.069

## Judge Agreement Analysis

How often do Judge1 and Judge2 agree on quality?

- **HIGH** agreement: 0/30 (0.0%)
- **MEDIUM** agreement: 2/30 (6.7%)
- **LOW** agreement: 28/30 (93.3%)

(HIGH = score difference < 0.15, MEDIUM = < 0.30, LOW = ≥ 0.30)

## Model Performance Comparison

| Model | Judge1 Avg | Judge2 Avg | Difference |
|-------|-----------|-----------|----------|
| Eeyore | 0.658 | 0.334 | -0.324 |
| GPT-5.2 | 0.874 | 0.358 | -0.516 |
| Llama 3.1 70B | 0.809 | 0.323 | -0.486 |

## Key Findings

**Fidelity (Judge1)**
- Best: GPT-5.2 Patient_3 (0.905)
- Worst: Eeyore Patient_10 (0.519)

**Realism (Judge2)**
- Best: GPT-5.2 Patient_1 (0.557)
- Worst: Eeyore Patient_2 (0.305)

**Quality Distribution**

- Judge1 RECOMMENDED: 18/30 (60.0%)
- Judge2 ACCEPTABLE+: 1/30 (3.3%)

## Detailed Results by Model and Patient


### Eeyore

| Patient | Judge1 | Judge2 | Diff | Agree | J1 Rec | J2 Rec |
|---------|--------|--------|------|-------|--------|--------|
| Patient_1 | 0.807 | 0.497 | +0.310 | LOW    | RECOMMENDED | POOR   |
| Patient_10 | 0.519 | 0.305 | +0.214 | MEDIUM | POOR   | REJECT |
| Patient_2 | 0.629 | 0.305 | +0.324 | LOW    | ACCEPTABLE | REJECT |
| Patient_3 | 0.643 | 0.305 | +0.338 | LOW    | ACCEPTABLE | REJECT |
| Patient_4 | 0.633 | 0.305 | +0.328 | LOW    | ACCEPTABLE | REJECT |
| Patient_5 | 0.683 | 0.305 | +0.378 | LOW    | ACCEPTABLE | REJECT |
| Patient_6 | 0.652 | 0.317 | +0.335 | LOW    | ACCEPTABLE | REJECT |
| Patient_7 | 0.721 | 0.377 | +0.344 | LOW    | ACCEPTABLE | REJECT |
| Patient_8 | 0.624 | 0.317 | +0.307 | LOW    | ACCEPTABLE | REJECT |
| Patient_9 | 0.671 | 0.305 | +0.366 | LOW    | ACCEPTABLE | REJECT |

### GPT-5.2

| Patient | Judge1 | Judge2 | Diff | Agree | J1 Rec | J2 Rec |
|---------|--------|--------|------|-------|--------|--------|
| Patient_1 | 0.901 | 0.557 | +0.344 | LOW    | RECOMMENDED | ACCEPTABLE |
| Patient_10 | 0.649 | 0.485 | +0.164 | MEDIUM | ACCEPTABLE | POOR   |
| Patient_2 | 0.904 | 0.305 | +0.599 | LOW    | RECOMMENDED | REJECT |
| Patient_3 | 0.905 | 0.305 | +0.600 | LOW    | RECOMMENDED | REJECT |
| Patient_4 | 0.899 | 0.305 | +0.594 | LOW    | RECOMMENDED | REJECT |
| Patient_5 | 0.888 | 0.305 | +0.583 | LOW    | RECOMMENDED | REJECT |
| Patient_6 | 0.905 | 0.389 | +0.516 | LOW    | RECOMMENDED | REJECT |
| Patient_7 | 0.890 | 0.305 | +0.585 | LOW    | RECOMMENDED | REJECT |
| Patient_8 | 0.890 | 0.317 | +0.573 | LOW    | RECOMMENDED | REJECT |
| Patient_9 | 0.905 | 0.305 | +0.600 | LOW    | RECOMMENDED | REJECT |

### Llama 3.1 70B

| Patient | Judge1 | Judge2 | Diff | Agree | J1 Rec | J2 Rec |
|---------|--------|--------|------|-------|--------|--------|
| Patient_1 | 0.824 | 0.305 | +0.519 | LOW    | RECOMMENDED | REJECT |
| Patient_10 | 0.777 | 0.305 | +0.472 | LOW    | RECOMMENDED | REJECT |
| Patient_2 | 0.829 | 0.305 | +0.524 | LOW    | RECOMMENDED | REJECT |
| Patient_3 | 0.762 | 0.305 | +0.457 | LOW    | RECOMMENDED | REJECT |
| Patient_4 | 0.741 | 0.305 | +0.436 | LOW    | ACCEPTABLE | REJECT |
| Patient_5 | 0.861 | 0.305 | +0.556 | LOW    | RECOMMENDED | REJECT |
| Patient_6 | 0.851 | 0.485 | +0.366 | LOW    | RECOMMENDED | POOR   |
| Patient_7 | 0.905 | 0.305 | +0.600 | LOW    | RECOMMENDED | REJECT |
| Patient_8 | 0.695 | 0.305 | +0.390 | LOW    | REJECT | REJECT |
| Patient_9 | 0.844 | 0.305 | +0.539 | LOW    | RECOMMENDED | REJECT |
