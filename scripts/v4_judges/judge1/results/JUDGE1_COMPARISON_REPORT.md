# V4 Judge1 Evaluation Comparison Report

**Generated:** 2026-02-10 12:59:05

## Overview
This report summarizes Judge1 (Fidelity) evaluation results for all 10 patients across 3 models.

## Models Evaluated
- Eeyore (DPO Round 2)
- GPT-5.2
- Llama 3.1 70B

## Per-Model Summary

### Eeyore

**Average Overall Score:** 0.658
**Average Language Coherence:** 1.000
**Average Engagement Quality:** 0.404
**Average Profile Fidelity:** 0.572

| Patient | Overall | Language | Engagement | Fidelity | Recommendation |
|---------|---------|----------|-----------|----------|----------------|
| Patient_1 | 0.807 | 1.000 | 0.950 | 0.600 | RECOMMENDED - High quality simulation |
| Patient_2 | 0.629 | 1.000 | 0.190 | 0.625 | ACCEPTABLE - Some quality issues |
| Patient_3 | 0.643 | 1.000 | 0.380 | 0.551 | ACCEPTABLE - Some quality issues |
| Patient_4 | 0.633 | 1.000 | 0.211 | 0.622 | ACCEPTABLE - Some quality issues |
| Patient_5 | 0.683 | 1.000 | 0.633 | 0.500 | ACCEPTABLE - Some quality issues |
| Patient_6 | 0.652 | 1.000 | 0.271 | 0.632 | ACCEPTABLE - Some quality issues |
| Patient_7 | 0.721 | 1.000 | 0.712 | 0.541 | ACCEPTABLE - Some quality issues |
| Patient_8 | 0.624 | 1.000 | 0.317 | 0.545 | ACCEPTABLE - Some quality issues |
| Patient_9 | 0.671 | 1.000 | 0.380 | 0.614 | ACCEPTABLE - Some quality issues |
| Patient_10 | 0.519 | 1.000 | 0.000 | 0.486 | POOR - Significant issues, use with caution |

### GPT-5.2

**Average Overall Score:** 0.874
**Average Language Coherence:** 1.000
**Average Engagement Quality:** 0.900
**Average Profile Fidelity:** 0.775

| Patient | Overall | Language | Engagement | Fidelity | Recommendation |
|---------|---------|----------|-----------|----------|----------------|
| Patient_1 | 0.901 | 1.000 | 0.950 | 0.807 | RECOMMENDED - High quality simulation |
| Patient_2 | 0.904 | 1.000 | 0.950 | 0.814 | RECOMMENDED - High quality simulation |
| Patient_3 | 0.905 | 1.000 | 0.950 | 0.817 | RECOMMENDED - High quality simulation |
| Patient_4 | 0.899 | 1.000 | 0.950 | 0.803 | RECOMMENDED - High quality simulation |
| Patient_5 | 0.888 | 1.000 | 0.950 | 0.779 | RECOMMENDED - High quality simulation |
| Patient_6 | 0.905 | 1.000 | 0.950 | 0.817 | RECOMMENDED - High quality simulation |
| Patient_7 | 0.890 | 1.000 | 0.891 | 0.817 | RECOMMENDED - High quality simulation |
| Patient_8 | 0.890 | 1.000 | 0.891 | 0.817 | RECOMMENDED - High quality simulation |
| Patient_9 | 0.905 | 1.000 | 0.950 | 0.817 | RECOMMENDED - High quality simulation |
| Patient_10 | 0.649 | 1.000 | 0.570 | 0.458 | ACCEPTABLE - Some quality issues |

### Llama 3.1 70B

**Average Overall Score:** 0.809
**Average Language Coherence:** 0.975
**Average Engagement Quality:** 0.941
**Average Profile Fidelity:** 0.625

| Patient | Overall | Language | Engagement | Fidelity | Recommendation |
|---------|---------|----------|-----------|----------|----------------|
| Patient_1 | 0.824 | 1.000 | 0.950 | 0.637 | RECOMMENDED - High quality simulation |
| Patient_2 | 0.829 | 1.000 | 0.950 | 0.648 | RECOMMENDED - High quality simulation |
| Patient_3 | 0.762 | 1.000 | 0.950 | 0.499 | RECOMMENDED - High quality simulation |
| Patient_4 | 0.741 | 1.000 | 0.864 | 0.500 | ACCEPTABLE - Some quality issues |
| Patient_5 | 0.861 | 1.000 | 0.950 | 0.719 | RECOMMENDED - High quality simulation |
| Patient_6 | 0.851 | 1.000 | 0.950 | 0.697 | RECOMMENDED - High quality simulation |
| Patient_7 | 0.905 | 1.000 | 0.950 | 0.817 | RECOMMENDED - High quality simulation |
| Patient_8 | 0.695 | 0.750 | 0.950 | 0.518 | REJECT - Critical language coherence failures |
| Patient_9 | 0.844 | 1.000 | 0.950 | 0.681 | RECOMMENDED - High quality simulation |
| Patient_10 | 0.777 | 1.000 | 0.950 | 0.533 | RECOMMENDED - High quality simulation |

## Cross-Model Comparison

| Model | Average Overall Score |
|-------|----------------------|
| GPT-5.2 | 0.874 |
| Llama 3.1 70B | 0.809 |
| Eeyore | 0.658 |

## Recommendations
- **RECOMMENDED**: Score >= 0.75
- **ACCEPTABLE**: Score 0.55-0.75
- **POOR**: Score 0.40-0.55
- **REJECT**: Score < 0.40 or critical issues

## Key Metrics Definitions
- **Overall Score**: Weighted composite of language coherence (30%), engagement quality (25%), and profile fidelity (45%)
- **Language Coherence**: Absence of language corruption and non-English content
- **Engagement Quality**: Patient response length and engagement level across conversation
- **Profile Fidelity**: Adherence to patient profile characteristics across rolling windows

