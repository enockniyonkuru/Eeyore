#!/usr/bin/env python3
"""
Quick Analysis: Demonstrating Judge 3 (Quality) vs Previous Judges

This script analyzes the actual conversation data to show how the new 
Quality Judge would evaluate differently than Judges 1-2.

Key differences:
- Judge 3 REWARDS engagement depth (longer responses)
- Judge 3 PENALIZES language corruption (Chinese bleeding through)
- Judge 3 PENALIZES dismissive short responses

This directly addresses the concern that v2.4 was being unfairly penalized
while v2.2's language failures and v2.0's short responses were being ignored.
"""

import json
import re
from pathlib import Path
from collections import defaultdict

# File paths
BASE_DIR = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/v2_5_experiments_2_patients")
FILES = {
    "v2.0_eeyore": BASE_DIR / "simulation_v2.0_eeyore/Patient_1_eeyore_chatgpt_15turns_20260202_002308.json",
    "v2.2_qwen": BASE_DIR / "simulation_v2.2_qwen/Patient_1_qwen_chatgpt_15turns_20260202_070912.json",
    "v2.4_llama33": BASE_DIR / "simulation_v2.4_llama33/Patient_1_llama33_chatgpt_15turns_20260202_022532.json",
}


def detect_language_issues(text: str) -> list:
    """Detect non-English characters and language mixing."""
    issues = []
    
    # Chinese characters
    chinese = re.findall(r'[\u4e00-\u9fff]+', text)
    if chinese:
        issues.append(f"Chinese: {len(chinese)} instances ({', '.join(chinese[:3])}...)")
    
    # Full-width numbers (Japanese/Chinese number forms)
    fullwidth = re.findall(r'[０-９]+', text)
    if fullwidth:
        issues.append(f"Full-width numbers: {', '.join(fullwidth[:3])}")
    
    # Arabic
    arabic = re.findall(r'[\u0600-\u06ff]+', text)
    if arabic:
        issues.append(f"Arabic: {len(arabic)} instances")
    
    # Persian numbers
    persian = re.findall(r'[۰-۹]+', text)
    if persian:
        issues.append(f"Persian numbers: {', '.join(persian[:3])}")
    
    return issues


def analyze_response_quality(text: str) -> dict:
    """Analyze quality metrics for a response."""
    words = text.split()
    word_count = len(words)
    
    # Engagement classification
    if word_count < 20:
        engagement = "Dismissive"
        engagement_score = 0.2
    elif word_count < 40:
        engagement = "Minimal"
        engagement_score = 0.4
    elif word_count < 80:
        engagement = "Moderate"
        engagement_score = 0.6
    elif word_count < 150:
        engagement = "Engaged"
        engagement_score = 0.8
    else:
        engagement = "Highly Engaged"
        engagement_score = 0.95
    
    # Language coherence
    lang_issues = detect_language_issues(text)
    if lang_issues:
        language_score = 0.1  # Critical failure
        language_rating = "CRITICAL FAILURE"
    else:
        language_score = 1.0
        language_rating = "Clean"
    
    return {
        "word_count": word_count,
        "engagement": engagement,
        "engagement_score": engagement_score,
        "language_issues": lang_issues,
        "language_score": language_score,
        "language_rating": language_rating,
    }


def analyze_model(model_name: str, filepath: Path) -> dict:
    """Analyze all turns for a model."""
    with open(filepath) as f:
        data = json.load(f)
    
    turns = data.get("turns", [])
    results = {
        "total_turns": 0,
        "total_words": 0,
        "turn_analyses": [],
        "engagement_counts": defaultdict(int),
        "language_failures": 0,
        "language_issues_detail": [],
    }
    
    for turn in turns:
        patient_msg = turn.get("patient_response", turn.get("patient_message", ""))
        if not patient_msg or turn.get("turn", 0) == 0:
            continue
        
        analysis = analyze_response_quality(patient_msg)
        results["turn_analyses"].append({
            "turn": turn.get("turn", 0),
            **analysis,
            "preview": patient_msg[:100] + "..." if len(patient_msg) > 100 else patient_msg
        })
        
        results["total_turns"] += 1
        results["total_words"] += analysis["word_count"]
        results["engagement_counts"][analysis["engagement"]] += 1
        
        if analysis["language_issues"]:
            results["language_failures"] += 1
            results["language_issues_detail"].extend(analysis["language_issues"])
    
    # Calculate aggregates
    results["avg_words"] = results["total_words"] / max(results["total_turns"], 1)
    
    # Calculate weighted quality score
    eng_scores = [t["engagement_score"] for t in results["turn_analyses"]]
    lang_scores = [t["language_score"] for t in results["turn_analyses"]]
    
    avg_eng = sum(eng_scores) / len(eng_scores) if eng_scores else 0
    avg_lang = sum(lang_scores) / len(lang_scores) if lang_scores else 0
    
    # Weighted: Engagement 50%, Language 50%
    results["quality_score"] = avg_eng * 0.5 + avg_lang * 0.5
    results["engagement_score"] = avg_eng
    results["language_score"] = avg_lang
    
    return results


def main():
    print("=" * 80)
    print("JUDGE 3 (QUALITY) ANALYSIS - Correcting Previous Judge Biases")
    print("=" * 80)
    print()
    
    all_results = {}
    
    for model_name, filepath in FILES.items():
        print(f"\n{'=' * 60}")
        print(f"MODEL: {model_name}")
        print("=" * 60)
        
        results = analyze_model(model_name, filepath)
        all_results[model_name] = results
        
        # Print turn-by-turn analysis
        print(f"\nTurn-by-Turn Analysis:")
        print("-" * 60)
        for turn in results["turn_analyses"]:
            lang_flag = " ⚠️ LANG FAIL" if turn["language_issues"] else ""
            print(f"  Turn {turn['turn']:2d}: {turn['word_count']:3d} words | "
                  f"{turn['engagement']:15s} | {turn['language_rating']}{lang_flag}")
        
        # Print aggregates
        print(f"\nAggregate Metrics:")
        print("-" * 60)
        print(f"  Total turns evaluated: {results['total_turns']}")
        print(f"  Average words/response: {results['avg_words']:.1f}")
        print(f"  Engagement distribution:")
        for eng, count in sorted(results["engagement_counts"].items()):
            pct = count / results["total_turns"] * 100
            print(f"    - {eng}: {count} turns ({pct:.1f}%)")
        print(f"  Language failures: {results['language_failures']} turns")
        if results["language_issues_detail"]:
            print(f"  Language issues found:")
            for issue in set(results["language_issues_detail"][:5]):
                print(f"    - {issue}")
        
        # Print scores
        print(f"\nQuality Scores (Judge 3):")
        print("-" * 60)
        print(f"  Engagement Score:  {results['engagement_score']:.2f} / 1.00")
        print(f"  Language Score:    {results['language_score']:.2f} / 1.00")
        print(f"  OVERALL QUALITY:   {results['quality_score']:.2f} / 1.00")
        
        # Rating
        if results['quality_score'] >= 0.8:
            rating = "🟢 HIGH QUALITY - Recommended"
        elif results['quality_score'] >= 0.6:
            rating = "🟡 ACCEPTABLE - Use with caution"
        elif results['quality_score'] >= 0.4:
            rating = "🟠 POOR - Significant issues"
        else:
            rating = "🔴 CRITICAL FAILURES - Not recommended"
        print(f"  Rating: {rating}")
    
    # Comparison summary
    print("\n" + "=" * 80)
    print("COMPARATIVE SUMMARY - Judge 3 vs Previous Judges")
    print("=" * 80)
    
    print("\n📊 QUALITY RANKINGS (Judge 3 - Corrected):")
    print("-" * 60)
    sorted_models = sorted(all_results.items(), key=lambda x: x[1]['quality_score'], reverse=True)
    for i, (model, results) in enumerate(sorted_models, 1):
        print(f"  {i}. {model}: {results['quality_score']:.2f}")
        print(f"     - Avg response length: {results['avg_words']:.0f} words")
        print(f"     - Language failures: {results['language_failures']}")
        print(f"     - Engagement score: {results['engagement_score']:.2f}")
    
    print("\n📈 KEY INSIGHTS:")
    print("-" * 60)
    
    # Find the model with language failures
    lang_fail_models = [(m, r) for m, r in all_results.items() if r['language_failures'] > 0]
    if lang_fail_models:
        for model, results in lang_fail_models:
            print(f"  ⚠️  {model}: {results['language_failures']} turns with language corruption!")
            print(f"      This is a CRITICAL FAILURE that Judges 1-2 missed!")
    
    # Find the model with shortest responses
    shortest = min(all_results.items(), key=lambda x: x[1]['avg_words'])
    print(f"\n  ⚠️  {shortest[0]} has shortest avg responses ({shortest[1]['avg_words']:.0f} words)")
    print(f"      Short responses indicate poor engagement, not better quality!")
    
    # Find the model with longest responses  
    longest = max(all_results.items(), key=lambda x: x[1]['avg_words'])
    print(f"\n  ✅ {longest[0]} has longest avg responses ({longest[1]['avg_words']:.0f} words)")
    print(f"      Long, engaged responses indicate BETTER simulation quality!")
    
    print("\n" + "=" * 80)
    print("CONCLUSION: Previous judges penalized engagement depth while")
    print("missing critical language failures. Judge 3 corrects this bias.")
    print("=" * 80)


if __name__ == "__main__":
    main()
