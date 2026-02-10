#!/usr/bin/env python3
"""
Patient 2 Evaluation - v2.1 Enhanced Judges with Rate Limit Handling
Optimized to avoid OpenAI API rate limits
"""

import asyncio
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import time
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from ai_judge_1_fidelity import AIJudgeFidelityStateful
from ai_judge_2_realism import AIJudgeRealism

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURATION
# ============================================================================

THROTTLE_DELAY = 2.0  # 2 seconds between API calls
MAX_RETRIES = 3
SAMPLE_RATE = None  # None = all turns

# File paths
DATA_DIR = Path("/nas/ucb/enockniyonkuru/Eeyore/scripts/dump")

# Patient 2 model conversation files
PATIENT2_FILES = {
    "v2.0_eeyore": DATA_DIR / "Patient_2_eeyore_chatgpt_15turns_20260202_001748.json",
    "v2.4_llama4": DATA_DIR / "simulation_v2.5_llama4/Patient_2_llama4maverick_chatgpt_15turns_20260202_074844.json",
}

# ============================================================================
# RATE LIMITING
# ============================================================================

class RateLimitedCaller:
    """Handles API calls with rate limiting and exponential backoff."""
    
    def __init__(self, throttle_delay: float = 2.0, max_retries: int = 3):
        self.throttle_delay = throttle_delay
        self.max_retries = max_retries
        self.last_call_time = 0
        self.call_count = 0
        
    async def call_judge_turn(coro, description: str = "API call"):
        """Helper to call with throttling."""
        elapsed = time.time() - self.last_call_time
        if elapsed < self.throttle_delay:
            wait_time = self.throttle_delay - elapsed
            logger.debug(f"Throttling: waiting {wait_time:.2f}s before {description}")
            await asyncio.sleep(wait_time)
        
        backoff = 1.0
        for attempt in range(self.max_retries):
            try:
                self.last_call_time = time.time()
                result = await coro
                self.call_count += 1
                return result
            except Exception as e:
                if attempt < self.max_retries - 1:
                    logger.warning(f"{description} - Attempt {attempt+1} failed. Retrying in {backoff}s...")
                    await asyncio.sleep(backoff)
                    backoff *= 2
                else:
                    logger.error(f"{description} - All {self.max_retries} attempts failed")
                    raise
    
    self.call_judge_turn = call_judge_turn

# ============================================================================
# EVALUATION FUNCTIONS
# ============================================================================

async def load_conversation(file_path: Path) -> Optional[Dict]:
    """Load conversation from JSON file."""
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        turns = data.get('turns', [])
        logger.info(f"Loaded {len(turns)} turns from {file_path.name}")
        return {
            'profile': data.get('patient_profile', {}),
            'turns': turns,
            'model_info': data.get('model_info', {})
        }
    except Exception as e:
        logger.error(f"Failed to load conversation: {e}")
        return None


def sample_turns(turns: List[Dict], sample_rate: Optional[int] = None) -> List[Dict]:
    """Optionally sample turns to reduce API calls."""
    if sample_rate is None:
        return turns
    
    sampled = [turns[i] for i in range(0, len(turns), sample_rate)]
    logger.info(f"Sampled {len(sampled)}/{len(turns)} turns (every {sample_rate}th turn)")
    return sampled


async def evaluate_with_judge1(
    model_name: str, 
    profile: Dict, 
    turns: List[Dict],
    rate_limiter: RateLimitedCaller
) -> Dict:
    """Evaluate using Judge 1 (Fidelity) v2.1."""
    print(f"\n  📋 Judge 1 (Fidelity v2.1) - Evaluating {len(turns)} turns...")
    
    judge = AIJudgeFidelityStateful(profile=profile, model="gpt-4.1")
    
    turn_results = []
    for idx, turn in enumerate(turns):
        turn_num = turn.get("turn", idx + 1)
        # Handle different field names: patient_message for turn 0, eeyore_response for turns 1+
        patient_msg = turn.get("patient_message", "") or turn.get("eeyore_response", "")
        
        # Execute with rate limiting - pass the coroutine directly
        async def eval_turn(tn=turn_num, msg=patient_msg):
            # v2.1 expects therapist_message but we don't have it, so pass empty
            return await judge.evaluate_turn(tn, msg, "")
        
        result = await rate_limiter.call_with_throttle(
            eval_turn(),
            f"Judge1 Turn {turn_num}"
        )
        
        print(f"    Turn {turn_num}: {len(patient_msg.split())} words... ✓")
        
        turn_results.append({
            "turn": turn_num,
            "word_count": len(patient_msg.split()),
        })
    
    # Finalize
    final_scores, has_issues = judge.finalize()
    composite = judge.get_composite_score()
    
    return {
        "model": model_name,
        "judge": "Fidelity v2.1",
        "turn_results": turn_results,
        "composite_score": composite,
        "has_fidelity_issues": has_issues
    }


async def evaluate_with_judge2(
    model_name: str,
    profile: Dict,
    turns: List[Dict],
    rate_limiter: RateLimitedCaller
) -> Dict:
    """Evaluate using Judge 2 (Realism) v2.1."""
    print(f"\n  🎭 Judge 2 (Realism v2.1) - Evaluating {len(turns)} turns...")
    
    judge = AIJudgeRealism(profile=profile, model="gpt-4.1")
    
    turn_results = []
    for idx, turn in enumerate(turns):
        turn_num = turn.get("turn", idx + 1)
        # Handle different field names: patient_message for turn 0, eeyore_response for turns 1+
        patient_msg = turn.get("patient_message", "") or turn.get("eeyore_response", "")
        
        # Execute with rate limiting - pass the coroutine directly
        async def eval_turn(tn=turn_num, msg=patient_msg):
            return await judge.evaluate_turn(tn, msg, "")
        
        result = await rate_limiter.call_with_throttle(
            eval_turn(),
            f"Judge2 Turn {turn_num}"
        )
        
        print(f"    Turn {turn_num}: {len(patient_msg.split())} words... ✓")
        
        turn_results.append({
            "turn": turn_num,
            "word_count": len(patient_msg.split()),
        })
    
    # Finalize
    final_scores, has_concerns = judge.finalize()
    composite = judge.get_composite_score()
    
    return {
        "model": model_name,
        "judge": "Realism v2.1",
        "turn_results": turn_results,
        "composite_score": composite,
        "has_realism_concerns": has_concerns
    }


async def evaluate_model(
    model_name: str,
    profile: Dict,
    turns: List[Dict],
    rate_limiter: RateLimitedCaller
) -> Optional[Dict]:
    """Evaluate single model with both judges."""
    print(f"\n{'='*80}")
    print(f"🔍 EVALUATING: {model_name}")
    print(f"{'='*80}")
    print(f"  📁 Loaded {len(turns)} turns")
    
    try:
        judge1_results = await evaluate_with_judge1(model_name, profile, turns, rate_limiter)
        judge2_results = await evaluate_with_judge2(model_name, profile, turns, rate_limiter)
        
        return {
            "model": model_name,
            "judge1_fidelity": judge1_results,
            "judge2_realism": judge2_results
        }
    except Exception as e:
        logger.error(f"Error evaluating {model_name}: {e}")
        import traceback
        traceback.print_exc()
        return None


async def main():
    """Run full evaluation on Patient 2."""
    print(f"\n{'='*80}")
    print("🚀 PATIENT 2 EVALUATION - v2.1 Enhanced Judges")
    print(f"{'='*80}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\nRate Limit Configuration:")
    print(f"  • Throttle delay: {THROTTLE_DELAY}s between API calls")
    print(f"  • Max retries: {MAX_RETRIES}")
    print(f"  • Turn sampling: {SAMPLE_RATE if SAMPLE_RATE else 'all turns'}")
    
    rate_limiter = RateLimitedCaller(throttle_delay=THROTTLE_DELAY, max_retries=MAX_RETRIES)
    
    # Evaluate all available Patient 2 models
    results = []
    for model_name, file_path in PATIENT2_FILES.items():
        if not file_path.exists():
            logger.warning(f"Skipping {model_name}: file not found")
            continue
        
        convo_data = await load_conversation(file_path)
        if convo_data:
            raw_turns = convo_data.get("turns", [])
            convo_turns = sample_turns(raw_turns, SAMPLE_RATE)
            result = await evaluate_model(model_name, convo_data.get('profile', {}), convo_turns, rate_limiter)
            if result:
                results.append(result)
    
    # Summary
    print(f"\n{'='*80}")
    print("📊 EVALUATION SUMMARY")
    print(f"{'='*80}")
    print(f"\nTotal API calls made: {rate_limiter.call_count}")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Save results
    output_dir = Path(__file__).parent
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"patient2_v2.1_results_{timestamp}.json"
    
    with open(json_path, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Results saved to: {json_path}")
    print(f"\n✅ Evaluation complete!")


if __name__ == "__main__":
    asyncio.run(main())
