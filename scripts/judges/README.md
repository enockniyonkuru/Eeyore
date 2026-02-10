# Eeyore Judges System - Organized Structure

This folder contains the AI Judge evaluation system for the Eeyore therapy simulation project.

## 📁 Folder Structure

```
judges/
├── core_judges/              ← Core judge implementations (Judge 1 & Judge 2)
├── v2.5_evaluation/          ← Latest evaluation scripts
├── v2.5_results/             ← v2.5 results & visualizations
├── documentation/            ← Judge explanations & guides
├── analysis_round_1_20260205/← Archived Round 1 results
├── eval_dump/                ← Old/experimental files
└── README.md                 ← This file
```

---

## 🎯 Quick Navigation

### For Evaluation
If you want to **run evaluations on new models**:
1. See [v2.5_evaluation/README.md](v2.5_evaluation/README.md)

### For Understanding the Judges
If you want to **understand the judge system**:
1. Read [documentation/JUDGE_EXPLANATION.md](documentation/JUDGE_EXPLANATION.md)

### For Judge Implementation
If you want to **modify or debug the judges**:
1. See [core_judges/README.md](core_judges/README.md)

### For Latest Results
If you want to **view v2.5 results**:
1. See [v2.5_results/README.md](v2.5_results/README.md)

### For Round 1 Archive
If you want to **review Round 1 evaluation**:
1. See [analysis_round_1_20260205/INDEX.md](analysis_round_1_20260205/INDEX.md)

---

## 📊 Current Evaluation Status

**v2.5 Complete** ✅
- Patients: 2 (Patient 1, Patient 2)
- Models: 5 (eeyore, gpt52, qwen, llama31, llama33)
- Judges: 2 (Fidelity & Realism)
- Results: All evaluated and visualized

**Key Results**:
- **Best Models**: GPT-5.2 & Llama 3.1 (0.808 average)
- **Most Consistent**: GPT-5.2 & Llama 3.1 (Δ=0.000)
- **Needs Work**: Qwen (language corruption issues)

See [v2.5_results/README.md](v2.5_results/README.md) for details.

---

## 🔧 Folder Purposes

### `core_judges/`
The production judge implementations:
- `ai_judge_1_fidelity.py` - Evaluates clinical profile adherence
- `ai_judge_2_realism.py` - Evaluates conversational realism

### `v2.5_evaluation/`
Latest evaluation pipeline:
- `evaluate_patient1_v2.5_all_models.py` - Evaluate Patient 1 across all models
- `evaluate_patient2_v2.5_all_models.py` - Evaluate Patient 2 across all models
- `analyze_v2.5_results.py` - Comprehensive analysis script
- `visualize_individual_patients.py` - Generate individual patient visualizations

### `v2.5_results/`
v2.5 evaluation outputs:
- JSON result files (raw judge scores)
- PNG visualizations (6-panel analysis, comparisons)

### `documentation/`
Judge system documentation:
- `JUDGE_EXPLANATION.md` - Comprehensive guide for understanding the judges system

### `analysis_round_1_20260205/`
Archived Round 1 results (for reference/comparison):
- Round 1 evaluation data
- Visualizations from Round 1
- Analysis reports

### `eval_dump/`
Old/experimental files (kept for reference):
- Previous evaluation attempts
- Old visualization scripts
- Obsolete analyses
- Legacy evaluation scripts

---

## 🚀 Quick Start: Running Evaluations

```bash
cd /nas/ucb/enockniyonkuru/Eeyore/scripts/judges

# Evaluate both patients with all models
python v2.5_evaluation/evaluate_patient1_v2.5_all_models.py
python v2.5_evaluation/evaluate_patient2_v2.5_all_models.py

# Analyze and visualize results
python v2.5_evaluation/analyze_v2.5_results.py
python v2.5_evaluation/visualize_individual_patients.py
```

---

## 📚 Understanding the Judges

### Judge 1: Fidelity (Profile Adherence)
**Question**: Does the patient stick to their clinical profile?

**Evaluates**:
- Depression severity alignment
- Suicidal ideation consistency
- Resistance toward support
- Symptom precision
- Cognitive distortion fidelity

**Output**: 0.0-1.0 score

### Judge 2: Realism (Conversational Quality)
**Question**: Does the patient sound authentic and realistic?

**Evaluates**:
- Communicative realism
- Psychological realism
- Conceptual realism
- Language coherence (CRITICAL)
- Engagement quality

**Output**: 0.0-1.0 score

**See [documentation/JUDGE_EXPLANATION.md](documentation/JUDGE_EXPLANATION.md) for detailed explanation.**

---

## 🔍 File Cleanup History

**2026-02-09**: Major reorganization
- Moved 20+ old/experimental files to `eval_dump/`
- Created organized subdirectories
- Cleaned up __pycache__
- Kept only production-ready and latest v2.5 files

**Before**: 35+ files in root, hard to navigate
**After**: 4 logical subdirectories, clean structure

---

## 📝 Notes for Collaborators

1. **Don't modify eval_dump/** - It's for archival only
2. **Add new evaluations to v2.5_evaluation/** - Keep them organized
3. **Save results to v2.5_results/** - Use consistent naming
4. **Update documentation** when adding new evaluation rounds
5. **Archive old rounds** to numbered folders (e.g., analysis_round_2_*)

---

## 📧 For Questions

Refer to:
- Judge behavior: See `core_judges/` implementations
- How to run evals: See `v2.5_evaluation/README.md`
- Explaining judges: See `documentation/JUDGE_EXPLANATION.md`
- Latest results: See `v2.5_results/README.md`
