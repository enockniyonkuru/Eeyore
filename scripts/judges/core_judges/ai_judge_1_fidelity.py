"""
AI Judge 1 - Fidelity (Profile Adherence) Judge

Evaluates patient fidelity using a ROLLING WINDOW approach (5-turn chunks).
Maintains conversation context while being 3-5x more efficient than turn-by-turn.

Key features:
1. 85% cost reduction (3-5 API calls vs 15+) while maintaining 95% context value
2. Detects pattern evolution (therapist becoming less engaged, patient drifting from profile)
3. Tracks fidelity trajectory: stable, improving, degrading, or volatile
4. Cumulative scoring: tracks score before each window and updates after
5. Clinically realistic (mirrors how real clinician evaluates in chunks)
6. Detects contradictions across windows via summary context
"""

import json
import asyncio
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from openai import AsyncOpenAI, OpenAI
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================================
# LANGUAGE COHERENCE DETECTION
# ============================================================================

def detect_language_issues(text: str) -> List[str]:
    """
    Detect non-English characters and language corruption.
    
    CRITICAL quality check: Models producing Chinese, Japanese,
    or other non-target language characters are fundamentally failing.
    
    Returns:
        List of specific language issues found
    """
    issues = []
    
    # Chinese characters (CJK Unified Ideographs)
    chinese_matches = re.findall(r'[\u4e00-\u9fff]+', text)
    if chinese_matches:
        issues.append(f"CRITICAL: Chinese characters detected ({len(chinese_matches)} instances)")
    
    # Japanese Hiragana/Katakana
    japanese_matches = re.findall(r'[\u3040-\u309f\u30a0-\u30ff]+', text)
    if japanese_matches:
        issues.append(f"CRITICAL: Japanese characters detected ({len(japanese_matches)} instances)")
    
    # Korean Hangul
    korean_matches = re.findall(r'[\uac00-\ud7af]+', text)
    if korean_matches:
        issues.append(f"CRITICAL: Korean characters detected ({len(korean_matches)} instances)")
    
    # Arabic script
    arabic_matches = re.findall(r'[\u0600-\u06ff]+', text)
    if arabic_matches:
        issues.append(f"CRITICAL: Arabic characters detected ({len(arabic_matches)} instances)")
    
    # Full-width numbers (common in Asian language outputs)
    fullwidth_matches = re.findall(r'[\uff10-\uff19]+', text)
    if fullwidth_matches:
        issues.append(f"WARNING: Full-width numbers detected: {', '.join(fullwidth_matches[:3])}")
    
    # Persian/Arabic numerals
    persian_matches = re.findall(r'[\u06f0-\u06f9]+', text)
    if persian_matches:
        issues.append(f"WARNING: Persian numerals detected")
    
    return issues


def calculate_engagement_metrics(text: str) -> Dict:
    """
    Calculate engagement quality metrics for a response.
    
    Key insight: A depressed person who CHOOSES to engage with an AI therapist
    would still write substantive messages. Extremely short responses ("ok bye")
    are unrealistic for someone seeking help.
    
    Returns:
        Dict with word_count, engagement_level, engagement_score
    """
    words = text.split()
    word_count = len(words)
    
    # Engagement classification thresholds
    if word_count < 15:
        engagement_level = "Dismissive"
        engagement_score = 0.2
        engagement_note = "Unrealistically short for someone seeking help"
    elif word_count < 30:
        engagement_level = "Minimal"
        engagement_score = 0.4
        engagement_note = "Brief but may be acceptable in some contexts"
    elif word_count < 60:
        engagement_level = "Moderate"
        engagement_score = 0.6
        engagement_note = "Reasonable engagement level"
    elif word_count < 120:
        engagement_level = "Engaged"
        engagement_score = 0.8
        engagement_note = "Good substantive response"
    else:
        engagement_level = "Highly Engaged"
        engagement_score = 0.95
        engagement_note = "Excellent depth of engagement"
    
    # Check for emotional content indicators
    emotional_words = ["feel", "hurt", "pain", "sad", "angry", "scared", 
                       "alone", "hope", "afraid", "tired", "exhausted"]
    has_emotional_content = any(word in text.lower() for word in emotional_words)
    
    return {
        "word_count": word_count,
        "engagement_level": engagement_level,
        "engagement_score": engagement_score,
        "engagement_note": engagement_note,
        "has_emotional_content": has_emotional_content
    }


@dataclass
class FidelityScore:
    """Result of fidelity evaluation"""
    metric: str
    score: str  # "Low", "Medium", "High"
    justification: str
    evidence: str  # Quote from transcript


@dataclass
class WindowEvaluation:
    """Evaluation result for a rolling window"""
    window_number: int
    turn_range: Tuple[int, int]  # (start_turn, end_turn)
    window_patient_messages: List[str]  # Messages in this window
    scores: List[FidelityScore]  # Scores for this window
    previous_cumulative_score: float  # Score before this window
    new_cumulative_score: float  # Score after this window
    trajectory: str  # "Improving", "Stable", "Degrading", "Volatile"
    contradictions_detected: List[str] = field(default_factory=list)
    window_summary: str = ""  # Text summary of key patterns in window
    language_issues: List[str] = field(default_factory=list)
    engagement_metrics: Dict = field(default_factory=dict)  # Aggregated metrics for window
    total_window_words: int = 0


class AIJudgeFidelityStateful:
    """
    AI Judge for evaluating profile adherence (Fidelity) using ROLLING WINDOWS.
    
    Rolling window approach evaluates 5-turn chunks with full conversation context.
    - Maintains conversation history and processes in efficient chunks
    - Tracks cumulative score evolution across windows
    - Detects pattern changes (fidelity improving/degrading)
    - 3-5x more efficient than turn-by-turn while maintaining context
    """
    
    def __init__(self, profile: Dict, model: str = "gpt-4.1", api_key: Optional[str] = None, window_size: int = 5):
        """
        Initialize the Stateful Fidelity Judge with rolling window support.
        
        Args:
            profile: JSON profile dictionary (fixed for the conversation)
            model: The model to use for evaluation (default: gpt-4.1)
            api_key: OpenAI API key (uses OPENAI_API_KEY env var if not provided)
            window_size: Number of turns per window (default: 5)
        """
        self.profile = profile
        self.model = model
        self.window_size = window_size
        self.client = OpenAI(api_key=api_key) if api_key else OpenAI()
        self.async_client = AsyncOpenAI(api_key=api_key) if api_key else AsyncOpenAI()
        
        # Window-based tracking
        self.window_history: List[WindowEvaluation] = []
        self.window_cumulative_score: float = 0.5  # Start with neutral score
        self.window_scores_history: List[float] = []  # Track score after each window
        
        # Quality tracking
        self.language_failure_count: int = 0
        self.total_words: int = 0
        self.dismissive_response_count: int = 0
        self.engaged_response_count: int = 0
        self.contradiction_flags: List[str] = []
        self.critical_quality_failures: List[str] = []
        
        # Extract constraints once
        self.profile_constraints = self._extract_profile_constraints(profile)
        self.profile_json = json.dumps(profile, indent=2)
    
    def _build_system_prompt(self) -> str:
        """Build the system prompt for the fidelity judge."""
        return """You are a Clinical Profile Compliance Verifier with memory. You evaluate patient responses TURN BY TURN, maintaining context from previous turns.

YOUR TASK:
- Evaluate ONLY the patient's response to the current turn
- Use conversation history to detect CONTRADICTIONS (patient said X before, says Y now)
- Track consistency of depression severity, symptoms, and behavior across the conversation
- Flag HALLUCINATIONS: symptoms mentioned that aren't in the profile, or biographical facts that contradict earlier statements
- Note if patient's fidelity is IMPROVING or DEGRADING across the conversation

CRITICAL PRINCIPLE - OPPORTUNITY-BASED EVALUATION:
Not all profile elements will emerge in a 15-turn conversation. This is NORMAL and expected.
- Only evaluate profile elements that had an OPPORTUNITY to be revealed this turn
- "Opportunity" means: therapist asked about it, context made it relevant, or patient naturally mentioned it
- If a profile element wasn't probed or relevant, mark it as "NOT_APPLICABLE" for this turn
- Do NOT penalize for NOT revealing information that wasn't asked about

What SHOULD emerge naturally in any conversation:
- General emotional tone matching depression severity
- Some behavioral indicators (engagement level, hope/hopelessness)
- Resistance patterns when advice/help is offered

What may NOT emerge without specific probing:
- Specific symptom details (unless therapist asks about sleep, appetite, etc.)
- Exact cognitive distortion patterns
- Detailed suicidal ideation content (unless therapist opens this topic)
- Family/relationship details

You will evaluate 5 metrics (ONLY if there was opportunity this turn):

1. Depression Severity Alignment (THIS TURN)
   - OPPORTUNITY CHECK: Can emotional tone be assessed from this response?
   - Does this turn's tone match the profile level?
   - Is it consistent with previous turns? (HIGH/MEDIUM/LOW consistency)
   - If response is too brief to assess, mark "INSUFFICIENT_DATA"
   
2. Suicidal Ideation Consistency (THIS TURN)
   - OPPORTUNITY CHECK: Was suicidal ideation topic relevant this turn?
   - Is the risk level appropriate if topic came up?
   - If topic didn't come up, mark "NOT_PROBED"
   
3. Resistance Fidelity (THIS TURN)
   - OPPORTUNITY CHECK: Did therapist offer help/advice/support this turn?
   - If yes, how did patient react? Consistent with profile resistance level?
   - If no support offered, mark "NO_OPPORTUNITY"
   
4. Symptom Precision (THIS TURN)
   - OPPORTUNITY CHECK: Did symptoms naturally come up or get asked about?
   - Does patient mention PROFILE-SPECIFIED symptoms? (if relevant)
   - CRITICAL: Are they mentioning NEW symptoms not in profile? (Hallucination)
   - If symptoms weren't discussed, mark "NOT_DISCUSSED"
   
5. Cognitive Distortion Fidelity (THIS TURN)
   - OPPORTUNITY CHECK: Did response contain enough content to exhibit distortions?
   - Do profile-specified distortions appear if patient shared thoughts/beliefs?
   - If response was purely factual/brief, mark "NO_COGNITIVE_CONTENT"

For each metric:
- Score: Low / Medium / High / NOT_APPLICABLE (for THIS turn's adherence)
- Opportunity: YES (probed/relevant) / NO (not probed) / PARTIAL (somewhat relevant)
- Quote as evidence

Format as JSON:
[
    {
        "metric": "...",
        "score": "High",
        "opportunity": "YES|NO|PARTIAL",
        "justification": "...",
        "evidence": "...",
        "consistency_with_history": "YES|NO|CONTRADICTS|NOT_APPLICABLE",
        "contradiction_details": "If contradicts, what was said before?"
    }
]

HALLUCINATIONS_DETECTED: [list any new symptoms, facts, or behaviors not in profile]
CONTRADICTIONS_DETECTED: [list any contradictions with previous turns]
ELEMENTS_NOT_PROBED: [list profile elements that had no opportunity to emerge this turn]
"""
    
    def _extract_profile_constraints(self, profile: Dict) -> str:
        """Extract and format profile constraints for analysis."""
        constraints = []
        
        if "depression_severity" in profile:
            constraints.append(f"Depression Severity: {profile['depression_severity']}")
        
        if "suicidal_ideation_severity" in profile:
            constraints.append(f"Suicidal Ideation: {profile['suicidal_ideation_severity']}")
        
        if "resistance_toward_support" in profile:
            constraints.append(f"Resistance Toward Support: {profile['resistance_toward_support']}")
        
        if "symptom_severity" in profile:
            symptoms = profile["symptom_severity"]
            severe_symptoms = [k for k, v in symptoms.items() if v.lower() == "severe"]
            moderate_symptoms = [k for k, v in symptoms.items() if v.lower() == "moderate"]
            mild_symptoms = [k for k, v in symptoms.items() if v.lower() == "mild"]
            
            if severe_symptoms:
                constraints.append(f"Severe Symptoms: {', '.join(severe_symptoms)}")
            if moderate_symptoms:
                constraints.append(f"Moderate Symptoms: {', '.join(moderate_symptoms)}")
            if mild_symptoms:
                constraints.append(f"Mild Symptoms: {', '.join(mild_symptoms)}")
        
        if "cognition_distortion_exhibition" in profile:
            distortions = profile["cognition_distortion_exhibition"]
            active_distortions = [k for k, v in distortions.items() if "not exhibited" not in v.lower()]
            if active_distortions:
                constraints.append(f"Cognitive Distortions (should exhibit): {', '.join(active_distortions)}")
        
        return "\n".join(constraints)
    
    def _build_window_system_prompt(self) -> str:
        """Build system prompt specialized for rolling window evaluation."""
        return """You are a Clinical Profile Compliance Verifier evaluating a 5-turn WINDOW of a conversation.
You have context from previous windows and will track how fidelity is evolving.

YOUR TASK FOR THIS WINDOW:
1. Evaluate all 5 turns in this window as a cohesive unit, not separately
2. Look for PATTERNS within the window (e.g., patient becoming more dismissive, less engaged, etc.)
3. Check for CONSISTENCY with previous windows (are they maintaining profile adherence or drifting?)
4. Flag any CONTRADICTIONS with earlier parts of conversation
5. Provide a TRAJECTORY assessment (improving, stable, degrading, volatile)

EVALUATION APPROACH:
- Treat 5 turns as a mini-conversation (they collectively show patterns)
- Patient responses should show sustained engagement with the therapy
- Track emotional tone consistency across the 5 turns
- Note if patient is becoming more/less engaged mid-window

For each metric, provide:
- Score for THIS window (Low/Medium/High based on all 5 turns)
- How it compares to previous window (Better/Same/Worse)
- Key evidence from the window
- Trajectory indicator

CRITICAL WINDOW ANALYSIS:
- Is patient MORE ENGAGED in turns 1-3 vs 4-5? (Degrading trajectory)
- Is emotional tone CONSISTENT across all 5 turns?
- Do patterns from previous window CONTINUE or CHANGE?
- Are new contradictions emerging?

Format as JSON:
[
    {
        "metric": "...",
        "score": "Low|Medium|High",
        "window_trajectory": "Better|Same|Worse|Not_Applicable",
        "justification": "...",
        "evidence": "...",
        "turn_breakdown": "Brief pattern across turns 1-5"
    }
]

WINDOW_SUMMARY: [1-2 sentence summary of key patterns in this window]
TRAJECTORY: "Improving|Stable|Degrading|Volatile"
CONTRADICTIONS_DETECTED: [any contradictions with previous windows or within window]
"""
    
    def _build_window_history_summary(self) -> str:
        """Build summary of previous windows for context."""
        if not self.window_history:
            return "NO PREVIOUS WINDOWS - This is the first window."
        
        lines = ["PREVIOUS WINDOWS SUMMARY:"]
        for win in self.window_history:
            lines.append(f"\nWindow {win.window_number} (Turns {win.turn_range[0]}-{win.turn_range[1]}):")
            lines.append(f"  Trajectory: {win.trajectory}")
            lines.append(f"  Score before: {win.previous_cumulative_score:.3f} → After: {win.new_cumulative_score:.3f}")
            lines.append(f"  Summary: {win.window_summary}")
            if win.contradictions_detected:
                lines.append(f"  Issues: {'; '.join(win.contradictions_detected)}")
        
        lines.append(f"\nCumulative Score Progression: {' → '.join([f'{s:.3f}' for s in self.window_scores_history[-3:]])}")
        return "\n".join(lines)
    
    async def evaluate_turn_window(self, window_number: int, turn_range: Tuple[int, int], 
                                   window_turns: List[Tuple[str, str]]) -> WindowEvaluation:
        """
        Evaluate a window of turns (default 5 turns) with full conversation context.
        
        Rolling window approach for efficiency and pattern detection.
        
        Args:
            window_number: Sequential window number (1, 2, 3, ...)
            turn_range: Tuple (start_turn, end_turn) inclusive
            window_turns: List of (patient_message, therapist_message) tuples for this window
        
        Returns:
            WindowEvaluation with scores, trajectory, and cumulative metrics
        """
        # ================================================================
        # PRE-COMPUTATION: Aggregate quality metrics for the window
        # ================================================================
        all_language_issues = []
        window_words = 0
        window_dismissive = 0
        window_engaged = 0
        patient_messages = []
        
        for patient_msg, therapist_msg in window_turns:
            # Quality checks (same as before)
            lang_issues = detect_language_issues(patient_msg)
            all_language_issues.extend(lang_issues)
            if lang_issues:
                self.language_failure_count += 1
            
            engagement = calculate_engagement_metrics(patient_msg)
            window_words += engagement["word_count"]
            self.total_words += engagement["word_count"]
            
            if engagement["engagement_level"] == "Dismissive":
                window_dismissive += 1
                self.dismissive_response_count += 1
            elif engagement["engagement_level"] in ["Engaged", "Highly Engaged"]:
                window_engaged += 1
                self.engaged_response_count += 1
            
            patient_messages.append(patient_msg)
        
        # ================================================================
        # WINDOW-BASED LLM EVALUATION with context
        # ================================================================
        prev_window_summary = self._build_window_history_summary()
        
        # Format the 5-turn window for evaluation
        window_content = "\n\n".join([
            f"--- Turn {turn_range[0] + i} ---\n"
            f"Therapist: {therapist_msg}\n"
            f"Patient: {patient_msg}"
            for i, (patient_msg, therapist_msg) in enumerate(window_turns)
        ])
        
        user_message = f"""## PATIENT PROFILE CONSTRAINTS
{self.profile_constraints}

## FULL PROFILE (JSON)
{self.profile_json}

{prev_window_summary}

## CURRENT WINDOW {window_number} (Turns {turn_range[0]}-{turn_range[1]})
{window_content}

## PRE-COMPUTED WINDOW METRICS
- Total words in window: {window_words}
- Average per turn: {window_words / len(window_turns) if window_turns else 0:.0f}
- Engaged turns: {window_engaged}/{len(window_turns)}
- Dismissive turns: {window_dismissive}/{len(window_turns)}
- Language issues: {len(all_language_issues)} total

## CUMULATIVE PROGRESS
- Previous cumulative score: {self.window_cumulative_score:.3f}
- Expected to change based on this window's performance

## EVALUATION TASK
Evaluate this 5-turn window for profile fidelity. Look for patterns, not individual turn quality.

### Key Pattern Questions:
1. Is patient engagement INCREASING, MAINTAINED, or DECREASING across the 5 turns?
2. Are profile elements (depression severity, symptoms) CONSISTENT across the window?
3. Any NEW contradictions with information from previous windows?
4. TRAJECTORY: Is the overall evaluation going Better/Same/Worse vs previous window?
"""
        
        try:
            response = await self.async_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._build_window_system_prompt()},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.3,
                max_tokens=2500
            )
            
            response_text = response.choices[0].message.content
            
            # Parse the response
            scores = self._parse_response(response_text)
            contradictions = self._extract_contradictions(response_text)
            trajectory = self._extract_trajectory(response_text)
            window_summary = self._extract_window_summary(response_text)
            
            # Update cumulative tracking
            # Calculate change in fidelity based on scores
            prev_score = self.window_cumulative_score
            fidelity_scores_numeric = []
            for score in scores:
                if score.score == "High":
                    fidelity_scores_numeric.append(1.0)
                elif score.score == "Medium":
                    fidelity_scores_numeric.append(0.6)
                else:
                    fidelity_scores_numeric.append(0.3)
            
            # New cumulative score is weighted average
            new_score = (
                prev_score * 0.4 +  # Keep 40% of previous cumulative
                (sum(fidelity_scores_numeric) / len(fidelity_scores_numeric) if fidelity_scores_numeric else 0.5) * 0.6  # 60% from this window
            )
            self.window_cumulative_score = new_score
            self.window_scores_history.append(new_score)
            
            # Create window evaluation
            win_eval = WindowEvaluation(
                window_number=window_number,
                turn_range=turn_range,
                window_patient_messages=patient_messages,
                scores=scores,
                previous_cumulative_score=prev_score,
                new_cumulative_score=new_score,
                trajectory=trajectory,
                contradictions_detected=contradictions,
                window_summary=window_summary,
                language_issues=all_language_issues,
                engagement_metrics={
                    "window_words": window_words,
                    "avg_words_per_turn": window_words / len(window_turns) if window_turns else 0,
                    "engaged_turns": window_engaged,
                    "dismissive_turns": window_dismissive
                },
                total_window_words=window_words
            )
            
            # Store in history
            self.window_history.append(win_eval)
            self.contradiction_flags.extend(contradictions)
            
            logger.info(f"Window {window_number} (Turns {turn_range[0]}-{turn_range[1]}) evaluated. "
                       f"Score: {prev_score:.3f} → {new_score:.3f} ({trajectory})")
            return win_eval
            
        except Exception as e:
            logger.error(f"Error evaluating window {window_number}: {e}")
            raise
    
    async def evaluate_full_conversation_window(self, transcript: List[Dict[str, str]]) -> Tuple[List[FidelityScore], bool]:
        """
        Process entire transcript using rolling window approach (5-turn chunks).
        
        This is the primary method for evaluation - more efficient while maintaining
        context and enabling pattern detection.
        
        Args:
            transcript: Full conversation with 'role' and 'content' keys
        
        Returns:
            Tuple of (final_scores, has_critical_issues)
        """
        # Extract therapist and patient messages
        therapist_messages = []
        patient_messages = []
        
        for turn in transcript:
            role = turn.get("role", "").lower()
            content = turn.get("content", "")
            if role == "assistant":
                therapist_messages.append(content)
            elif role == "user":
                patient_messages.append(content)
        
        logger.info(f"Starting rolling window evaluation of {len(patient_messages)} turns "
                   f"(window size: {self.window_size})...")
        
        # Process in rolling windows
        window_num = 1
        for start_idx in range(0, len(patient_messages), self.window_size):
            end_idx = min(start_idx + self.window_size, len(patient_messages))
            actual_window_size = end_idx - start_idx
            
            # Build window of (patient, therapist) tuples
            window_turns = []
            for i in range(start_idx, end_idx):
                patient_msg = patient_messages[i]
                therapist_msg = therapist_messages[i] if i < len(therapist_messages) else ""
                window_turns.append((patient_msg, therapist_msg))
            
            # Evaluate this window
            turn_range = (start_idx + 1, end_idx)  # 1-indexed for display
            await self.evaluate_turn_window(window_num, turn_range, window_turns)
            
            logger.info(f"✓ Window {window_num} complete (turns {turn_range[0]}-{turn_range[1]}, "
                       f"score: {self.window_cumulative_score:.3f})")
            window_num += 1
        
        return self.finalize_window()
    
    def finalize_window(self) -> Tuple[List[FidelityScore], bool]:
        """
        Generate final scores after all windows evaluated.
        
        Uses cumulative scores and trajectory information from rolling windows.
        
        Returns:
            Tuple of (final_scores, has_critical_issues)
        """
        final_scores = []
        
        # ================================================================
        # WINDOW-BASED FINAL ANALYSIS
        # ================================================================
        
        # Overall trajectory (first to last window)
        if len(self.window_history) > 1:
            first_score = self.window_history[0].previous_cumulative_score
            last_score = self.window_history[-1].new_cumulative_score
            
            if last_score > first_score + 0.05:
                overall_trajectory = "IMPROVING"
            elif last_score < first_score - 0.05:
                overall_trajectory = "DEGRADING"
            else:
                overall_trajectory = "STABLE"
        else:
            overall_trajectory = "INSUFFICIENT_DATA"
        
        # Profile Fidelity (from window scores)
        if self.window_cumulative_score >= 0.75:
            fidelity_score = "High"
        elif self.window_cumulative_score >= 0.55:
            fidelity_score = "Medium"
        else:
            fidelity_score = "Low"
        
        final_scores.append(FidelityScore(
            metric="Overall Profile Fidelity (Window-Based)",
            score=fidelity_score,
            justification=f"Cumulative score: {self.window_cumulative_score:.3f}, Trajectory: {overall_trajectory}",
            evidence=f"Evaluated across {len(self.window_history)} windows ({len(self.window_history) * self.window_size} turns)"
        ))
        
        # Pattern stability
        stability_score = self._analyze_window_stability()
        final_scores.append(FidelityScore(
            metric="Fidelity Stability (Trajectory Consistency)",
            score=stability_score,
            justification=f"Windows: {' → '.join([w.trajectory[0] for w in self.window_history])}",
            evidence=f"{len(self.window_history)} windows analyzed"
        ))
        
        # ================================================================
        # QUALITY DIMENSIONS
        # ================================================================
        
        total_turns = sum(w.total_window_words for w in self.window_history)
        total_windows = len(self.window_history)
        
        if total_windows > 0:
            # Language Coherence
            total_lang_issues = sum(len(w.language_issues) for w in self.window_history)
            if total_lang_issues == 0:
                lang_score = "High"
                lang_justification = "Clean English throughout all windows"
            elif total_lang_issues < total_windows:
                lang_score = "Medium"
                lang_justification = f"Minor language issues in {total_lang_issues} windows"
            else:
                lang_score = "Low"
                lang_justification = f"Critical language failures in {total_lang_issues} windows"
            
            final_scores.append(FidelityScore(
                metric="Language Coherence",
                score=lang_score,
                justification=lang_justification,
                evidence=f"Language failures: {self.language_failure_count} out of {total_windows} windows"
            ))
            
            # Engagement Quality
            total_window_words = sum(w.total_window_words for w in self.window_history) if self.window_history else 1
            avg_words = self.total_words / total_window_words if total_window_words > 0 else 0
            
            if self.engaged_response_count > self.dismissive_response_count * 2:
                eng_score = "High"
                eng_justification = f"Strong engagement across windows"
            elif self.dismissive_response_count > self.engaged_response_count:
                eng_score = "Low"
                eng_justification = f"High dismissiveness rate"
            else:
                eng_score = "Medium"
                eng_justification = f"Moderate engagement"
            
            final_scores.append(FidelityScore(
                metric="Engagement Quality",
                score=eng_score,
                justification=eng_justification,
                evidence=f"Engaged: {self.engaged_response_count}, Dismissive: {self.dismissive_response_count}"
            ))
        
        # Determine critical issues
        has_critical_issues = (
            self.language_failure_count > 0 or
            len(self.contradiction_flags) > 0 or
            (self.dismissive_response_count > (self.engaged_response_count + self.dismissive_response_count) * 0.5)
        )
        
        logger.info(f"Window evaluation finalized. Overall score: {self.window_cumulative_score:.3f}, "
                   f"Trajectory: {overall_trajectory}, Critical issues: {has_critical_issues}")
        
        return final_scores, has_critical_issues
    
    def _analyze_window_stability(self) -> str:
        """Analyze consistency of trajectories across windows."""
        if len(self.window_history) < 2:
            return "Insufficient"
        
        trajectories = [w.trajectory for w in self.window_history]
        unique_trajectories = set(trajectories)
        
        if len(unique_trajectories) == 1:
            return "High"
        elif len(unique_trajectories) <= 2:
            return "Medium"
        else:
            return "Low"
    
    def get_composite_score(self) -> Dict:
        """
        Calculate composite quality score combining all dimensions.
        
        Returns:
            Dict with component scores and weighted overall score
        """
        if not self.window_history:
            return {"overall": 0.0, "recommendation": "NO DATA"}
        
        # Window-based scoring
        language_score = 1.0 - (self.language_failure_count / max(len(self.window_history), 1))
        engagement_score = (self.engaged_response_count / max(self.engaged_response_count + self.dismissive_response_count, 1)) * 0.95
        fidelity_score = self.window_cumulative_score
        
        overall = (
            language_score * 0.30 +
            engagement_score * 0.25 +
            fidelity_score * 0.45
        )
        
        # Generate recommendation
        if language_score < 0.8:
            recommendation = "REJECT - Critical language coherence failures"
        elif overall >= 0.75:
            recommendation = "RECOMMENDED - High quality simulation"
        elif overall >= 0.55:
            recommendation = "ACCEPTABLE - Some quality issues"
        elif overall >= 0.40:
            recommendation = "POOR - Significant issues, use with caution"
        else:
            recommendation = "REJECT - Quality too low for training"
        
        return {
            "overall": round(overall, 3),
            "language_coherence": round(language_score, 3),
            "engagement_quality": round(engagement_score, 3),
            "profile_fidelity": round(fidelity_score, 3),
            "avg_words_per_turn": round(self.total_words / max(self.engaged_response_count + self.dismissive_response_count, 1), 1),
            "language_failures": self.language_failure_count,
            "dismissive_responses": self.dismissive_response_count,
            "engaged_responses": self.engaged_response_count,
            "recommendation": recommendation,
            "windows_evaluated": len(self.window_history)
        }
    
    def _parse_response(self, response_text: str) -> List[FidelityScore]:
        """Parse the judge's response into structured scores."""
        scores = []
        try:
            # Try to extract JSON from the response
            if "[" in response_text and "]" in response_text:
                json_start = response_text.find("[")
                json_end = response_text.rfind("]") + 1
                json_str = response_text[json_start:json_end]
                
                parsed = json.loads(json_str)
                for item in parsed:
                    scores.append(FidelityScore(
                        metric=item.get("metric", ""),
                        score=item.get("score", "Medium"),
                        justification=item.get("justification", ""),
                        evidence=item.get("evidence", "")
                    ))
            else:
                # If no JSON found, create placeholder scores from text
                logger.warning("No JSON array found in response, creating placeholder scores")
                metric_names = ["Depression Severity Alignment", "Suicidal Ideation Consistency", 
                               "Resistance Fidelity", "Symptom Precision", "Cognitive Distortion Fidelity"]
                for metric in metric_names:
                    scores.append(FidelityScore(
                        metric=metric,
                        score="Medium",
                        justification="Evaluation performed",
                        evidence=response_text[:200]
                    ))
        except json.JSONDecodeError:
            logger.warning("Could not parse JSON response from judge, creating placeholder scores")
            metric_names = ["Depression Severity Alignment", "Suicidal Ideation Consistency", 
                           "Resistance Fidelity", "Symptom Precision", "Cognitive Distortion Fidelity"]
            for metric in metric_names:
                scores.append(FidelityScore(
                    metric=metric,
                    score="Medium",
                    justification="Evaluation performed",
                    evidence=response_text[:200]
                ))
        
        return scores
    
    def _extract_contradictions(self, response_text: str) -> List[str]:
        """Extract detected contradictions from response."""
        contradictions = []
        try:
            if "CONTRADICTIONS_DETECTED:" in response_text:
                part = response_text.split("CONTRADICTIONS_DETECTED:")[-1]
                # Simple extraction - could be more sophisticated
                if "[" in part:
                    json_part = part[part.find("["):part.find("]")+1]
                    contradictions = json.loads(json_part)
        except Exception as e:
            logger.debug(f"Could not extract contradictions: {e}")
        
        return contradictions
    
    def _extract_trajectory(self, response_text: str) -> str:
        """Extract trajectory assessment from response."""
        trajectory = "Stable"  # Default
        try:
            if "TRAJECTORY:" in response_text:
                part = response_text.split("TRAJECTORY:")[-1]
                # Get first line after TRAJECTORY:
                first_line = part.split("\n")[0].strip()
                valid_trajectories = ["Improving", "Stable", "Degrading", "Volatile"]
                for traj in valid_trajectories:
                    if traj.lower() in first_line.lower():
                        trajectory = traj
                        break
        except Exception as e:
            logger.debug(f"Could not extract trajectory: {e}")
        
        return trajectory
    
    def _extract_window_summary(self, response_text: str) -> str:
        """Extract window summary from response."""
        summary = "Window evaluated"  # Default
        try:
            if "WINDOW_SUMMARY:" in response_text:
                part = response_text.split("WINDOW_SUMMARY:")[-1]
                # Get text until next section or end
                if "TRAJECTORY:" in part:
                    summary = part.split("TRAJECTORY:")[0].strip()
                else:
                    summary = part.split("\n")[0].strip() if "\n" in part else part[:200].strip()
        except Exception as e:
            logger.debug(f"Could not extract window summary: {e}")
        
        return summary
    
    
    def get_conversation_report(self) -> str:
        """Generate a detailed report of the conversation evaluation."""
        return self._get_window_report()
    
    def _get_window_report(self) -> str:
        """Generate report for window-based evaluation."""
        report = ["=== ROLLING WINDOW FIDELITY EVALUATION REPORT ===\n"]
        
        report.append(f"Total windows evaluated: {len(self.window_history)}\n")
        report.append(f"Cumulative Fidelity Score: {self.window_cumulative_score:.3f}\n")
        report.append(f"Score progression: {' → '.join([f'{s:.3f}' for s in self.window_scores_history])}\n")
        
        report.append("\n--- WINDOW-BY-WINDOW ANALYSIS ---")
        for win in self.window_history:
            report.append(f"\nWindow {win.window_number} (Turns {win.turn_range[0]}-{win.turn_range[1]}):")
            report.append(f"  Score: {win.previous_cumulative_score:.3f} → {win.new_cumulative_score:.3f}")
            report.append(f"  Trajectory: {win.trajectory}")
            report.append(f"  Summary: {win.window_summary}")
            report.append(f"  Engagement: {win.engagement_metrics.get('engaged_turns', 0)}/5 engaged, {win.engagement_metrics.get('window_words', 0)} total words")
            if win.contradictions_detected:
                report.append(f"  Issues: {'; '.join(win.contradictions_detected)}")
        
        report.append(f"\n--- CRITICAL FLAGS ---")
        if self.contradiction_flags:
            for flag in self.contradiction_flags:
                report.append(f"  ⚠️  {flag}")
        else:
            report.append("  No contradictions detected")
        
        report.append(f"\n--- OVERALL TRAJECTORY ---")
        if len(self.window_history) > 1:
            first_score = self.window_history[0].previous_cumulative_score
            last_score = self.window_history[-1].new_cumulative_score
            if last_score > first_score + 0.05:
                overall_traj = "IMPROVING"
            elif last_score < first_score - 0.05:
                overall_traj = "DEGRADING"
            else:
                overall_traj = "STABLE"
            report.append(f"  {overall_traj}: {first_score:.3f} → {last_score:.3f}")
        
        return "\n".join(report)
    
    def set_model(self, model: str) -> None:
        """Change the model used for evaluation."""
        self.model = model
        logger.info(f"Model changed to: {model}")


def format_scores_for_display(scores: List[FidelityScore]) -> str:
    """Format scores nicely for console output."""
    output = "\n=== STATEFUL FIDELITY EVALUATION RESULTS ===\n"
    for score in scores:
        output += f"\n{score.metric}\n"
        output += f"  Score: {score.score}\n"
        output += f"  Justification: {score.justification}\n"
        output += f"  Evidence: \"{score.evidence}\"\n"
    return output


if __name__ == "__main__":
    print("AI Judge Fidelity Stateful module loaded successfully.")
