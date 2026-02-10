#!/usr/bin/env python3
"""
Evaluate Patient 2 across all 5 models (eeyore, gpt52, qwen, llama31, llama33)
with both Judge 1 (Fidelity) and Judge 2 (Realism) using v2.5 experimental data.
Uses RateLimitedCaller to prevent API rate limit hits.
"""

import json
import os
import time
import sys
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Any

from ai_judge_1_fidelity import AIJudgeFidelityStateful
from ai_judge_2_realism import AIJudgeRealism


class RateLimitedCaller:
    """Throttle API calls to avoid rate limit errors."""
    
    def __init__(self, throttle_delay=2.0):
        self.throttle_delay = throttle_delay
        self.last_call_time = 0
    
    async def call(self, coro):
        """Call coroutine with rate limiting."""
        elapsed = time.time() - self.last_call_time
        if elapsed < self.throttle_delay:
            await asyncio.sleep(self.throttle_delay - elapsed)
        
        self.last_call_time = time.time()
        return await coro


def load_model_data(model_name: str, patient_num: int) -> Dict:
    """Load patient conversation data from v2_5_experiments folder."""
    base_path = Path('/nas/ucb/enockniyonkuru/Eeyore/scripts/v2_5_experiments_2_patients')
    
    # Map model names to folder names
    model_folders = {
        'eeyore': 'simulation_v2.0_eeyore',
        'gpt52': 'simulation_v2.1_gpt52',
        'qwen': 'simulation_v2.2_qwen',
        'llama31': 'simulation_v2.3_llama31_70b',
        'llama33': 'simulation_v2.4_llama33'
    }
    
    model_folder = model_folders.get(model_name)
    if not model_folder:
        raise ValueError(f"Unknown model: {model_name}")
    
    model_path = base_path / model_folder
    
    # Find the patient JSON file
    for file in model_path.glob(f'Patient_{patient_num}_*.json'):
        with open(file, 'r') as f:
            return json.load(f)
    
    raise FileNotFoundError(f"No data found for Patient {patient_num} in {model_folder}")


def extract_turns(data: Dict) -> Tuple[List[Dict], Dict]:
    """Extract turns from model data."""
    turns = []
    patient_profile = data.get('patient_profile', {})
    
    for turn_data in data.get('turns', []):
        turn_num = turn_data.get('turn', 0)
        
        # Get patient message (Turn 0 only)
        patient_msg = turn_data.get('patient_message', '')
        
        # Get therapist message
        therapist_msg = turn_data.get('therapist_message', '')
        
        # Get patient response (Turn 1+)
        patient_response = turn_data.get('patient_response', '')
        
        # Combine patient messages
        full_patient_message = patient_msg
        if patient_response:
            full_patient_message += f"\n{patient_response}"
        
        # Build turn object
        turns.append({
            'turn': turn_num,
            'patient_message': full_patient_message,
            'therapist_message': therapist_msg
        })
    
    return turns, patient_profile


async def evaluate_with_judge1(model_name: str, profile: Dict, turns: List[Dict]) -> Dict:
    """Evaluate using Judge 1 (Fidelity)."""
    judge = AIJudgeFidelityStateful(profile=profile, model="gpt-4.1")
    
    turn_results = []
    for idx, turn in enumerate(turns):
        turn_num = idx + 1
        patient_msg = turn["patient_message"]
        therapist_msg = turn["therapist_message"]
        
        result = await judge.evaluate_turn(turn_num, patient_msg, therapist_msg)
        
        turn_results.append({
            "turn": turn_num,
            "word_count": len(patient_msg.split()) if patient_msg else 0,
            "scores": [{"metric": s.metric, "score": s.score} for s in result.scores] if hasattr(result, 'scores') else [],
            "language_issues": result.language_issues if hasattr(result, 'language_issues') else 0,
        })
    
    # Finalize
    final_scores, has_issues = judge.finalize()
    composite = judge.get_composite_score()
    
    return {
        "model": model_name,
        "judge": "Fidelity",
        "composite_score": composite,
        "turn_results": turn_results,
        "has_critical_issues": has_issues
    }


async def evaluate_with_judge2(model_name: str, profile: Dict, turns: List[Dict]) -> Dict:
    """Evaluate using Judge 2 (Realism)."""
    judge = AIJudgeRealism(profile=profile, model="gpt-4.1")
    
    turn_results = []
    for idx, turn in enumerate(turns):
        turn_num = idx + 1
        patient_msg = turn["patient_message"]
        therapist_msg = turn["therapist_message"]
        
        result = await judge.evaluate_turn(turn_num, patient_msg, therapist_msg)
        
        turn_results.append({
            "turn": turn_num,
            "word_count": len(patient_msg.split()) if patient_msg else 0,
            "scores": [{"dimension": s.dimension, "score": s.score} for s in result.scores] if hasattr(result, 'scores') else [],
            "language_issues": result.language_issues if hasattr(result, 'language_issues') else 0,
        })
    
    # Finalize
    final_scores, has_concerns = judge.finalize()
    composite = judge.get_composite_score()
    
    return {
        "model": model_name,
        "judge": "Realism",
        "composite_score": composite,
        "turn_results": turn_results,
        "has_realism_concerns": has_concerns
    }


async def evaluate_patient2_all_models():
    """Evaluate Patient 2 across all 5 models with both judges."""
    
    models = ['eeyore', 'gpt52', 'qwen', 'llama31', 'llama33']
    patient_num = 2
    
    # Initialize rate limiter
    limiter = RateLimitedCaller(throttle_delay=2.0)
    
    # Results storage
    results = {
        'timestamp': datetime.now().isoformat(),
        'patient': patient_num,
        'models_evaluated': models,
        'model_results': {}
    }
    
    total_calls = 0
    
    print(f"\n{'='*80}")
    print(f"Patient {patient_num} - All 5 Models Evaluation")
    print(f"Models: {', '.join(models)}")
    print(f"{'='*80}\n")
    
    for model_idx, model_name in enumerate(models, 1):
        print(f"\n[{model_idx}/5] Loading {model_name}...")
        
        try:
            # Load data
            data = load_model_data(model_name, patient_num)
            turns, patient_profile = extract_turns(data)
            
            print(f"  ✓ Loaded {len(turns)} turns")
            print(f"  Evaluating with both judges...")
            
            model_results = {
                'model': model_name,
                'num_turns': len(turns),
                'judge_results': []
            }
            
            # Evaluate with Judge 1 (Fidelity)
            print(f"    Judge 1 (Fidelity)...", end=' ', flush=True)
            j1_coro = evaluate_with_judge1(model_name, patient_profile, turns)
            j1_result = await limiter.call(j1_coro)
            total_calls += 1
            print(f"✓")
            
            # Evaluate with Judge 2 (Realism)
            print(f"    Judge 2 (Realism)...", end=' ', flush=True)
            j2_coro = evaluate_with_judge2(model_name, patient_profile, turns)
            j2_result = await limiter.call(j2_coro)
            total_calls += 1
            print(f"✓")
            
            # Store results
            model_results['judge_results'] = [j1_result, j2_result]
            results['model_results'][model_name] = model_results
            
            # Print summary for this model
            j1_score_dict = j1_result.get('composite_score', {})
            j2_score_dict = j2_result.get('composite_score', {})
            j1_val = j1_score_dict.get('overall', 0) if isinstance(j1_score_dict, dict) else j1_score_dict
            j2_val = j2_score_dict.get('overall', 0) if isinstance(j2_score_dict, dict) else j2_score_dict
            
            print(f"  ✓ {model_name}: Judge1={j1_val:.3f}, Judge2={j2_val:.3f}")
            
        except Exception as e:
            print(f"  ✗ Error evaluating {model_name}: {e}")
            import traceback
            traceback.print_exc()
            results['model_results'][model_name] = {'error': str(e)}
    
    # Save results
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    results_file = f'patient2_v2.5_results_{timestamp}.json'
    
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n{'='*80}")
    print(f"Evaluation Complete!")
    print(f"Total API calls: {total_calls}")
    print(f"Results saved to: {results_file}")
    print(f"{'='*80}\n")
    
    # Print summary table
    print_summary(results)
    
    return results


def print_summary(results):
    """Print summary table of results."""
    print("\nSUMMARY - Patient 2 Evaluation Results:")
    print(f"{'Model':<15} {'Judge1':<10} {'Judge2':<10} {'Status':<20}")
    print("-" * 60)
    
    for model_name in ['eeyore', 'gpt52', 'qwen', 'llama31', 'llama33']:
        model_result = results['model_results'].get(model_name)
        
        if model_result is None:
            print(f"{model_name:<15} {'N/A':<10} {'N/A':<10} {'Not evaluated':<20}")
            continue
        
        if 'error' in model_result:
            print(f"{model_name:<15} {'ERROR':<10} {'ERROR':<10} {model_result['error']:<20}")
            continue
        
        judge_results = model_result.get('judge_results', [])
        
        j1_score = 'N/A'
        j2_score = 'N/A'
        
        for jr in judge_results:
            if jr.get('judge') == 'Fidelity':
                cs = jr.get('composite_score', {})
                if isinstance(cs, dict):
                    j1_score = cs.get('overall', 'N/A')
                else:
                    j1_score = cs
                if isinstance(j1_score, (int, float)):
                    j1_score = f"{j1_score:.3f}"
            elif jr.get('judge') == 'Realism':
                cs = jr.get('composite_score', {})
                if isinstance(cs, dict):
                    j2_score = cs.get('overall', 'N/A')
                else:
                    j2_score = cs
                if isinstance(j2_score, (int, float)):
                    j2_score = f"{j2_score:.3f}"
        
        print(f"{model_name:<15} {str(j1_score):<10} {str(j2_score):<10} {'✓ Complete':<20}")


if __name__ == '__main__':
    asyncio.run(evaluate_patient2_all_models())
