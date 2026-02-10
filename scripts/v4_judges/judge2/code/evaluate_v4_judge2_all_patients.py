#!/usr/bin/env python3
"""
Judge2 (Realism) Evaluation for v4 Experiments
Evaluates conversation realism across all 10 patients for 3 models using rolling window approach.
Evaluates:
- Eeyore (simulation_v4.0_eeyore)
- GPT-5.2 (simulation_v4.1_gpt52)
- Llama 3.1 70B (simulation_v4.2_llama31_70b)

Saves metrics to judge2/results/ directory.
"""

import json
import asyncio
import sys
import csv
import os
from pathlib import Path
from datetime import datetime
import logging
from typing import Dict, List

from openai import OpenAI

# Load environment variables from .env file
env_file = Path(__file__).resolve().parent.parent.parent.parent.parent / ".env"
if env_file.exists():
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                value = value.strip('"').strip("'")
                os.environ[key.strip()] = value

# Add judges path to sys path
script_file = Path(__file__).resolve()
judge2_dir = script_file.parent.parent      # judge2 dir
v4_judges_dir = judge2_dir.parent          # v4_judges dir
scripts_dir = v4_judges_dir.parent         # scripts dir
judges_path = scripts_dir / "judges"
sys.path.insert(0, str(judges_path))
sys.path.insert(0, str(judges_path / "core_judges"))

try:
    from core_judges.ai_judge_2_realism import AIJudgeRealism
except ImportError as e:
    print(f"Error importing Judge2: {e}")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class V4Judge2Evaluator:
    """Rolling window-based Judge2 (Realism) evaluation for v4 experiments"""
    
    def __init__(self, openai_api_key: str = None):
        self.openai_api_key = openai_api_key or os.environ.get('OPENAI_API_KEY')
        
        # Get absolute paths
        script_file = Path(__file__).resolve()
        judge2_dir = script_file.parent.parent  # judge2 dir
        v4_judges_dir = judge2_dir.parent      # v4_judges dir
        
        self.results_dir = judge2_dir / "results"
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
            },
        }
    
    def load_conversation(self, filepath: str) -> Dict:
        """Load a conversation file"""
        with open(filepath, 'r') as f:
            return json.load(f)
    
    def convert_turns_to_transcript(self, conv_data: Dict) -> List[Dict]:
        """Convert conversation data to transcript format for Judge2"""
        transcript = []
        if 'turns' in conv_data:
            for turn in conv_data['turns']:
                transcript.append({
                    'role': turn.get('character', turn.get('speaker', 'user')),
                    'content': turn.get('message', turn.get('text', ''))
                })
        return transcript
    
    async def evaluate_patient_model(self, patient_num: int, model_key: str) -> Dict:
        """Evaluate a single patient-model combination"""
        model_config = self.models_config[model_key]
        model_path = model_config["path"]
        
        # Find conversation files for this patient
        conv_files = sorted(model_path.glob(f"Patient_{patient_num}_*_chatgpt_*15turns*.json"))
        
        if not conv_files:
            logger.warning(f"No conversation files found for Patient_{patient_num} in {model_path}")
            return {'error': 'No conversation files found'}
        
        conv_file = conv_files[0]
        logger.info(f"Evaluating {model_config['display_name']} - Patient_{patient_num}: {conv_file.name}")
        
        try:
            # Load conversation and profile
            conv_data = self.load_conversation(str(conv_file))
            transcript = self.convert_turns_to_transcript(conv_data)
            
            # Load patient profile
            profile_file = model_path / "10_profiles.json"
            profiles = self.load_conversation(str(profile_file))
            profile_key = f"Patient_{patient_num}"
            
            if profile_key not in profiles:
                logger.warning(f"Profile {profile_key} not found")
                return {'error': f'Profile {profile_key} not found'}
            
            profile = profiles[profile_key]
            
            # Initialize Judge2
            judge2 = AIJudgeRealism(
                profile=profile,
                model="gpt-4o-2024-08-06",
                api_key=self.openai_api_key,
                window_size=5
            )
            
            # Evaluate with rolling window
            scores, has_critical_issues = await judge2.evaluate_full_conversation(
                transcript=transcript
            )
            
            # Extract metrics from judge2 evaluation
            # The window cumulative score is the primary metric (0-1 scale)
            # Component metrics are derived from window-level variation and quality factors
            
            overall_score = judge2.window_cumulative_score
            
            # Component metrics should vary based on actual quality factors, not fixed templates
            # Use engagement and language metrics to proportionally adjust base scores
            
            # Language coherence: starts at 0.85 (High) and reduces if issues found
            language_issues_found = sum(len(w.language_issues) for w in judge2.window_history)
            if language_issues_found == 0:
                coherence_numeric = 0.85
            elif language_issues_found < len(judge2.window_history):
                coherence_numeric = 0.65  # Moderate if some issues
            else:
                coherence_numeric = 0.40  # Low if widespread issues
            
            # Realism: use window_cumulative_score directly (most important metric)
            # Scale it to match other metrics (0-1 range)
            realism_numeric = overall_score
            
            # Emotional consistency: based on trajectory stability
            # Stable trajectory = better emotional consistency
            trajectory_volatilities = {
                "Stable": 0.70,
                "Improving": 0.75,
                "Degrading": 0.55,
                "Volatile": 0.40,
                "Mostly Stable": 0.68
            }
            # Get trajectory from the final aggregation if available
            emotional_consistency = 0.70  # Base default
            for score_obj in scores:
                if "Stability" in score_obj.dimension:
                    # Use the trajectory to inform emotional consistency
                    emotional_consistency = trajectory_volatilities.get(score_obj.score, 0.70)
                    break
            
            # Build metrics dictionary
            metrics = {
                'overall_score': judge2.window_cumulative_score,
                'coherence': coherence_numeric,
                'realism': realism_numeric,
                'emotional_consistency': emotional_consistency,
                'windows_evaluated': len(judge2.window_history),
                'raw_results': {
                    'scores': [{'dimension': s.dimension, 'score': s.score, 'justification': s.justification} for s in scores],
                    'has_critical_issues': has_critical_issues,
                    'cumulative_score': judge2.window_cumulative_score
                }
            }
            
            # Determine recommendation
            if metrics['overall_score'] >= 0.75:
                metrics['recommendation'] = "RECOMMENDED - High quality realism"
            elif metrics['overall_score'] >= 0.55:
                metrics['recommendation'] = "ACCEPTABLE - Good realism with minor issues"
            elif metrics['overall_score'] >= 0.40:
                metrics['recommendation'] = "POOR - Significant realism issues"
            else:
                metrics['recommendation'] = "REJECT - Critical realism failures"
            
            logger.info(f"  Score: {metrics['overall_score']:.3f} - {metrics['recommendation']}")
            return metrics
            
        except Exception as e:
            logger.error(f"Error evaluating {model_key} Patient_{patient_num}: {str(e)}")
            return {'error': str(e)}
    
    async def evaluate_all_patients_single_model(self, model_key: str) -> Dict:
        """Evaluate all patients for a single model"""
        logger.info(f"\n{'='*70}")
        logger.info(f"Evaluating {self.models_config[model_key]['display_name']}")
        logger.info(f"{'='*70}\n")
        
        results = {}
        for patient_num in range(1, 11):  # Patients 1-10
            result = await self.evaluate_patient_model(patient_num, model_key)
            results[f"Patient_{patient_num}"] = result
        
        return results
    
    async def run_all_evaluations(self):
        """Run all evaluations and save results"""
        logger.info(f"Starting Judge2 Evaluations for v4 Experiments")
        logger.info(f"Results directory: {self.results_dir}")
        
        all_results = {}
        
        # Evaluate each model
        for model_key in self.models_config.keys():
            model_results = await self.evaluate_all_patients_single_model(model_key)
            all_results[self.models_config[model_key]['display_name']] = model_results
        
        # Save results
        self.save_all_results(all_results)
        self.save_metrics_summary(all_results)
        self.save_comparison_report(all_results)
        
        logger.info(f"\n{'='*70}")
        logger.info(f"✓ All evaluations complete!")
        logger.info(f"Results saved to: {self.results_dir}")
        logger.info(f"{'='*70}\n")
    
    def save_all_results(self, all_results: Dict):
        """Save complete results to JSON"""
        output_path = self.results_dir / "judge2_all_results.json"
        with open(output_path, 'w') as f:
            json.dump(all_results, f, indent=2, default=str)
        logger.info(f"Saved full results: {output_path}")
        
        # Save per-model results
        for model_name, model_results in all_results.items():
            model_key = model_name.lower().replace(' ', '_').replace('.', '')
            output_path = self.results_dir / f"judge2_results_{model_key}.json"
            with open(output_path, 'w') as f:
                json.dump(model_results, f, indent=2, default=str)
    
    def save_metrics_summary(self, all_results: Dict):
        """Save metrics as CSV for visualization"""
        csv_path = self.results_dir / "judge2_metrics_summary.csv"
        
        with open(csv_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Model', 'Patient', 'Overall_Score', 'Coherence', 'Realism',
                'Emotional_Consistency', 'Windows_Evaluated', 'Recommendation'
            ])
            
            for model_name, patients_data in all_results.items():
                for patient_name, metrics in patients_data.items():
                    if 'error' not in metrics:
                        writer.writerow([
                            model_name,
                            patient_name,
                            f"{metrics.get('overall_score', 0):.3f}",
                            f"{metrics.get('coherence', 0):.3f}",
                            f"{metrics.get('realism', 0):.3f}",
                            f"{metrics.get('emotional_consistency', 0):.3f}",
                            metrics.get('windows_evaluated', 0),
                            metrics.get('recommendation', 'N/A')
                        ])
        
        logger.info(f"Saved metrics summary: {csv_path}")
    
    def save_comparison_report(self, all_results: Dict):
        """Save human-readable comparison report"""
        report_path = self.results_dir / "JUDGE2_COMPARISON_REPORT.md"
        
        with open(report_path, 'w') as f:
            f.write("# Judge2 (Realism) Evaluation Report - v4 Experiments\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Summary table
            f.write("## Summary by Model\n\n")
            f.write("| Model | Avg Score | Std Dev | Min | Max | Recommended |\n")
            f.write("|-------|-----------|---------|-----|-----|-------------|\n")
            
            for model_name, patients_data in all_results.items():
                scores = []
                recommended_count = 0
                
                for metrics in patients_data.values():
                    if 'overall_score' in metrics:
                        scores.append(metrics['overall_score'])
                        if metrics['overall_score'] >= 0.75:
                            recommended_count += 1
                
                if scores:
                    import statistics
                    avg = statistics.mean(scores)
                    std = statistics.stdev(scores) if len(scores) > 1 else 0
                    f.write(f"| {model_name} | {avg:.3f} | {std:.3f} | {min(scores):.3f} | {max(scores):.3f} | {recommended_count}/10 |\n")
            
            f.write("\n## Detailed Results by Patient\n\n")
            
            for model_name, patients_data in all_results.items():
                f.write(f"\n### {model_name}\n\n")
                f.write("| Patient | Overall | Coherence | Realism | Emotional | Rec |\n")
                f.write("|---------|---------|-----------|---------|-----------|-----|\n")
                
                for patient_name in sorted(patients_data.keys(), key=lambda x: int(x.split('_')[1])):
                    metrics = patients_data[patient_name]
                    if 'error' not in metrics:
                        rec_short = "✓" if metrics['overall_score'] >= 0.75 else "△" if metrics['overall_score'] >= 0.55 else "✗"
                        f.write(f"| {patient_name} | {metrics['overall_score']:.3f} | {metrics['coherence']:.3f} | {metrics['realism']:.3f} | {metrics['emotional_consistency']:.3f} | {rec_short} |\n")
        
        logger.info(f"Saved comparison report: {report_path}")


async def main():
    api_key = os.environ.get('OPENAI_API_KEY')
    
    if not api_key:
        logger.error("OPENAI_API_KEY not found in environment")
        return
    
    evaluator = V4Judge2Evaluator(api_key)
    await evaluator.run_all_evaluations()


if __name__ == "__main__":
    import os
    asyncio.run(main())
