"""
Unified AI Judge Evaluation Pipeline

Combines both AI Judge 1 (Fidelity) and AI Judge 2 (Realism) to provide
comprehensive evaluation of simulated patient conversations.
"""

import json
import asyncio
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from datetime import datetime
import logging

from ai_judge_fidelity import AIJudgeFidelity, FidelityScore, format_scores_for_display as format_fidelity_scores
from ai_judge_realism import AIJudgeRealism, RealismScore, format_scores_for_display as format_realism_scores

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class EvaluationResult:
    """Complete evaluation result from both judges"""
    conversation_id: str
    timestamp: str
    fidelity_scores: List[FidelityScore]
    has_critical_failure: bool
    realism_scores: List[RealismScore]
    notes: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "conversation_id": self.conversation_id,
            "timestamp": self.timestamp,
            "fidelity": {
                "scores": [
                    {
                        "metric": s.metric,
                        "score": s.score,
                        "justification": s.justification,
                        "evidence": s.evidence
                    } for s in self.fidelity_scores
                ],
                "critical_failure": self.has_critical_failure
            },
            "realism": {
                "scores": [
                    {
                        "dimension": s.dimension,
                        "score": s.score,
                        "justification": s.justification,
                        "evidence": s.evidence
                    } for s in self.realism_scores
                ]
            },
            "notes": self.notes
        }


class UnifiedAIJudgeEvaluator:
    """
    Unified evaluator using both Fidelity and Realism judges.
    """
    
    def __init__(
        self, 
        fidelity_model: str = "gpt-4.1",
        realism_model: str = "gpt-4.1",
        api_key: Optional[str] = None
    ):
        """
        Initialize the unified evaluator.
        
        Args:
            fidelity_model: Model for fidelity judge (default: gpt-4.1)
            realism_model: Model for realism judge (default: gpt-4.1)
            api_key: OpenAI API key
        """
        self.fidelity_judge = AIJudgeFidelity(model=fidelity_model, api_key=api_key)
        self.realism_judge = AIJudgeRealism(model=realism_model, api_key=api_key)
    
    def evaluate(
        self,
        profile: Dict,
        transcript: List[Dict[str, str]],
        conversation_id: str = "unknown"
    ) -> EvaluationResult:
        """
        Synchronous evaluation using both judges.
        
        Args:
            profile: Patient profile JSON
            transcript: Conversation transcript
            conversation_id: Identifier for the conversation
        
        Returns:
            EvaluationResult with both fidelity and realism scores
        """
        return asyncio.run(self.evaluate_async(profile, transcript, conversation_id))
    
    async def evaluate_async(
        self,
        profile: Dict,
        transcript: List[Dict[str, str]],
        conversation_id: str = "unknown"
    ) -> EvaluationResult:
        """
        Asynchronous evaluation using both judges in parallel.
        
        Args:
            profile: Patient profile JSON
            transcript: Conversation transcript
            conversation_id: Identifier for the conversation
        
        Returns:
            EvaluationResult with both fidelity and realism scores
        """
        logger.info(f"Starting evaluation for conversation: {conversation_id}")
        
        # Run both judges in parallel
        fidelity_task = self.fidelity_judge.evaluate_async(profile, transcript)
        realism_task = self.realism_judge.evaluate_async(profile, transcript)
        
        fidelity_scores, critical_failure = await fidelity_task
        realism_scores = await realism_task
        
        result = EvaluationResult(
            conversation_id=conversation_id,
            timestamp=datetime.now().isoformat(),
            fidelity_scores=fidelity_scores,
            has_critical_failure=critical_failure,
            realism_scores=realism_scores
        )
        
        logger.info(f"Evaluation complete for {conversation_id}")
        return result
    
    def set_models(self, fidelity_model: Optional[str] = None, realism_model: Optional[str] = None) -> None:
        """
        Change the models used by either or both judges.
        
        Args:
            fidelity_model: New model for fidelity judge (if None, unchanged)
            realism_model: New model for realism judge (if None, unchanged)
        """
        if fidelity_model:
            self.fidelity_judge.set_model(fidelity_model)
        if realism_model:
            self.realism_judge.set_model(realism_model)
    
    def evaluate_batch(
        self,
        evaluations: List[Tuple[Dict, List[Dict[str, str]], str]]
    ) -> List[EvaluationResult]:
        """
        Evaluate multiple conversations.
        
        Args:
            evaluations: List of (profile, transcript, conversation_id) tuples
        
        Returns:
            List of EvaluationResult objects
        """
        return asyncio.run(self.evaluate_batch_async(evaluations))
    
    async def evaluate_batch_async(
        self,
        evaluations: List[Tuple[Dict, List[Dict[str, str]], str]]
    ) -> List[EvaluationResult]:
        """Asynchronously evaluate multiple conversations."""
        tasks = [
            self.evaluate_async(profile, transcript, conv_id)
            for profile, transcript, conv_id in evaluations
        ]
        return await asyncio.gather(*tasks)


def format_evaluation_report(result: EvaluationResult) -> str:
    """Format a complete evaluation report."""
    report = f"\n{'='*60}\n"
    report += f"EVALUATION REPORT: {result.conversation_id}\n"
    report += f"Timestamp: {result.timestamp}\n"
    report += f"{'='*60}\n"
    
    report += format_fidelity_scores(result.fidelity_scores)
    if result.has_critical_failure:
        report += "\n⚠️  CRITICAL FAILURE DETECTED ⚠️\n"
    
    report += format_realism_scores(result.realism_scores)
    
    return report


def save_evaluation_results(
    results: List[EvaluationResult],
    output_path: str
) -> None:
    """Save evaluation results to JSON file."""
    data = {
        "timestamp": datetime.now().isoformat(),
        "total_evaluations": len(results),
        "evaluations": [r.to_dict() for r in results]
    }
    
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)
    
    logger.info(f"Results saved to {output_path}")


if __name__ == "__main__":
    print("Unified AI Judge Evaluator module loaded successfully.")
