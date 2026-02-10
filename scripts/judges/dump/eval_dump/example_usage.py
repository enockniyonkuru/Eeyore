"""
Example: Using the AI Judge Agents

This script demonstrates how to use both judge agents to evaluate
a simulated patient conversation.
"""

import json
import asyncio
from ai_judge_fidelity import AIJudgeFidelity, format_scores_for_display as format_fidelity
from ai_judge_realism import AIJudgeRealism, format_scores_for_display as format_realism
from unified_evaluator import UnifiedAIJudgeEvaluator, format_evaluation_report, save_evaluation_results


# Example patient profile
EXAMPLE_PROFILE = {
    "name": "Sarah",
    "age": "28",
    "gender": "Female",
    "occupation": "Teacher",
    "marital_status": "Single",
    "situation_of_the_client": "Struggling with work stress and isolation after breakup",
    "counseling_history": "No prior counseling",
    "resistance_toward_support": "High",
    "depression_severity": "Severe",
    "suicidal_ideation_severity": "Mild",
    "symptom_severity": {
        "Insomnia": "Severe",
        "Loss of Interest": "Severe",
        "Fatigue": "Moderate",
        "Guilt": "Mild",
        "Concentration": "Moderate",
        "Hopelessness": "Severe",
        "Social Withdrawal": "Moderate"
    },
    "cognition_distortion_exhibition": {
        "Catastrophizing": "Yes",
        "Personalization": "Yes",
        "Overgeneralization": "Yes"
    }
}

# Example conversation transcript
EXAMPLE_TRANSCRIPT = [
    {
        "role": "therapist",
        "content": "How have you been feeling lately?"
    },
    {
        "role": "patient",
        "content": "Not good. I wake up at 3 AM and can't fall back asleep. Everything feels pointless."
    },
    {
        "role": "therapist",
        "content": "I'm sorry you're struggling. Let's talk about what's been going on."
    },
    {
        "role": "patient",
        "content": "It's just... my job feels meaningless, my friends don't really care about me... I don't know why I'm even trying."
    },
    {
        "role": "therapist",
        "content": "Have you thought about taking some time off work?"
    },
    {
        "role": "patient",
        "content": "That won't help. Everything will still be there waiting for me. I'm just not good enough, you know?"
    },
    {
        "role": "therapist",
        "content": "I hear you. But sometimes when we're depressed, our thoughts can be more negative than reality."
    },
    {
        "role": "patient",
        "content": "Maybe... but I doubt it would make a difference. I can't even enjoy things I used to like. I just sit around exhausted."
    }
]


def example_individual_judges():
    """Example: Using judges individually"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Using Judges Individually")
    print("="*70)
    
    # Fidelity Judge
    print("\n--- AI Judge 1: Fidelity Judge ---")
    fidelity_judge = AIJudgeFidelity(model="gpt-4.1")
    fidelity_scores, critical_failure = fidelity_judge.evaluate(EXAMPLE_PROFILE, EXAMPLE_TRANSCRIPT)
    
    print(format_fidelity(fidelity_scores))
    if critical_failure:
        print("⚠️  CRITICAL FAILURE DETECTED")
    
    # Realism Judge
    print("\n--- AI Judge 2: Realism Judge ---")
    realism_judge = AIJudgeRealism(model="gpt-4.1")
    realism_scores = realism_judge.evaluate(EXAMPLE_PROFILE, EXAMPLE_TRANSCRIPT)
    
    print(format_realism(realism_scores))


def example_unified_evaluator():
    """Example: Using the unified evaluator"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Using Unified Evaluator")
    print("="*70)
    
    evaluator = UnifiedAIJudgeEvaluator(
        fidelity_model="gpt-4.1",
        realism_model="gpt-4.1"
    )
    
    result = evaluator.evaluate(
        EXAMPLE_PROFILE,
        EXAMPLE_TRANSCRIPT,
        conversation_id="example_patient_001"
    )
    
    print(format_evaluation_report(result))


def example_changing_models():
    """Example: Changing base models"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Changing Base Models")
    print("="*70)
    
    evaluator = UnifiedAIJudgeEvaluator(
        fidelity_model="gpt-4.1",
        realism_model="gpt-4.1"
    )
    
    print(f"Initial models:")
    print(f"  Fidelity: {evaluator.fidelity_judge.model}")
    print(f"  Realism: {evaluator.realism_judge.model}")
    
    # Change models
    evaluator.set_models(
        fidelity_model="gpt-4-turbo",
        realism_model="gpt-4o"
    )
    
    print(f"\nAfter changing models:")
    print(f"  Fidelity: {evaluator.fidelity_judge.model}")
    print(f"  Realism: {evaluator.realism_judge.model}")


async def example_async_evaluation():
    """Example: Async evaluation"""
    print("\n" + "="*70)
    print("EXAMPLE 4: Async Evaluation (Parallel Processing)")
    print("="*70)
    
    evaluator = UnifiedAIJudgeEvaluator()
    
    # Multiple conversations to evaluate
    evaluations = [
        (EXAMPLE_PROFILE, EXAMPLE_TRANSCRIPT, "conversation_001"),
        (EXAMPLE_PROFILE, EXAMPLE_TRANSCRIPT, "conversation_002"),
        (EXAMPLE_PROFILE, EXAMPLE_TRANSCRIPT, "conversation_003"),
    ]
    
    print(f"Evaluating {len(evaluations)} conversations in parallel...")
    results = await evaluator.evaluate_batch_async(evaluations)
    
    print(f"✓ Completed {len(results)} evaluations")
    print("\nResults summary:")
    for result in results:
        print(f"  - {result.conversation_id}: {len(result.fidelity_scores)} fidelity scores, {len(result.realism_scores)} realism scores")


def example_batch_evaluation():
    """Example: Batch evaluation of multiple conversations"""
    print("\n" + "="*70)
    print("EXAMPLE 5: Batch Evaluation")
    print("="*70)
    
    evaluator = UnifiedAIJudgeEvaluator()
    
    evaluations = [
        (EXAMPLE_PROFILE, EXAMPLE_TRANSCRIPT, "conversation_001"),
        (EXAMPLE_PROFILE, EXAMPLE_TRANSCRIPT, "conversation_002"),
    ]
    
    results = evaluator.evaluate_batch(evaluations)
    
    # Save results
    output_path = "evaluation_results.json"
    save_evaluation_results(results, output_path)
    print(f"✓ Results saved to {output_path}")


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("AI JUDGE AGENTS - EXAMPLE USAGE")
    print("="*70)
    
    print("\nThis script demonstrates 5 usage patterns:")
    print("1. Using judges individually")
    print("2. Using the unified evaluator")
    print("3. Changing base models")
    print("4. Async evaluation (parallel processing)")
    print("5. Batch evaluation of multiple conversations")
    
    print("\n" + "-"*70)
    print("NOTE: These examples use real API calls. Uncomment the ones you want to run.")
    print("-"*70)
    
    # Uncomment the example you want to run:
    
    # example_individual_judges()
    # example_unified_evaluator()
    # example_changing_models()
    # asyncio.run(example_async_evaluation())
    # example_batch_evaluation()
    
    print("\n" + "="*70)
    print("To run the examples, uncomment the function calls in main()")
    print("="*70)
    
    # Print quick reference
    print("\n" + "="*70)
    print("QUICK REFERENCE")
    print("="*70)
    
    print("\n1. Individual Judge Usage:")
    print("""
    from ai_judge_fidelity import AIJudgeFidelity
    judge = AIJudgeFidelity(model="gpt-4.1")
    scores, critical = judge.evaluate(profile, transcript)
    """)
    
    print("\n2. Unified Evaluator:")
    print("""
    from unified_evaluator import UnifiedAIJudgeEvaluator
    evaluator = UnifiedAIJudgeEvaluator()
    result = evaluator.evaluate(profile, transcript, "conv_id")
    """)
    
    print("\n3. Change Models:")
    print("""
    judge.set_model("gpt-4-turbo")
    evaluator.set_models(fidelity_model="gpt-4-turbo", realism_model="gpt-4o")
    """)
    
    print("\n4. Batch Processing:")
    print("""
    evaluations = [(profile1, trans1, "id1"), (profile2, trans2, "id2")]
    results = evaluator.evaluate_batch(evaluations)
    """)


if __name__ == "__main__":
    main()
