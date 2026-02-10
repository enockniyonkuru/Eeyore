#!/usr/bin/env python3
"""
v4 Judge1 Evaluation - All Patients, All Models
Evaluates all 10 patient conversations across 3 models using Judge1 (Fidelity)

Models evaluated:
- Eeyore (simulation_v4.0_eeyore)
- GPT-5.2 (simulation_v4.1_gpt52)
- Llama 3.1 70B (simulation_v4.2_llama31_70b)

Uses rolling window approach for efficient evaluation.
Saves metrics to v4_judges/results/ directory.
"""

import json
import asyncio
import sys
from pathlib import Path
from datetime import datetime
import logging
from typing import Dict, List, Tuple
import csv
from collections import defaultdict
import importlib.util

# Add judges path to sys path
script_file = Path(__file__).resolve()
judge1_dir = script_file.parent.parent      # judge1 dir
v4_judges_dir = judge1_dir.parent          # v4_judges dir
scripts_dir = v4_judges_dir.parent         # scripts dir
judges_path = scripts_dir / "judges"
sys.path.insert(0, str(judges_path))
sys.path.insert(0, str(judges_path / "core_judges"))

# Import judge directly from file
import importlib.util
judge_file = judges_path / "core_judges" / "ai_judge_1_fidelity.py"
spec = importlib.util.spec_from_file_location("ai_judge_1_fidelity", str(judge_file))
judge_module = importlib.util.module_from_spec(spec)
sys.modules["ai_judge_1_fidelity"] = judge_module
spec.loader.exec_module(judge_module)
AIJudgeFidelityStateful = judge_module.AIJudgeFidelityStateful

from openai import AsyncOpenAI

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class V4Judge1Evaluator:
    """Rolling window-based Judge1 evaluation for v4 experiments"""
    
    def __init__(self, openai_api_key: str = None):
        self.openai_api_key = openai_api_key
        
        # Get absolute paths (using variables set at module level)
        judge1_dir = script_file.parent.parent  # judge1 dir
        v4_judges_dir = judge1_dir.parent      # v4_judges dir
        
        self.results_dir = judge1_dir / "results"
        self.results_dir.mkdir(exist_ok=True)
        
        # Get absolute path to v4_experiments (in scripts folder, one level up from v4_judges)
        base_path = v4_judges_dir.parent / "v4_experiments_10_patients"
        
        self.models_config = {
            "eeyore": {
                "path": base_path / "simulation_v4.0_eeyore",
                "display_name": "Eeyore"
            },
            "gpt52": {
                "path": base_path / "simulation_v4.1_gpt52",
                "display_name": "GPT-5.2"
            },
            "llama31": {
                "path": base_path / "simulation_v4.2_llama31_70b",
                "display_name": "Llama 3.1 70B"
            }
        }
        
        # Aggregated metrics
        self.all_results = {}
        self.metrics_summary = defaultdict(dict)
    
    def load_conversation(self, filepath: str) -> Dict:
        """Load a conversation JSON file"""
        with open(filepath, 'r') as f:
            return json.load(f)
    
    def find_conversation_files(self, model_key: str, patient_num: int) -> Tuple[str, str]:
        """
        Find the conversation file for a given model and patient.
        
        Returns:
            Tuple of (profile_path, conversation_path)
        """
        model_dir = self.models_config[model_key]["path"]
        
        # Look for conversation files matching Patient_N pattern
        pattern = f"Patient_{patient_num}_*_15turns_*.json"
        conv_files = list(model_dir.glob(pattern))
        
        if not conv_files:
            logger.warning(f"No conversation files found for {model_key} Patient_{patient_num}")
            return None, None
        
        # Use the latest file (sort by timestamp)
        conv_file = sorted(conv_files)[-1]
        profile_file = model_dir / "10_profiles.json"
        
        return str(profile_file), str(conv_file)
    
    def convert_turns_to_transcript(self, conv_data: Dict) -> List[Dict]:
        """
        Convert conversation data (with 'turns' format) to transcript format
        required by Judge 1 (with 'role' and 'content' keys).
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
        model_key: str,
        patient_num: int
    ) -> Dict:
        """
        Evaluate a single conversation using rolling window Judge 1.
        """
        model_display = self.models_config[model_key]["display_name"]
        logger.info(f"Starting Judge1 evaluation for {model_display} Patient_{patient_num}...")
        
        # Initialize Judge 1 with rolling window approach
        judge = AIJudgeFidelityStateful(
            profile=profile,
            model="gpt-4o-2024-08-06",
            api_key=self.openai_api_key,
            window_size=5
        )
        
        try:
            # Evaluate using rolling window approach
            scores, has_critical_issues = await judge.evaluate_full_conversation_window(transcript)
            
            # Get composite score
            composite = judge.get_composite_score()
            
            # Get report
            report = judge.get_conversation_report()
            
            # Build result
            result = {
                "model": model_key,
                "model_display_name": model_display,
                "patient_num": patient_num,
                "judge": "Fidelity (Judge1 - Rolling Window v4)",
                "composite_score": composite,
                "scores": [
                    {
                        "metric": s.metric,
                        "score": s.score,
                        "justification": s.justification,
                        "evidence": s.evidence
                    }
                    for s in scores
                ],
                "has_critical_issues": has_critical_issues,
                "windows_evaluated": len(judge.window_history),
                "window_trajectories": [w.trajectory for w in judge.window_history],
                "report": report,
                "evaluation_timestamp": datetime.now().isoformat()
            }
            
            logger.info(f"✓ Judge1 evaluation complete for {model_display} Patient_{patient_num}")
            logger.info(f"  Overall Score: {composite['overall']:.3f}, Recommendation: {composite['recommendation']}")
            return result
            
        except Exception as e:
            logger.error(f"Error evaluating {model_display} Patient_{patient_num}: {e}")
            raise
    
    async def evaluate_all_patients_single_model(self, model_key: str) -> Dict:
        """Evaluate all 10 patients for a single model"""
        model_display = self.models_config[model_key]["display_name"]
        logger.info(f"\n{'='*80}")
        logger.info(f"Evaluating {model_display} - All 10 Patients")
        logger.info(f"{'='*80}\n")
        
        model_results = {
            "model": model_key,
            "model_display_name": model_display,
            "patients": {},
            "evaluation_started": datetime.now().isoformat()
        }
        
        for patient_num in range(1, 11):
            try:
                profile_path, conv_path = self.find_conversation_files(model_key, patient_num)
                
                if not profile_path or not conv_path:
                    logger.warning(f"Skipping Patient_{patient_num} for {model_display}")
                    continue
                
                # Load data
                profiles = self.load_conversation(profile_path)
                profile_key = f"Patient_{patient_num}"
                if profile_key not in profiles:
                    logger.warning(f"Profile {profile_key} not found in {profile_path}")
                    continue
                profile = profiles[profile_key]
                
                conv_data = self.load_conversation(conv_path)
                transcript = self.convert_turns_to_transcript(conv_data)
                
                # Evaluate
                result = await self.evaluate_conversation(
                    profile=profile,
                    transcript=transcript,
                    model_key=model_key,
                    patient_num=patient_num
                )
                
                model_results["patients"][patient_num] = result
                
                # Add to metrics summary
                self.metrics_summary[model_key][patient_num] = {
                    "overall_score": result["composite_score"]["overall"],
                    "recommendation": result["composite_score"]["recommendation"],
                    "language_coherence": result["composite_score"]["language_coherence"],
                    "engagement_quality": result["composite_score"]["engagement_quality"],
                    "profile_fidelity": result["composite_score"]["profile_fidelity"],
                    "windows_evaluated": result["windows_evaluated"]
                }
                
                # Add small delay to avoid rate limiting
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"Failed to evaluate Patient_{patient_num} for {model_display}: {type(e).__name__}: {str(e)}")
                import traceback
                logger.error(f"Traceback: {traceback.format_exc()}")
                continue
        
        model_results["evaluation_completed"] = datetime.now().isoformat()
        return model_results
    
    async def evaluate_all_models(self):
        """Evaluate all models - entry point"""
        logger.info(f"\n{'#'*80}")
        logger.info("# V4 Judge1 Evaluation - All Models, All Patients")
        logger.info(f"{'#'*80}\n")
        
        for model_key in ["eeyore", "gpt52", "llama31"]:
            try:
                model_results = await self.evaluate_all_patients_single_model(model_key)
                self.all_results[model_key] = model_results
                
                # Save intermediate results
                self.save_model_results(model_key, model_results)
                
            except Exception as e:
                logger.error(f"Failed to evaluate {model_key}: {e}")
                continue
        
        # Save aggregated results and metrics
        self.save_aggregated_results()
        self.save_metrics_summary()
        self.generate_comparison_report()
        
        logger.info(f"\n{'#'*80}")
        logger.info("# Evaluation Complete!")
        logger.info(f"Results saved to: {self.results_dir}")
        logger.info(f"{'#'*80}\n")
    
    def save_model_results(self, model_key: str, results: Dict):
        """Save results for a single model"""
        output_path = self.results_dir / f"judge1_results_{model_key}.json"
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)
        logger.info(f"✓ Saved results to {output_path}")
    
    def save_aggregated_results(self):
        """Save all results in a single file"""
        output_path = self.results_dir / "judge1_all_results.json"
        with open(output_path, 'w') as f:
            json.dump(self.all_results, f, indent=2)
        logger.info(f"✓ Saved aggregated results to {output_path}")
    
    def save_metrics_summary(self):
        """Save metrics summary as CSV for easy analysis"""
        # Flatten metrics for CSV
        csv_path = self.results_dir / "judge1_metrics_summary.csv"
        
        rows = []
        for model_key, patients_data in self.metrics_summary.items():
            model_display = self.models_config[model_key]["display_name"]
            for patient_num, metrics in patients_data.items():
                rows.append({
                    "Model": model_display,
                    "Patient": f"Patient_{patient_num}",
                    "Overall_Score": f"{metrics['overall_score']:.3f}",
                    "Language_Coherence": f"{metrics['language_coherence']:.3f}",
                    "Engagement_Quality": f"{metrics['engagement_quality']:.3f}",
                    "Profile_Fidelity": f"{metrics['profile_fidelity']:.3f}",
                    "Windows_Evaluated": metrics['windows_evaluated'],
                    "Recommendation": metrics['recommendation']
                })
        
        if rows:
            with open(csv_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            logger.info(f"✓ Saved metrics summary to {csv_path}")
    
    def generate_comparison_report(self):
        """Generate a comprehensive comparison report"""
        report_path = self.results_dir / "JUDGE1_COMPARISON_REPORT.md"
        
        with open(report_path, 'w') as f:
            f.write("# V4 Judge1 Evaluation Comparison Report\n\n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("## Overview\n")
            f.write("This report summarizes Judge1 (Fidelity) evaluation results for all 10 patients across 3 models.\n\n")
            
            f.write("## Models Evaluated\n")
            f.write("- Eeyore (DPO Round 2)\n")
            f.write("- GPT-5.2\n")
            f.write("- Llama 3.1 70B\n\n")
            
            # Per-model metrics
            f.write("## Per-Model Summary\n\n")
            
            for model_key in ["eeyore", "gpt52", "llama31"]:
                if model_key not in self.metrics_summary:
                    continue
                
                model_display = self.models_config[model_key]["display_name"]
                patients_data = self.metrics_summary[model_key]
                
                f.write(f"### {model_display}\n\n")
                
                # Calculate averages
                if patients_data:
                    avg_overall = sum(m["overall_score"] for m in patients_data.values()) / len(patients_data)
                    avg_language = sum(m["language_coherence"] for m in patients_data.values()) / len(patients_data)
                    avg_engagement = sum(m["engagement_quality"] for m in patients_data.values()) / len(patients_data)
                    avg_fidelity = sum(m["profile_fidelity"] for m in patients_data.values()) / len(patients_data)
                    
                    f.write(f"**Average Overall Score:** {avg_overall:.3f}\n")
                    f.write(f"**Average Language Coherence:** {avg_language:.3f}\n")
                    f.write(f"**Average Engagement Quality:** {avg_engagement:.3f}\n")
                    f.write(f"**Average Profile Fidelity:** {avg_fidelity:.3f}\n\n")
                    
                    f.write("| Patient | Overall | Language | Engagement | Fidelity | Recommendation |\n")
                    f.write("|---------|---------|----------|-----------|----------|----------------|\n")
                    
                    for patient_num in range(1, 11):
                        if patient_num not in patients_data:
                            continue
                        
                        m = patients_data[patient_num]
                        f.write(f"| Patient_{patient_num} | {m['overall_score']:.3f} | {m['language_coherence']:.3f} | {m['engagement_quality']:.3f} | {m['profile_fidelity']:.3f} | {m['recommendation']} |\n")
                    
                    f.write("\n")
            
            # Comparison
            f.write("## Cross-Model Comparison\n\n")
            
            model_avgs = {}
            for model_key in ["eeyore", "gpt52", "llama31"]:
                if model_key not in self.metrics_summary:
                    continue
                patients_data = self.metrics_summary[model_key]
                if patients_data:
                    avg_overall = sum(m["overall_score"] for m in patients_data.values()) / len(patients_data)
                    model_avgs[model_key] = avg_overall
            
            f.write("| Model | Average Overall Score |\n")
            f.write("|-------|----------------------|\n")
            for model_key, avg in sorted(model_avgs.items(), key=lambda x: x[1], reverse=True):
                model_display = self.models_config[model_key]["display_name"]
                f.write(f"| {model_display} | {avg:.3f} |\n")
            
            f.write("\n## Recommendations\n")
            f.write("- **RECOMMENDED**: Score >= 0.75\n")
            f.write("- **ACCEPTABLE**: Score 0.55-0.75\n")
            f.write("- **POOR**: Score 0.40-0.55\n")
            f.write("- **REJECT**: Score < 0.40 or critical issues\n\n")
            
            f.write("## Key Metrics Definitions\n")
            f.write("- **Overall Score**: Weighted composite of language coherence (30%), engagement quality (25%), and profile fidelity (45%)\n")
            f.write("- **Language Coherence**: Absence of language corruption and non-English content\n")
            f.write("- **Engagement Quality**: Patient response length and engagement level across conversation\n")
            f.write("- **Profile Fidelity**: Adherence to patient profile characteristics across rolling windows\n\n")
        
        logger.info(f"✓ Saved comparison report to {report_path}")


async def main():
    """Main entry point"""
    import os
    
    # Check for API key
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        logger.error(
            "OpenAI API key not found!\n"
            "Please set the OPENAI_API_KEY environment variable:\n"
            "  export OPENAI_API_KEY='sk-...'\n"
            "Then run this script again."
        )
        return
    
    evaluator = V4Judge1Evaluator(openai_api_key=api_key)
    await evaluator.evaluate_all_models()


if __name__ == "__main__":
    asyncio.run(main())
