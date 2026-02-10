#!/usr/bin/env python3
"""
v3.5 Rolling Window-Based Evaluation for Judge 2 (Realism) - Patient 2
Evaluates conversations using the rolling window Judge 2 implementation.

For v3.5, we evaluate Patient 2 conversations with:
- Eeyore (reference model)
- Gpt52, Qwen, Llama31, Llama33 (comparison models)

Uses the rolling window approach for efficient, context-aware evaluation of conversational realism.
"""

import json
import asyncio
import sys
from pathlib import Path
from datetime import datetime
import logging
from typing import Dict, List, Tuple

# Add scripts/judges to path
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))

from core_judges.ai_judge_2_realism import AIJudgeRealism
from openai import AsyncOpenAI

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class V35RealismEvaluator:
    """Rolling window-based realism evaluation for v3.5"""
    
    def __init__(self, openai_api_key: str):
        self.openai_api_key = openai_api_key
        self.async_client = AsyncOpenAI(api_key=openai_api_key)
    
    def load_conversation(self, filepath: str) -> Dict:
        """Load a conversation file"""
        with open(filepath, 'r') as f:
            return json.load(f)
    
    def convert_turns_to_transcript(self, conv_data: Dict) -> List[Dict]:
        """
        Convert conversation data (with 'turns' format) to transcript format
        required by Judge 2 (with 'role' and 'content' keys).
        
        Structure:
        - Turn 0: patient_message (initial patient message)
        - Turn 1+: therapist_message + patient_response
        
        Args:
            conv_data: Conversation with 'turns' key containing patient/therapist messages
        
        Returns:
            List of dicts with 'role' and 'content' keys, starting with patient at turn 0
        """
        transcript = []
        turns = conv_data.get('turns', [])
        
        for i, turn in enumerate(turns):
            if i == 0:
                # Turn 0: Only patient_message (initial message)
                if turn.get('patient_message'):
                    transcript.append({
                        'role': 'user',
                        'content': turn['patient_message']
                    })
            else:
                # Turn 1+: therapist_message first, then patient_response
                if turn.get('therapist_message'):
                    transcript.append({
                        'role': 'assistant',
                        'content': turn['therapist_message']
                    })
                
                if turn.get('patient_response'):
                    transcript.append({
                        'role': 'user',
                        'content': turn['patient_response']
                    })
        
        return transcript
    
    async def evaluate_conversation(
        self,
        profile: Dict,
        transcript: List[Dict],
        model_name: str
    ) -> Dict:
        """
        Evaluate a single conversation using rolling window Judge 2.
        
        Args:
            profile: Patient profile
            transcript: Conversation transcript
            model_name: Name of the model being evaluated
        
        Returns:
            Evaluation results
        """
        logger.info(f"Starting rolling window realism evaluation for {model_name}...")
        
        # Initialize Judge 2 with rolling window approach
        judge = AIJudgeRealism(
            profile=profile,
            model="gpt-4o-2024-08-06",
            api_key=self.openai_api_key,
            window_size=5
        )
        
        try:
            # Evaluate using rolling window approach
            scores, has_realism_issues = await judge.evaluate_full_conversation(transcript)
            
            # Get cumulative score
            composite_score = judge.window_cumulative_score
            
            # Build result
            result = {
                "model": model_name,
                "judge": "Realism (Rolling Window v3.5)",
                "composite_score": composite_score,
                "scores": [
                    {
                        "dimension": s.dimension,
                        "score": s.score,
                        "justification": s.justification,
                        "evidence": s.evidence
                    }
                    for s in scores
                ],
                "has_realism_issues": has_realism_issues,
                "windows_evaluated": len(judge.window_history),
                "window_trajectories": [w.trajectory for w in judge.window_history],
                "window_cumulative_scores": judge.window_scores_history
            }
            
            logger.info(f"✓ Realism Evaluation complete for {model_name}")
            return result
            
        except Exception as e:
            logger.error(f"Error evaluating {model_name}: {e}")
            raise
    
    async def run_evaluation(self, patient_id: str = "2"):
        """
        Run v3.5 realism evaluation for specified patient with all models.
        
        Args:
            patient_id: Patient ID to evaluate (1 or 2)
        """
        base_dir = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/v2_5_experiments_2_patients")
        
        # Configuration for models to evaluate
        models_config = {
            "eeyore": "simulation_v2.0_eeyore",
            "gpt52": "simulation_v2.1_gpt52",
            "qwen": "simulation_v2.2_qwen",
            "llama31": "simulation_v2.3_llama31_70b",
            "llama33": "simulation_v2.4_llama33"
        }
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "patient": f"Patient {patient_id}",
            "judge": "Judge 2 (Realism - Conversational Quality)",
            "models_evaluated": list(models_config.keys()),
            "approach": "Rolling Window v3.5",
            "model_results": {}
        }
        
        # Load profiles from first available conversation
        profile_data = None
        
        for model_name, dir_name in models_config.items():
            model_dir = base_dir / dir_name
            
            # Find Patient conversation file
            conv_files = sorted(model_dir.glob(f"Patient_{patient_id}_*15turns*.json"))
            
            if not conv_files:
                logger.warning(f"No conversation found for Patient {patient_id} with {model_name}")
                continue
            
            conv_file = conv_files[-1]  # Use most recent
            logger.info(f"\n{'='*60}")
            logger.info(f"Evaluating: {model_name}")
            logger.info(f"Conversation: {conv_file.name}")
            logger.info(f"{'='*60}")
            
            # Load conversation
            conv_data = self.load_conversation(str(conv_file))
            
            # Extract profile (use from first model)
            if profile_data is None:
                profile_data = conv_data.get('patient_profile', {})
                logger.info(f"Loaded profile for Patient {patient_id}")
            
            # Convert to transcript format
            transcript = self.convert_turns_to_transcript(conv_data)
            logger.info(f"Converted {len(transcript)} messages to transcript format")
            
            # Evaluate
            eval_result = await self.evaluate_conversation(
                profile=profile_data,
                transcript=transcript,
                model_name=model_name
            )
            
            results['model_results'][model_name] = eval_result
        
        return results


async def main():
    """Main entry point"""
    # Get OpenAI API key
    import os
    openai_api_key = os.getenv('OPENAI_API_KEY')
    if not openai_api_key:
        logger.error("OPENAI_API_KEY environment variable not set")
        return
    
    # Run evaluation
    evaluator = V35RealismEvaluator(openai_api_key)
    
    # Evaluate Patient 2
    logger.info("\n" + "="*70)
    logger.info("Starting v3.5 Rolling Window Based Realism Evaluation (Judge 2)")
    logger.info("Patient: 2 | Models: Eeyore, Gpt52, Qwen, Llama31, Llama33")
    logger.info("="*70 + "\n")
    
    results = await evaluator.run_evaluation(patient_id="2")
    
    # Save results
    output_dir = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/judges/v3.5_results")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"judge2_patient2_v3.5_results_{timestamp}.json"
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"\n✓ Results saved to: {output_file}")
    
    # Print summary
    print("\n" + "="*70)
    print("REALISM EVALUATION SUMMARY (v3.5 Rolling Window - Judge 2)")
    print("="*70)
    for model_name, model_result in results['model_results'].items():
        print(f"\n{model_name.upper()}:")
        print(f"  Composite Score: {model_result['composite_score']:.3f}")
        print(f"  Windows Evaluated: {model_result['windows_evaluated']}")
        print(f"  Trajectories: {' → '.join(model_result['window_trajectories'])}")
        print(f"  Realism Issues: {model_result['has_realism_issues']}")


if __name__ == "__main__":
    asyncio.run(main())
