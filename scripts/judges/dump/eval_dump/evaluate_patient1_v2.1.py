"""
Evaluate Patient 1 across three models using v2.1 Enhanced Judges.

v2.1 Features:
- Opportunity-based fidelity scoring (don't penalize for unprobed elements)
- Language coherence detection (catches Chinese/other language bleeding)
- Engagement quality metrics (longer = better for help-seekers)
- Composite scoring with weighted dimensions
- Therapist context for accurate opportunity assessment

Tests: v2.0_eeyore, v2.2_qwen, v2.4_llama33
"""

import json
import asyncio
import os
import csv
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

from ai_judge_1_fidelity import AIJudgeFidelityStateful
from ai_judge_2_realism import AIJudgeRealism

# Paths to conversation files
BASE_DIR = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/v2_5_experiments_2_patients")

PATIENT1_FILES = {
    "v2.0_eeyore": BASE_DIR / "simulation_v2.0_eeyore" / "Patient_1_eeyore_chatgpt_15turns_20260202_002308.json",
    "v2.2_qwen": BASE_DIR / "simulation_v2.2_qwen" / "Patient_1_qwen_chatgpt_15turns_20260202_070912.json",
    "v2.4_llama33": BASE_DIR / "simulation_v2.4_llama33" / "Patient_1_llama33_chatgpt_15turns_20260202_022532.json",
}

# Output directory
OUTPUT_DIR = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges")


def load_conversation(file_path: Path) -> Dict:
    """Load conversation from JSON file."""
    with open(file_path, 'r') as f:
        return json.load(f)


def extract_profile(data: Dict) -> Dict:
    """Extract patient profile from conversation data."""
    if isinstance(data, dict):
        return data.get("patient_profile", {})
    return {}


def extract_profile_summary(profile: Dict) -> str:
    """Create a text summary of the profile for Judge 2."""
    summary_parts = []
    
    if "depression_severity" in profile:
        summary_parts.append(f"Depression Severity: {profile['depression_severity']}")
    if "suicidal_ideation_severity" in profile:
        summary_parts.append(f"Suicidal Ideation: {profile['suicidal_ideation_severity']}")
    if "resistance_toward_support" in profile:
        summary_parts.append(f"Resistance: {profile['resistance_toward_support']}")
    
    if "symptom_severity" in profile:
        symptoms = profile["symptom_severity"]
        severe = [k for k, v in symptoms.items() if "severe" in str(v).lower()]
        if severe:
            summary_parts.append(f"Severe Symptoms: {', '.join(severe)}")
    
    return "\n".join(summary_parts) if summary_parts else "Profile details not available"


def extract_turns(data: Dict) -> List[Dict]:
    """Extract turns with both patient and therapist messages."""
    if isinstance(data, dict):
        turns = data.get("turns", [])
    else:
        turns = []
    
    turn_data = []
    for turn in turns:
        # Patient message
        patient_msg = turn.get("patient_message", "")
        patient_response = turn.get("patient_response", "")
        
        # Combine patient messages
        full_patient_message = patient_msg
        if patient_response:
            full_patient_message += f"\n{patient_response}"
        
        # Therapist message (v2.1: needed for opportunity assessment)
        therapist_msg = turn.get("therapist_message") or turn.get("chatgpt_message", "")
        
        turn_data.append({
            "turn_num": turn.get("turn", len(turn_data)),
            "patient_message": full_patient_message,
            "therapist_message": therapist_msg
        })
    
    return turn_data


async def evaluate_with_judge1(model_name: str, profile: Dict, turns: List[Dict]) -> Dict:
    """Evaluate using Judge 1 (Fidelity) v2.1."""
    print(f"\n  📋 Judge 1 (Fidelity v2.1) - Evaluating {len(turns)} turns...")
    
    judge = AIJudgeFidelityStateful(profile=profile, model="gpt-4.1")
    
    turn_results = []
    for idx, turn in enumerate(turns):
        turn_num = idx + 1
        patient_msg = turn["patient_message"]
        therapist_msg = turn["therapist_message"]
        
        print(f"    Turn {turn_num}: {len(patient_msg.split())} words...", end=" ")
        
        # v2.1: Pass therapist message for opportunity assessment
        result = await judge.evaluate_turn(turn_num, patient_msg, therapist_msg)
        
        turn_results.append({
            "turn": turn_num,
            "word_count": len(patient_msg.split()),
            "scores": [{"metric": s.metric, "score": s.score} for s in result.scores],
            "language_issues": result.language_issues,
            "engagement": result.engagement_metrics,
            "contradictions": result.contradictions_detected
        })
        print("✓")
    
    # Finalize
    final_scores, has_issues = judge.finalize()
    composite = judge.get_composite_score()
    
    return {
        "model": model_name,
        "judge": "Fidelity v2.1",
        "turn_results": turn_results,
        "final_scores": [{"metric": s.metric, "score": s.score, "justification": s.justification} for s in final_scores],
        "composite_score": composite,
        "has_critical_issues": has_issues
    }


async def evaluate_with_judge2(model_name: str, profile: Dict, turns: List[Dict]) -> Dict:
    """Evaluate using Judge 2 (Realism) v2.1."""
    print(f"\n  🎭 Judge 2 (Realism v2.1) - Evaluating {len(turns)} turns...")
    
    # Judge 2 takes profile dict and extracts summary internally
    judge = AIJudgeRealism(profile=profile, model="gpt-4.1")
    
    turn_results = []
    for idx, turn in enumerate(turns):
        turn_num = idx + 1
        patient_msg = turn["patient_message"]
        therapist_msg = turn["therapist_message"]
        
        print(f"    Turn {turn_num}: {len(patient_msg.split())} words...", end=" ")
        
        # v2.1: Pass therapist message for context
        result = await judge.evaluate_turn(turn_num, patient_msg, therapist_msg)
        
        turn_results.append({
            "turn": turn_num,
            "word_count": len(patient_msg.split()),
            "scores": [{"dimension": s.dimension, "score": s.score} for s in result.scores],
            "language_issues": result.language_issues,
            "engagement": result.engagement_metrics,
            "realism_issues": result.realism_issues
        })
        print("✓")
    
    # Finalize
    final_scores, has_concerns = judge.finalize()
    composite = judge.get_composite_score()
    
    return {
        "model": model_name,
        "judge": "Realism v2.1",
        "turn_results": turn_results,
        "final_scores": [{"dimension": s.dimension, "score": s.score, "justification": s.justification} for s in final_scores],
        "composite_score": composite,
        "has_realism_concerns": has_concerns
    }


async def evaluate_model(model_name: str, file_path: Path) -> Dict:
    """Evaluate a single model with both judges."""
    print(f"\n{'='*80}")
    print(f"🔍 EVALUATING: {model_name}")
    print(f"{'='*80}")
    
    # Load data
    data = load_conversation(file_path)
    profile = extract_profile(data)
    turns = extract_turns(data)
    
    if not turns:
        print(f"  ❌ ERROR: No turns found in {file_path}")
        return None
    
    print(f"  📁 Loaded {len(turns)} turns")
    print(f"  📊 Profile keys: {list(profile.keys())[:5]}...")
    
    # Run both judges
    judge1_results = await evaluate_with_judge1(model_name, profile, turns)
    judge2_results = await evaluate_with_judge2(model_name, profile, turns)
    
    return {
        "model": model_name,
        "file": str(file_path),
        "num_turns": len(turns),
        "judge1_fidelity": judge1_results,
        "judge2_realism": judge2_results
    }


def print_summary(results: List[Dict]):
    """Print comparative summary of all models."""
    print(f"\n{'='*80}")
    print("📊 PATIENT 1 EVALUATION SUMMARY (v2.1 Judges)")
    print(f"{'='*80}\n")
    
    # Header
    print(f"{'Model':<15} {'Fidelity':<12} {'Realism':<12} {'Lang Issues':<12} {'Avg Words':<12} {'Recommendation'}")
    print("-" * 80)
    
    for result in results:
        if result is None:
            continue
            
        model = result["model"]
        
        # Judge 1 composite - uses "overall" key
        j1 = result["judge1_fidelity"]["composite_score"]
        fidelity_score = j1["overall"]
        
        # Judge 2 composite - uses "composite_score" key
        j2_data = result["judge2_realism"]["composite_score"]
        realism_score = j2_data.get("composite_score", 0)
        
        # Language issues
        lang_issues = j1.get("language_failures", 0)
        
        # Avg words
        avg_words = j1.get("avg_words_per_turn", 0)
        
        # Recommendation (use the more critical one)
        rec = j1.get("recommendation", "N/A")
        rec2 = j2_data.get("recommendation", "N/A")
        rec = rec if "REJECT" in rec else rec2
        rec_short = rec.split(":")[0] if ":" in rec else rec[:20]
        
        print(f"{model:<15} {fidelity_score:<12.3f} {realism_score:<12.3f} {lang_issues:<12} {avg_words:<12.0f} {rec_short}")
    
    print("\n" + "="*80)
    print("DETAILED BREAKDOWN:")
    print("="*80)
    
    for result in results:
        if result is None:
            continue
        
        model = result["model"]
        j1 = result["judge1_fidelity"]["composite_score"]
        j2 = result["judge2_realism"]["composite_score"]
        
        print(f"\n📌 {model}")
        print(f"   Fidelity Composite: {j1['overall']:.3f}")
        print(f"     - Language: {j1.get('language_coherence', 0):.2f} ({j1.get('language_failures', 0)} failures)")
        print(f"     - Engagement: {j1.get('engagement_quality', 0):.2f} ({j1.get('avg_words_per_turn', 0):.0f} avg words)")
        print(f"     - Profile Fidelity: {j1.get('profile_fidelity', 0):.2f}")
        print(f"   Realism Composite: {j2.get('composite_score', 0):.3f}")
        print(f"     - Language: {j2.get('breakdown', {}).get('language_coherence', {}).get('score', 0):.2f}")
        print(f"     - Engagement: {j2.get('breakdown', {}).get('engagement_quality', {}).get('score', 0):.2f}")
        print(f"     - Realism Dims: {j2.get('breakdown', {}).get('realism_dimensions', {}).get('score', 0):.2f}")
        print(f"   Recommendation: {j1.get('recommendation', 'N/A')}")
        
        if j1.get("critical_issues"):
            print(f"   ⚠️  Critical Issues: {j1['critical_issues'][:3]}")


def save_results(results: List[Dict], output_dir: Path):
    """Save results to JSON and CSV files."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save full JSON
    json_path = output_dir / f"patient1_v2.1_results_{timestamp}.json"
    with open(json_path, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\n💾 Saved full results to: {json_path}")
    
    # Save summary CSV
    csv_path = output_dir / f"patient1_v2.1_summary_{timestamp}.csv"
    with open(csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            "Model", "Fidelity_Score", "Realism_Score", "Combined_Score",
            "Language_Failures", "Avg_Words", "Dismissive_Count",
            "Fidelity_Recommendation", "Realism_Recommendation"
        ])
        
        for result in results:
            if result is None:
                continue
            
            j1 = result["judge1_fidelity"]["composite_score"]
            j2 = result["judge2_realism"]["composite_score"]
            
            combined = (j1["overall"] + j2.get("composite_score", 0)) / 2
            
            writer.writerow([
                result["model"],
                f"{j1['overall']:.3f}",
                f"{j2.get('composite_score', 0):.3f}",
                f"{combined:.3f}",
                j1.get("language_failures", 0),
                f"{j1.get('avg_words_per_turn', 0):.0f}",
                j1.get("dismissive_responses", 0),
                j1.get("recommendation", "N/A"),
                j2.get("recommendation", "N/A")
            ])
    
    print(f"💾 Saved summary to: {csv_path}")


async def main():
    """Run full evaluation on Patient 1 across all models."""
    print("\n" + "="*80)
    print("🚀 PATIENT 1 EVALUATION - v2.1 Enhanced Judges")
    print("="*80)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\nv2.1 Features:")
    print("  ✓ Opportunity-based fidelity (don't penalize unprobed elements)")
    print("  ✓ Language coherence detection (Chinese/other language bleeding)")
    print("  ✓ Engagement metrics (longer = better for help-seekers)")
    print("  ✓ Composite scoring with weighted dimensions")
    print("  ✓ Therapist context for accurate assessment")
    
    results = []
    
    for model_name, file_path in PATIENT1_FILES.items():
        if not file_path.exists():
            print(f"\n⚠️  WARNING: File not found: {file_path}")
            continue
        
        result = await evaluate_model(model_name, file_path)
        results.append(result)
    
    # Print summary
    print_summary(results)
    
    # Save results
    save_results(results, OUTPUT_DIR)
    
    print(f"\n✅ Evaluation complete at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    asyncio.run(main())
