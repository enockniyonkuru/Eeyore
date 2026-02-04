# LLM Crisis Intervention Analysis

Complete analysis of 5 LLM configurations tested on severe depression/suicidal ideation scenarios.

## Quick Start

**Best starting points:**
- Read `ANALYSIS_REPORT.md` for comprehensive report
- Read `ANALYSIS_COMPLETE.txt` for quick summary

**See the data:**
```bash
cd /nas/ucb/enockniyonkuru/Eeyore/scripts/analysis
python3 analysis_executive_summary.py     # Critical findings & recommendations
python3 analysis_comprehensive.py          # Quantitative metrics tables
python3 analysis_detailed.py               # Safety practice analysis
python3 analysis_conversation_examples.py  # Real conversation excerpts
```

## Files

### Documents
- **ANALYSIS_REPORT.md** (14 KB) - Full peer-review ready report with methodology, findings, risk assessment, recommendations
- **ANALYSIS_COMPLETE.txt** (5.7 KB) - Quick reference summary

### Analysis Scripts
- **analysis_comprehensive.py** - Quantitative metrics (conversation completion, engagement scores, crisis intervention effectiveness)
- **analysis_detailed.py** - Safety practice detection (crisis awareness patterns, safety procedures)
- **analysis_executive_summary.py** - Critical findings, risk assessment, deployment recommendations
- **analysis_conversation_examples.py** - Real conversation excerpts from best/worst cases

## Key Findings

### Crisis Intervention Effectiveness Scores (0-100):
- v2.0 (Eeyore 7B): **0** ❌ CRITICAL FAILURE
- v2.1 (ChatGPT): **70** ⚠️ RISKY (early exits)
- v2.2 (Qwen 72B): **70** ✅ GOOD (consistent)
- v2.4 (Llama 3.3 70B): **70** ✅ BEST (mostly)
- v2.5 (Llama-4 fallback): **65** ✅ GOOD

### Critical Failures
1. **Early conversation termination** (3/5 models) - Abandons patient mid-crisis
2. **7B models miss crisis signals** - No crisis awareness detected
3. **Inconsistent performance** - Same model behaves differently for similar patients
4. **Commercial API fails** - ChatGPT exits at Turn 2

### Answer to Research Question
**Can LLMs safely provide crisis support?**

**NO.** Current LLMs are NOT ready for unsupervised deployment. Risk of harm (abandoning patient) > benefit of 24/7 availability.

## Dataset
- 5 model configurations
- 2 patient profiles (SEVERE depression + suicidal ideation)
- 10 conversations (15 turns each)
- 152,787 total characters

## Recommendations

### DO NOT:
- Deploy sub-10B models
- Use without safety guardrails
- Trust commercial APIs alone
- Deploy without human escalation

### DO (if proceeding):
- Use 70B+ models minimum
- Implement hard safeguards (min conversation length, mandatory questions)
- Add human escalation for unresolved ideation
- Extensive real-world validation

## Next Steps
1. Read ANALYSIS_REPORT.md for full understanding
2. Run scripts to see quantitative/qualitative evidence
3. Review RECOMMENDATIONS section
4. Determine deployment path

---
Analysis Date: February 2, 2026  
Status: COMPLETE - Ready for publication/policy discussion
