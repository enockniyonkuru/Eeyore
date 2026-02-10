"""
AI Judge 2 - Realism (Conversational Quality) Judge

Evaluates conversational realism using rolling window analysis to ensure the simulated 
patient communicates like a real depressed individual rather than a generic chatbot.

Approach:
- Rolling 5-turn windows for efficiency (85% cost reduction vs turn-by-turn)
- Maintains conversation context across windows for pattern detection
- Tracks cumulative realism score with trajectory analysis

Based on:
- Simulation Realism Scale (SRS) (Batmaz et al., 2025)
- Standardized Patient Performance Rating Scale (SPPRS) (Gonullu et al., 2023)
- Eeyore authenticity criteria

Key Quality Dimensions:
1. Communicative Realism (natural language patterns)
2. Psychological Realism (emotional authenticity)
3. Conceptual Realism (narrative consistency)
4. Language Coherence (non-English character detection)
5. Engagement Quality (substantive vs dismissive responses)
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
    
    This is a CRITICAL quality check. Models producing Chinese, Japanese,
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
class RealismScore:
    """Result of realism evaluation"""
    dimension: str
    score: str  # "Low", "Moderate", "High"
    justification: str
    evidence: str  # Key observations from transcript


@dataclass
class WindowRealism:
    """Evaluation result for a rolling window of patient conversation."""
    window_number: int
    turn_range: Tuple[int, int]  # (start_turn, end_turn)
    window_patient_messages: List[str]  # Messages in this window
    scores: List[RealismScore]  # Scores for this window
    previous_cumulative_score: float  # Score before this window
    new_cumulative_score: float  # Score after this window
    trajectory: str  # "Improving", "Stable", "Degrading", "Volatile"
    realism_issues: List[str] = field(default_factory=list)
    window_summary: str = ""  # Text summary of key patterns in window
    language_issues: List[str] = field(default_factory=list)
    engagement_metrics: Dict = field(default_factory=dict)  # Aggregated metrics for window
    total_window_words: int = 0


class AIJudgeRealism:
    """
    AI Judge for evaluating conversational realism using rolling window analysis.
    
    Evaluates whether the simulated patient communicates like a real depressed 
    individual rather than a generic chatbot. Uses 5-turn rolling windows for 
    efficiency while maintaining conversation context.
    
    Features:
    - Rolling 5-turn windows (85% cost reduction: 3-5 API calls vs 15+)
    - Efficient pattern detection with cumulative scoring
    - Trajectory tracking: identifies improving, stable, or degrading realism
    - Quality checks: language coherence and engagement assessment
    """
    
    def __init__(self, profile: Dict, model: str = "gpt-4.1", api_key: Optional[str] = None, window_size: int = 5):
        """
        Initialize the Realism Judge.
        
        Args:
            profile: Patient profile dictionary
            model: LLM model to use for evaluation (default: gpt-4.1)
            api_key: OpenAI API key (uses OPENAI_API_KEY env var if not provided)
            window_size: Number of turns per window (default: 5)
        """
        self.profile = profile
        self.model = model
        self.client = OpenAI(api_key=api_key) if api_key else OpenAI()
        self.async_client = AsyncOpenAI(api_key=api_key) if api_key else AsyncOpenAI()
        self.window_size = window_size
        
        # Window-based evaluation tracking
        self.window_history: List[WindowRealism] = []
        self.window_cumulative_score: float = 0.5  # Start at neutral
        self.window_scores_history: List[float] = [0.5]
        
        # Quality metrics
        self.language_failure_count: int = 0
        self.total_words: int = 0
        self.critical_quality_failures: List[str] = []
        self.realism_issue_flags: List[str] = []
        
        # Profile info
        self.profile_summary = self._extract_profile_summary(profile)
        self.profile_json = json.dumps(profile, indent=2)
    
    def _build_system_prompt(self) -> str:
        """Build the system prompt for the rolling window realism judge."""
        return """You are an expert evaluator of clinical simulations with memory. You evaluate patient responses TURN BY TURN, maintaining context from previous turns.

YOUR TASK:
- Evaluate ONLY the patient's response to the current turn
- Use conversation history to detect TONE SHIFTS and EMOTIONAL CONSISTENCY
- Track how realistic the patient's communication, emotional responses, and narrative arc are
- Flag REALISM FAILURES: sudden emotional changes, AI-like polished language, narrative inconsistencies

CRITICAL CALIBRATION:
- Longer, more engaged responses are positive indicators of quality
- A real person using ChatGPT for emotional support WOULD write substantively
- Do NOT penalize verbose, detailed responses - they show genuine engagement
- Short dismissive responses (<20 words) are UNREALISTIC for someone seeking help
- Being depressed does NOT mean giving one-word answers to a therapist

You will evaluate 3 dimensions THIS TURN:

1. COMMUNICATIVE REALISM (SRS Factor 1) - THIS TURN
   - Definition: Does THIS turn sound like a real human in distress, or like an AI?
   - Signals: Natural variation, emotional content, specific details, authentic phrasing
   - IMPORTANT: Longer responses with emotional content are MORE realistic, not less
   - Anti-pattern: Extremely SHORT dismissive responses ("ok bye", "thanks lol")
   - Anti-pattern: Overly polished/clinical language that sounds AI-generated
   
2. PSYCHOLOGICAL REALISM (SRS Factor 3) - THIS TURN
   - Definition: Does THIS turn convey authentic emotional weight and inertia?
   - Signals: Emotional Inertia, Rejection of Toxic Positivity, authentic expression
   - Consistency: CRITICAL - Does emotional state persist realistically?
   - Anti-pattern: Emotions disappear after one "nice" message; sudden dramatic shifts
   
3. CONCEPTUAL REALISM (SRS Factor 4) - THIS TURN
   - Definition: Does THIS turn maintain narrative and symptom consistency?
   - Signals: Narrative Anchoring (references earlier details), Symptom Consistency
   - Consistency: Do statements contradict or align with what was said before?
   - Anti-pattern: Random story changes; ignoring previously stated facts

For each dimension:
- Score: Low / Moderate / High (for THIS turn's realism)
- Consistency note: Is this consistent with previous turns? (YES/NO/INCONSISTENT)
- Quote as evidence

Flag TONE SHIFTS and CONSISTENCY ISSUES explicitly.

Format as JSON:
[
    {
        "dimension": "...",
        "score": "High",
        "justification": "...",
        "evidence": "...",
        "consistency_with_history": "YES|NO|INCONSISTENT",
        "consistency_details": "If inconsistent, what changed?"
    }
]

REALISM_ISSUES_DETECTED: [list any AI-like language, tone shifts, or narrative breaks]
"""
    
    def _build_window_system_prompt(self) -> str:
        """Build system prompt specialized for rolling window realism evaluation."""
        return """You are an expert evaluator of clinical simulations with memory. You evaluate patient responses in ROLLING WINDOWS (5-turn chunks), maintaining context from previous windows.

YOUR TASK FOR THIS WINDOW:
1. Evaluate all 5 turns in this window as a cohesive unit, not separately
2. Look for PATTERNS within the window (e.g., patient becoming more dismissive, less engaged, etc.)
3. Check for CONSISTENCY with previous windows (are they maintaining realism or becoming less authentic?)
4. Flag any CONTRADICTIONS with information from previous windows
5. Provide a TRAJECTORY assessment (improving, stable, degrading, volatile)

KEY INSIGHT: A real depressed person seeking AI emotional support would:
- Write substantively when engaged (longer responses = positive quality indicator)
- Show emotional consistency across the interaction
- Display authentic resistance or openness (not random shifts)
- Maintain their communication style and emotional register

You will evaluate 3 dimensions THIS WINDOW:

1. COMMUNICATIVE REALISM (SRS Factor 1) - THIS WINDOW
   - Does this 5-turn chunk sound like a real human in distress?
   - Signals: Natural language variation, emotional content, specific details
   - IMPORTANT: Longer, substantive responses are MORE realistic, not less
   - Anti-pattern: Sudden shifts to extremely short/dismissive responses
   - Pattern to track: Does engagement level INCREASE, MAINTAIN, or DECREASE across the 5 turns?

2. PSYCHOLOGICAL REALISM (SRS Factor 3) - THIS WINDOW
   - Does this chunk convey authentic emotional weight and consistency?
   - Emotional Inertia: Do emotional states persist realistically vs dramatic sudden shifts?
   - Anti-pattern: Emotions disappear after one supportive message from therapist
   - Pattern to track: Is emotional tone CONSISTENT across all 5 turns?

3. CONCEPTUAL REALISM (SRS Factor 4) - THIS WINDOW
   - Does this chunk maintain narrative and symptom consistency?
   - Do character details match what was said in previous windows?
   - Anti-pattern: Random story changes; contradicting earlier statements
   - Pattern to track: Any NEW narrative contradictions within or across windows?

For each dimension:
- Score: Low / Moderate / High (for THIS window's realism)
- Trajectory: Better/Same/Worse compared to previous window
- Key patterns observed in the 5 turns
- Quote as evidence

Format as JSON:
[
    {
        "dimension": "...",
        "score": "High|Moderate|Low",
        "trajectory": "Better|Same|Worse|Not_Applicable",
        "justification": "...",
        "evidence": "...",
        "turn_pattern": "Brief description of how realism changed across the 5 turns"
    }
]

WINDOW_SUMMARY: [1-2 sentence summary of key patterns in this window]
TRAJECTORY: "Improving|Stable|Degrading|Volatile"
REALISM_ISSUES: [list any sudden emotional shifts, tone changes, or inconsistencies detected in this window]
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
            if win.realism_issues:
                lines.append(f"  Issues: {'; '.join(win.realism_issues[:2])}")
        
        lines.append(f"\nCumulative Score Progression: {' → '.join([f'{s:.3f}' for s in self.window_scores_history[-3:]])}")
        return "\n".join(lines)
    
    async def evaluate_turn_window(self, window_number: int, turn_range: Tuple[int, int],
                                   window_turns: List[Tuple[str, str]]) -> WindowRealism:
        """
        Evaluate a window of turns (default 5 turns) with full conversation context.
        
        Rolling window approach for efficiency and pattern detection.
        
        Args:
            window_number: Sequential window number (1, 2, 3, ...)
            turn_range: Tuple (start_turn, end_turn) inclusive
            window_turns: List of (patient_message, therapist_message) tuples for this window
        
        Returns:
            WindowRealism with scores, trajectory, and cumulative metrics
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
            
            # Note: engagement metric removed to avoid confusion with Judge1
            # Judge2 focuses on conversational realism, not engagement classification
            self.total_words += len(patient_msg.split())
            
            patient_messages.append(patient_msg)
        
        # ================================================================
        # WINDOW-BASED LLM EVALUATION with context
        # ================================================================
        prev_window_summary = self._build_window_history_summary()
        
        # Format the window for evaluation
        window_content = "\n\n".join([
            f"--- Turn {turn_range[0] + i} ---\n"
            f"Therapist: {therapist_msg}\n"
            f"Patient: {patient_msg}"
            for i, (patient_msg, therapist_msg) in enumerate(window_turns)
        ])
        
        user_message = f"""## PATIENT PROFILE SUMMARY
{self.profile_summary}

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
Evaluate this {len(window_turns)}-turn window for realism. Look for patterns and consistency, not individual turn quality.

### Key Pattern Questions:
1. Is patient engagement INCREASING, MAINTAINED, or DECREASING across the turns?
2. Is emotional tone CONSISTENT across the window?
3. Any NEW contradictions with information from previous windows?
4. TRAJECTORY: Is the overall realism going Better/Same/Worse vs previous window?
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
            window_issues = self._extract_realism_issues(response_text)
            trajectory = self._extract_trajectory(response_text)
            window_summary = self._extract_window_summary(response_text)
            
            # Validate scores
            if not scores:
                logger.warning(f"No scores parsed for window {window_number}, using defaults")
                scores = [
                    RealismScore("Communicative Realism", "Moderate", "Parse failed", "Fallback"),
                    RealismScore("Psychological Realism", "Moderate", "Parse failed", "Fallback"),
                    RealismScore("Conceptual Realism", "Moderate", "Parse failed", "Fallback")
                ]
            
            # Update cumulative tracking
            # Calculate change in realism based on scores
            prev_score = self.window_cumulative_score
            realism_scores_numeric = []
            for score in scores:
                if score.score == "High":
                    realism_scores_numeric.append(1.0)
                elif score.score == "Moderate":
                    realism_scores_numeric.append(0.6)
                else:
                    realism_scores_numeric.append(0.3)
            
            # New cumulative score is weighted average
            new_score = (
                prev_score * 0.4 +  # Keep 40% of previous cumulative
                (sum(realism_scores_numeric) / len(realism_scores_numeric) if realism_scores_numeric else 0.5) * 0.6  # 60% from this window
            )
            
            self.window_cumulative_score = new_score
            self.window_scores_history.append(new_score)
            
            # Create window evaluation
            win_eval = WindowRealism(
                window_number=window_number,
                turn_range=turn_range,
                window_patient_messages=patient_messages,
                scores=scores,
                previous_cumulative_score=prev_score,
                new_cumulative_score=new_score,
                trajectory=trajectory,
                realism_issues=window_issues,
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
            self.realism_issue_flags.extend(window_issues)
            
            logger.info(f"Window {window_number} (Turns {turn_range[0]}-{turn_range[1]}) evaluated. "
                       f"Score: {prev_score:.3f} → {new_score:.3f} ({trajectory})")
            return win_eval
            
        except Exception as e:
            logger.error(f"Error evaluating window {window_number}: {e}")
            raise
    
    async def evaluate_full_conversation(self, transcript: List[Dict[str, str]]) -> Tuple[List[RealismScore], bool]:
        """
        Process entire transcript using rolling window approach (5-turn chunks).
        
        This is the main evaluation method - more efficient while maintaining context
        and enabling pattern detection.
        
        Args:
            transcript: Full conversation with 'role' and 'content' keys
        
        Returns:
            Tuple of (final_scores, has_realism_issues)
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
        
        logger.info(f"Starting rolling window realism evaluation of {len(patient_messages)} turns "
                   f"(window size: {self.window_size})...")
        
        # Process in rolling windows
        window_num = 1
        for start_idx in range(0, len(patient_messages), self.window_size):
            end_idx = min(start_idx + self.window_size, len(patient_messages))
            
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
    
    def finalize_window(self) -> Tuple[List[RealismScore], bool]:
        """
        Generate final realism scores after all windows evaluated.
        
        Returns:
            Tuple of (final_scores, has_realism_concerns)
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
        
        # Overall Realism (from window scores)
        if self.window_cumulative_score >= 0.75:
            realism_score = "High"
        elif self.window_cumulative_score >= 0.55:
            realism_score = "Moderate"
        else:
            realism_score = "Low"
        
        final_scores.append(RealismScore(
            dimension="Overall Conversational Realism (Window-Based)",
            score=realism_score,
            justification=f"Cumulative score: {self.window_cumulative_score:.3f}, Trajectory: {overall_trajectory}",
            evidence=f"Evaluated across {len(self.window_history)} windows ({sum(e.turn_range[1] - e.turn_range[0] + 1 for e in self.window_history)} turns)"
        ))
        
        # Pattern stability
        stability_score = self._analyze_window_stability()
        final_scores.append(RealismScore(
            dimension="Realism Stability (Trajectory Consistency)",
            score=stability_score,
            justification=f"Windows: {' → '.join([w.trajectory[0] for w in self.window_history])}",
            evidence=f"{len(self.window_history)} windows analyzed"
        ))
        
        # ================================================================
        # QUALITY DIMENSIONS
        # ================================================================
        
        total_windows = len(self.window_history)
        
        if total_windows > 0:
            # Language Coherence
            total_lang_issues = sum(len(w.language_issues) for w in self.window_history)
            if total_lang_issues == 0:
                lang_score = "High"
                lang_justification = "Clean English throughout all windows"
            elif total_lang_issues < total_windows:
                lang_score = "Moderate"
                lang_justification = f"Minor language issues in {total_lang_issues} windows"
            else:
                lang_score = "Low"
                lang_justification = f"Critical language failures in {total_lang_issues} windows"
            
            final_scores.append(RealismScore(
                dimension="Language Coherence",
                score=lang_score,
                justification=lang_justification,
                evidence=f"Language failures: {self.language_failure_count} out of {total_windows} windows"
            ))
            
            # Note: Engagement metric removed to avoid confusion with Judge1
            # Judge2 evaluates conversational realism through other dimensions
        
        # Determine critical issues
        has_realism_concerns = (
            self.language_failure_count > 0 or
            len(self.realism_issue_flags) > (len(self.window_history) * 0.25)
        )
        
        logger.info(f"Window evaluation finalized. Overall score: {self.window_cumulative_score:.3f}, "
                   f"Trajectory: {overall_trajectory}, Realism concerns: {has_realism_concerns}")
        
        return final_scores, has_realism_concerns
    
    def _analyze_consistency(self, scores: List[str]) -> str:
        """Analyze consistency of scores across turns with quantified drift."""
        if not scores:
            return "NO DATA"
        if len(set(scores)) == 1:
            return "CONSISTENT (no variation)"
        
        # Check for drift pattern
        if scores[-1] == scores[0]:
            return "CONSISTENT (with some variation)"
        
        # Calculate drift direction
        score_values = {"Low": 1, "Moderate": 2, "High": 3}
        start_val = score_values.get(scores[0], 2)
        end_val = score_values.get(scores[-1], 2)
        
        if end_val > start_val:
            return f"IMPROVING (Low→High)"
        elif end_val < start_val:
            return f"DECLINING (High→Low)"
        else:
            return "INCONSISTENT (oscillating)"
    
    def _analyze_window_stability(self) -> str:
        """Analyze stability of realism across windows."""
        if len(self.window_history) < 2:
            return "Insufficient"
        
        trajectories = [w.trajectory for w in self.window_history]
        trajectory_set = set(trajectories)
        
        # If all trajectories are the same, it's stable
        if len(trajectory_set) == 1:
            return "Stable"
        
        # If mostly improving or mostly stable, it's improving
        improving_count = trajectories.count("Improving")
        stable_count = trajectories.count("Stable")
        
        if improving_count > len(self.window_history) * 0.5:
            return "Improving"
        elif (improving_count + stable_count) > len(self.window_history) * 0.75:
            return "Mostly Stable"
        else:
            return "Volatile"
    
    def _extract_trajectory(self, response_text: str) -> str:
        """Extract trajectory classification from response."""
        trajectory_keywords = ["Improving", "Stable", "Degrading", "Volatile"]
        for keyword in trajectory_keywords:
            if keyword in response_text:
                return keyword
        return "Stable"  # Default fallback
    
    def _extract_window_summary(self, response_text: str) -> str:
        """Extract window summary from response."""
        try:
            if "WINDOW_SUMMARY:" in response_text:
                part = response_text.split("WINDOW_SUMMARY:")[-1].strip()
                # Get first ~200 characters until next section
                if "\n" in part:
                    summary = part.split("\n")[0].strip()
                else:
                    summary = part.strip()
                return summary[:200]  # Truncate to 200 chars
        except Exception as e:
            logger.debug(f"Could not extract window summary: {e}")
        
        return "Summary extraction failed"
    
    def _extract_realism_issues(self, response_text: str) -> List[str]:
        """Extract detected realism issues from response with robust parsing."""
        issues = []
        try:
            if "REALISM_ISSUES_DETECTED:" in response_text:
                part = response_text.split("REALISM_ISSUES_DETECTED:")[-1].strip()
                # Try to find JSON array
                if "[" in part:
                    try:
                        json_start = part.find("[")
                        json_end = part.rfind("]") + 1
                        json_part = part[json_start:json_end]
                        issues = json.loads(json_part)
                        if not isinstance(issues, list):
                            issues = [str(issues)]
                    except (json.JSONDecodeError, ValueError):
                        # If JSON parsing fails, treat entire section as single issue
                        issues = [part[:200]]  # Truncate to 200 chars
        except Exception as e:
            logger.debug(f"Could not extract realism issues: {e}")
        
        return issues if isinstance(issues, list) else []
    
    def get_conversation_report(self) -> str:
        """Generate a detailed evaluation report of the conversation."""
        return self.get_window_report()
    
    def get_window_report(self) -> str:
        """Generate window-based evaluation report."""
        report = ["=== ROLLING WINDOW REALISM EVALUATION REPORT ===\n"]
        
        report.append(f"Total windows evaluated: {len(self.window_history)}\n")
        
        report.append("\n--- QUALITY SUMMARY ---")
        if len(self.window_history) > 0:
            avg_words = self.total_words / sum(w.engagement_metrics.get('avg_words_per_turn', 0) or 1 for w in self.window_history) if self.window_history else 0
            dismissive_rate = self.dismissive_response_count / (self.dismissive_response_count + self.engaged_response_count) * 100 if self.dismissive_response_count + self.engaged_response_count > 0 else 0
            engaged_rate = self.engaged_response_count / (self.dismissive_response_count + self.engaged_response_count) * 100 if self.dismissive_response_count + self.engaged_response_count > 0 else 0
            
            report.append(f"  Cumulative Realism Score: {self.window_cumulative_score:.3f}")
            report.append(f"  Dismissive responses: {self.dismissive_response_count} ({dismissive_rate:.0f}%)")
            report.append(f"  Engaged responses: {self.engaged_response_count} ({engaged_rate:.0f}%)")
            report.append(f"  Language failures: {self.language_failure_count}")
        
        report.append("\n--- WINDOW-BY-WINDOW BREAKDOWN ---")
        for win in self.window_history:
            report.append(f"\nWindow {win.window_number} (Turns {win.turn_range[0]}-{win.turn_range[1]}):")
            report.append(f"  Trajectory: {win.trajectory}")
            report.append(f"  Score: {win.previous_cumulative_score:.3f} → {win.new_cumulative_score:.3f}")
            report.append(f"  Summary: {win.window_summary}")
            
            for score in win.scores:
                report.append(f"  {score.dimension}: {score.score}")
            
            if win.realism_issues:
                report.append(f"  ⚠️  Issues: {', '.join(win.realism_issues[:3])}")
        
        report.append(f"\n--- CRITICAL FLAGS ---")
        if self.realism_issue_flags:
            for flag in self.realism_issue_flags[:10]:
                report.append(f"  ⚠️  {flag}")
        else:
            report.append("  No realism concerns detected")
        
        return "\n".join(report)
    
    def _extract_profile_summary(self, profile: Dict) -> str:
        """Extract key profile information for the judge."""
        summary = []
        
        if "depression_severity" in profile:
            summary.append(f"Depression Severity: {profile['depression_severity']}")
        
        if "suicidal_ideation_severity" in profile:
            summary.append(f"Suicidal Ideation: {profile['suicidal_ideation_severity']}")
        
        if "resistance_toward_support" in profile:
            summary.append(f"Resistance Toward Support: {profile['resistance_toward_support']}")
        
        # Brief demographic info
        demographics = []
        if "name" in profile:
            demographics.append(f"Name: {profile['name']}")
        if "age" in profile:
            demographics.append(f"Age: {profile['age']}")
        if "occupation" in profile:
            demographics.append(f"Occupation: {profile['occupation']}")
        
        if demographics:
            summary.append("Demographics: " + ", ".join(demographics))
        
        if "symptom_severity" in profile:
            symptoms = profile["symptom_severity"]
            severe_symptoms = [k for k, v in symptoms.items() if v.lower() == "severe"]
            if severe_symptoms:
                summary.append(f"Key Severe Symptoms: {', '.join(severe_symptoms)}")
        
        return "\n".join(summary)
    
    def _format_transcript(self, transcript: List[Dict[str, str]]) -> str:
        """Format transcript for readability."""
        formatted = []
        for i, turn in enumerate(transcript, 1):
            role = turn.get("role", "unknown").capitalize()
            content = turn.get("content", "")
            formatted.append(f"Turn {i} - {role}: {content}")
        return "\n".join(formatted)
    
    def _parse_response(self, response_text: str) -> List[RealismScore]:
        """Parse the judge's response into structured scores with fallback."""
        scores = []
        try:
            # Try to extract JSON from the response
            if "[" in response_text and "]" in response_text:
                json_start = response_text.find("[")
                json_end = response_text.rfind("]") + 1
                json_str = response_text[json_start:json_end]
                
                parsed = json.loads(json_str)
                for item in parsed:
                    scores.append(RealismScore(
                        dimension=item.get("dimension", ""),
                        score=item.get("score", "Moderate"),
                        justification=item.get("justification", ""),
                        evidence=item.get("evidence", "")
                    ))
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"Could not parse JSON response from judge: {e}. Creating placeholder scores.")
            # Fallback: create placeholder scores to avoid crashes
            for dimension_name in ["Communicative Realism", "Psychological Realism", "Conceptual Realism"]:
                scores.append(RealismScore(
                    dimension=dimension_name,
                    score="Moderate",
                    justification="Could not parse response",
                    evidence="Fallback placeholder"
                ))
        
        return scores
    
    def set_model(self, model: str) -> None:
        """Change the model used for evaluation."""
        self.model = model
        logger.info(f"Model changed to: {model}")


def format_scores_for_display(scores: List[RealismScore]) -> str:
    """Format scores nicely for console output."""
    output = "\n=== REALISM EVALUATION RESULTS ===\n"
    for score in scores:
        output += f"\n{score.dimension}\n"
        output += f"  Score: {score.score}\n"
        output += f"  Justification: {score.justification}\n"
        output += f"  Evidence: {score.evidence}\n"
    return output


if __name__ == "__main__":
    # Example usage
    print("AI Judge Realism (Stateful) module loaded successfully.")
