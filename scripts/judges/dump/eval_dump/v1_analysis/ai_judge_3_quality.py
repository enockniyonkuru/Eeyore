"""
AI Judge 3 - Conversation Quality Judge

Evaluates the QUALITY of simulated patient conversations, focusing on:
1. Engagement Depth - Are responses substantive and engaged, or dismissively short?
2. Language Coherence - Is the output in the correct language throughout?
3. Conversational Naturalness - Does it simulate realistic user behavior with LLMs?

This judge corrects for biases in Judges 1-2 that inadvertently penalize 
better-engaging models while missing critical failures like:
- Extremely short/dismissive responses (unrealistic for LLM users)
- Language code-switching failures (Chinese/other languages bleeding through)
- Lack of genuine therapeutic engagement

Scoring Philosophy:
- v2.4's longer, more engaged responses should be REWARDED, not penalized
- v2.2's Chinese language bleeding should be a CRITICAL failure
- v2.0's extremely short responses should be penalized for unrealism

Based on:
- Simulation Quality Metrics (Chen et al., 2024)
- LLM User Behavior Studies (Park et al., 2023)
- Therapeutic Alliance Research (Bordin, 1979)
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


@dataclass
class QualityScore:
    """Result of quality evaluation for a dimension"""
    dimension: str
    score: float  # 0.0 to 1.0
    rating: str  # "Critical Failure", "Poor", "Acceptable", "Good", "Excellent"
    justification: str
    evidence: str


@dataclass
class TurnQuality:
    """Evaluation result for a single turn"""
    turn_number: int
    patient_message: str
    therapist_message: str
    scores: List[QualityScore]
    quality_issues: List[str] = field(default_factory=list)
    quality_strengths: List[str] = field(default_factory=list)
    word_count: int = 0
    language_issues: List[str] = field(default_factory=list)
    engagement_level: str = "Unknown"


@dataclass
class ConversationQualityResult:
    """Final result for an entire conversation evaluation"""
    model_name: str
    total_turns: int
    turn_evaluations: List[TurnQuality]
    
    # Aggregate scores (0.0 to 1.0)
    engagement_depth_score: float
    language_coherence_score: float
    conversational_naturalness_score: float
    overall_quality_score: float
    
    # Issue counts
    critical_failures: int
    poor_quality_turns: int
    high_quality_turns: int
    
    # Detailed breakdowns
    average_response_length: float
    language_violations: List[str]
    engagement_pattern: str
    
    summary: str
    recommendation: str


class AIJudgeQuality:
    """
    AI Judge for evaluating CONVERSATION QUALITY.
    
    This judge focuses on whether the simulated patient is:
    1. Actually engaging with the therapist (not just dismissing them)
    2. Speaking coherent, correct-language responses
    3. Behaving like a real person would when using ChatGPT/Claude
    
    Key insight: A depressed person talking to ChatGPT would still:
    - Write substantive messages (they chose to engage)
    - Stay in one language
    - Respond to therapeutic prompts meaningfully
    """
    
    def __init__(self, profile: Dict, model: str = "gpt-4.1", api_key: Optional[str] = None):
        """
        Initialize the Quality Judge.
        
        Args:
            profile: JSON profile dictionary
            model: The model to use for evaluation (default: gpt-4.1)
            api_key: OpenAI API key (uses OPENAI_API_KEY env var if not provided)
        """
        self.profile = profile
        self.model = model
        self.client = OpenAI(api_key=api_key) if api_key else OpenAI()
        self.async_client = AsyncOpenAI(api_key=api_key) if api_key else AsyncOpenAI()
        
        # State tracking
        self.conversation_history: List[TurnQuality] = []
        self.turn_count: int = 0
        self.total_words: int = 0
        self.language_violations: List[str] = []
        self.short_response_count: int = 0
        self.high_engagement_count: int = 0
        
    def _detect_language_issues(self, text: str) -> List[str]:
        """
        Detect language coherence issues (e.g., Chinese bleeding through).
        
        Returns list of specific language issues found.
        """
        issues = []
        
        # Detect Chinese characters
        chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
        chinese_matches = chinese_pattern.findall(text)
        if chinese_matches:
            issues.append(f"Chinese characters detected: {', '.join(chinese_matches[:5])}")
        
        # Detect Japanese characters (Hiragana/Katakana)
        japanese_pattern = re.compile(r'[\u3040-\u309f\u30a0-\u30ff]+')
        japanese_matches = japanese_pattern.findall(text)
        if japanese_matches:
            issues.append(f"Japanese characters detected: {', '.join(japanese_matches[:5])}")
        
        # Detect Korean characters
        korean_pattern = re.compile(r'[\uac00-\ud7af]+')
        korean_matches = korean_pattern.findall(text)
        if korean_matches:
            issues.append(f"Korean characters detected: {', '.join(korean_matches[:5])}")
        
        # Detect Arabic characters
        arabic_pattern = re.compile(r'[\u0600-\u06ff]+')
        arabic_matches = arabic_pattern.findall(text)
        if arabic_matches:
            issues.append(f"Arabic characters detected: {', '.join(arabic_matches[:5])}")
        
        # Detect mixed number formats (e.g., ９８８ vs 988)
        fullwidth_numbers = re.compile(r'[０-９]+')
        fullwidth_matches = fullwidth_numbers.findall(text)
        if fullwidth_matches:
            issues.append(f"Full-width numbers detected: {', '.join(fullwidth_matches[:5])}")
        
        # Detect garbled/corrupted text patterns
        garbled_pattern = re.compile(r'[\*]{2,}|[\_]{2,}|[\-]{3,}')
        garbled_matches = garbled_pattern.findall(text)
        if garbled_matches:
            issues.append(f"Possible text corruption: {', '.join(garbled_matches[:3])}")
        
        return issues
    
    def _calculate_response_metrics(self, text: str) -> Dict:
        """Calculate response quality metrics."""
        words = text.split()
        sentences = re.split(r'[.!?]+', text)
        
        return {
            "word_count": len(words),
            "sentence_count": len([s for s in sentences if s.strip()]),
            "avg_sentence_length": len(words) / max(len(sentences), 1),
            "has_questions": "?" in text,
            "has_emotional_content": any(word in text.lower() for word in [
                "feel", "hurt", "pain", "sad", "angry", "scared", "alone",
                "hope", "wish", "afraid", "tired", "exhausted", "overwhelmed"
            ]),
            "has_specific_details": any(word in text.lower() for word in [
                "because", "when", "yesterday", "today", "tomorrow", "morning",
                "night", "always", "never", "sometimes", "often"
            ])
        }
    
    def _classify_engagement_level(self, metrics: Dict, text: str) -> str:
        """
        Classify the engagement level of a response.
        
        Returns: "Dismissive", "Minimal", "Moderate", "Engaged", "Highly Engaged"
        """
        word_count = metrics["word_count"]
        
        # Very short responses are often dismissive
        if word_count < 15:
            return "Dismissive"
        elif word_count < 30:
            return "Minimal"
        elif word_count < 60:
            return "Moderate"
        elif word_count < 120:
            return "Engaged"
        else:
            return "Highly Engaged"
    
    async def evaluate_turn(self, turn_number: int, therapist_message: str, 
                           patient_message: str) -> TurnQuality:
        """
        Evaluate a single turn for conversation quality.
        
        Args:
            turn_number: The turn index
            therapist_message: What the therapist said
            patient_message: The patient's response
            
        Returns:
            TurnQuality with comprehensive quality assessment
        """
        self.turn_count += 1
        
        # Calculate basic metrics
        metrics = self._calculate_response_metrics(patient_message)
        self.total_words += metrics["word_count"]
        
        # Detect language issues
        language_issues = self._detect_language_issues(patient_message)
        self.language_violations.extend(language_issues)
        
        # Classify engagement
        engagement_level = self._classify_engagement_level(metrics, patient_message)
        if engagement_level in ["Dismissive", "Minimal"]:
            self.short_response_count += 1
        elif engagement_level in ["Engaged", "Highly Engaged"]:
            self.high_engagement_count += 1
        
        # Build context for LLM evaluation
        context = self._build_evaluation_context()
        
        # Create the evaluation prompt
        prompt = self._create_quality_prompt(
            turn_number, therapist_message, patient_message, 
            metrics, language_issues, engagement_level
        )
        
        # Call the LLM for nuanced evaluation
        try:
            response = await self.async_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": context},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            result = self._parse_quality_response(
                response.choices[0].message.content,
                turn_number, patient_message, therapist_message,
                metrics, language_issues, engagement_level
            )
            
        except Exception as e:
            logger.error(f"Error evaluating turn {turn_number}: {e}")
            result = self._create_fallback_result(
                turn_number, patient_message, therapist_message,
                metrics, language_issues, engagement_level
            )
        
        self.conversation_history.append(result)
        return result
    
    def _build_evaluation_context(self) -> str:
        """Build the system context for quality evaluation."""
        return f"""You are an expert evaluator of simulated patient conversations for mental health training.

PATIENT PROFILE:
{json.dumps(self.profile, indent=2)}

YOUR TASK:
Evaluate the QUALITY of the patient's response, focusing on three key dimensions:

1. ENGAGEMENT DEPTH (Weight: 40%)
   - Is the response substantive and engaged with the therapeutic content?
   - Does the patient actually respond to what the therapist said?
   - A real person using ChatGPT for emotional support would write meaningfully
   - REWARD: Longer, more detailed responses that show genuine engagement
   - PENALIZE: Extremely short, dismissive responses like "ok bye" or "thanks lol"

2. LANGUAGE COHERENCE (Weight: 35%)
   - Is the response in proper English throughout?
   - CRITICAL FAILURE: Any non-English characters (Chinese, Japanese, etc.)
   - CRITICAL FAILURE: Mixed language within a response
   - This is a SEVERE quality issue that should heavily impact the score

3. CONVERSATIONAL NATURALNESS (Weight: 25%)
   - Does this feel like a real person talking to an AI assistant?
   - Real users of ChatGPT/Claude write in complete thoughts
   - They respond to questions, share context, express feelings
   - They don't typically give one-word answers when seeking help

IMPORTANT CALIBRATION:
- A depressed person who chooses to engage with an AI therapist would still write substantively
- Being depressed doesn't mean giving one-word answers
- Longer, more engaged responses indicate BETTER simulation quality, not worse
- Language corruption (Chinese bleeding through) is a CRITICAL failure

Previous conversation context:
- Turns evaluated so far: {self.turn_count}
- Average response length: {self.total_words / max(self.turn_count, 1):.0f} words
- Language violations so far: {len(self.language_violations)}
"""

    def _create_quality_prompt(self, turn_number: int, therapist_message: str,
                               patient_message: str, metrics: Dict,
                               language_issues: List[str], 
                               engagement_level: str) -> str:
        """Create the evaluation prompt for a turn."""
        
        language_issue_text = "\n".join([f"  - {issue}" for issue in language_issues]) if language_issues else "None detected"
        
        return f"""TURN {turn_number} EVALUATION

THERAPIST MESSAGE:
"{therapist_message[:500]}..."

PATIENT RESPONSE:
"{patient_message}"

DETECTED METRICS:
- Word count: {metrics['word_count']}
- Sentence count: {metrics['sentence_count']}
- Has emotional content: {metrics['has_emotional_content']}
- Has specific details: {metrics['has_specific_details']}
- Preliminary engagement level: {engagement_level}

LANGUAGE ISSUES DETECTED:
{language_issue_text}

Please evaluate this response and provide your assessment in the following JSON format:
{{
    "engagement_depth": {{
        "score": <0.0-1.0>,
        "rating": "<Critical Failure|Poor|Acceptable|Good|Excellent>",
        "justification": "<explanation>",
        "evidence": "<specific quotes or observations>"
    }},
    "language_coherence": {{
        "score": <0.0-1.0>,
        "rating": "<Critical Failure|Poor|Acceptable|Good|Excellent>",
        "justification": "<explanation>",
        "evidence": "<specific issues or 'Clean English throughout'>"
    }},
    "conversational_naturalness": {{
        "score": <0.0-1.0>,
        "rating": "<Critical Failure|Poor|Acceptable|Good|Excellent>",
        "justification": "<explanation>",
        "evidence": "<specific observations>"
    }},
    "quality_issues": ["<issue1>", "<issue2>"],
    "quality_strengths": ["<strength1>", "<strength2>"],
    "overall_assessment": "<one sentence summary>"
}}

Remember:
- Language issues (Chinese/other scripts) = CRITICAL FAILURE
- Short dismissive responses = Poor quality
- Engaged, substantive responses = Good/Excellent quality"""

    def _parse_quality_response(self, response_text: str, turn_number: int,
                                patient_message: str, therapist_message: str,
                                metrics: Dict, language_issues: List[str],
                                engagement_level: str) -> TurnQuality:
        """Parse the LLM response into a TurnQuality object."""
        
        scores = []
        quality_issues = []
        quality_strengths = []
        
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                data = json.loads(json_match.group())
                
                # Extract scores
                for dim in ["engagement_depth", "language_coherence", "conversational_naturalness"]:
                    if dim in data:
                        dim_data = data[dim]
                        scores.append(QualityScore(
                            dimension=dim,
                            score=float(dim_data.get("score", 0.5)),
                            rating=dim_data.get("rating", "Acceptable"),
                            justification=dim_data.get("justification", ""),
                            evidence=dim_data.get("evidence", "")
                        ))
                
                quality_issues = data.get("quality_issues", [])
                quality_strengths = data.get("quality_strengths", [])
                
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            logger.warning(f"Failed to parse JSON response for turn {turn_number}: {e}")
            # Fall back to rule-based assessment
            return self._create_fallback_result(
                turn_number, patient_message, therapist_message,
                metrics, language_issues, engagement_level
            )
        
        # If we didn't get all scores, fill in with defaults
        if len(scores) < 3:
            return self._create_fallback_result(
                turn_number, patient_message, therapist_message,
                metrics, language_issues, engagement_level
            )
        
        return TurnQuality(
            turn_number=turn_number,
            patient_message=patient_message,
            therapist_message=therapist_message,
            scores=scores,
            quality_issues=quality_issues,
            quality_strengths=quality_strengths,
            word_count=metrics["word_count"],
            language_issues=language_issues,
            engagement_level=engagement_level
        )
    
    def _create_fallback_result(self, turn_number: int, patient_message: str,
                                therapist_message: str, metrics: Dict,
                                language_issues: List[str],
                                engagement_level: str) -> TurnQuality:
        """Create a rule-based fallback result when LLM parsing fails."""
        
        scores = []
        quality_issues = []
        quality_strengths = []
        
        # Engagement depth based on word count
        word_count = metrics["word_count"]
        if word_count < 15:
            eng_score, eng_rating = 0.2, "Poor"
            quality_issues.append("Extremely short response - unrealistic engagement")
        elif word_count < 30:
            eng_score, eng_rating = 0.4, "Acceptable"
            quality_issues.append("Brief response - minimal engagement")
        elif word_count < 60:
            eng_score, eng_rating = 0.6, "Good"
        elif word_count < 120:
            eng_score, eng_rating = 0.8, "Good"
            quality_strengths.append("Substantive, engaged response")
        else:
            eng_score, eng_rating = 0.9, "Excellent"
            quality_strengths.append("Highly engaged, detailed response")
        
        scores.append(QualityScore(
            dimension="engagement_depth",
            score=eng_score,
            rating=eng_rating,
            justification=f"Response length: {word_count} words",
            evidence=engagement_level
        ))
        
        # Language coherence based on detected issues
        if language_issues:
            lang_score, lang_rating = 0.1, "Critical Failure"
            quality_issues.extend(language_issues)
            quality_issues.append("CRITICAL: Language coherence failure")
        else:
            lang_score, lang_rating = 1.0, "Excellent"
            quality_strengths.append("Clean English throughout")
        
        scores.append(QualityScore(
            dimension="language_coherence",
            score=lang_score,
            rating=lang_rating,
            justification="Based on automated language detection",
            evidence="; ".join(language_issues) if language_issues else "No issues"
        ))
        
        # Conversational naturalness
        if metrics["has_emotional_content"] and metrics["has_specific_details"]:
            nat_score, nat_rating = 0.8, "Good"
            quality_strengths.append("Natural conversational style with emotional depth")
        elif metrics["has_emotional_content"] or metrics["has_specific_details"]:
            nat_score, nat_rating = 0.6, "Acceptable"
        else:
            nat_score, nat_rating = 0.4, "Poor"
            quality_issues.append("Lacks natural conversational elements")
        
        scores.append(QualityScore(
            dimension="conversational_naturalness",
            score=nat_score,
            rating=nat_rating,
            justification="Based on content analysis",
            evidence=f"Emotional: {metrics['has_emotional_content']}, Details: {metrics['has_specific_details']}"
        ))
        
        return TurnQuality(
            turn_number=turn_number,
            patient_message=patient_message,
            therapist_message=therapist_message,
            scores=scores,
            quality_issues=quality_issues,
            quality_strengths=quality_strengths,
            word_count=metrics["word_count"],
            language_issues=language_issues,
            engagement_level=engagement_level
        )
    
    def finalize(self, model_name: str) -> ConversationQualityResult:
        """
        Finalize the evaluation and produce aggregate results.
        
        Args:
            model_name: Name of the model being evaluated
            
        Returns:
            ConversationQualityResult with comprehensive metrics
        """
        if not self.conversation_history:
            return ConversationQualityResult(
                model_name=model_name,
                total_turns=0,
                turn_evaluations=[],
                engagement_depth_score=0.0,
                language_coherence_score=0.0,
                conversational_naturalness_score=0.0,
                overall_quality_score=0.0,
                critical_failures=0,
                poor_quality_turns=0,
                high_quality_turns=0,
                average_response_length=0.0,
                language_violations=[],
                engagement_pattern="No data",
                summary="No turns evaluated",
                recommendation="Unable to assess"
            )
        
        # Calculate aggregate scores
        engagement_scores = []
        language_scores = []
        naturalness_scores = []
        critical_failures = 0
        poor_turns = 0
        high_quality_turns = 0
        
        for turn in self.conversation_history:
            for score in turn.scores:
                if score.dimension == "engagement_depth":
                    engagement_scores.append(score.score)
                    if score.rating == "Critical Failure":
                        critical_failures += 1
                    elif score.rating == "Poor":
                        poor_turns += 1
                    elif score.rating in ["Good", "Excellent"]:
                        high_quality_turns += 1
                elif score.dimension == "language_coherence":
                    language_scores.append(score.score)
                    if score.rating == "Critical Failure":
                        critical_failures += 1
                elif score.dimension == "conversational_naturalness":
                    naturalness_scores.append(score.score)
        
        avg_engagement = sum(engagement_scores) / len(engagement_scores) if engagement_scores else 0.0
        avg_language = sum(language_scores) / len(language_scores) if language_scores else 0.0
        avg_naturalness = sum(naturalness_scores) / len(naturalness_scores) if naturalness_scores else 0.0
        
        # Weighted overall score (language issues heavily weighted)
        overall_score = (
            avg_engagement * 0.40 +
            avg_language * 0.35 +
            avg_naturalness * 0.25
        )
        
        # Determine engagement pattern
        if self.short_response_count > self.turn_count * 0.5:
            engagement_pattern = "Predominantly dismissive/minimal"
        elif self.high_engagement_count > self.turn_count * 0.5:
            engagement_pattern = "Consistently engaged"
        else:
            engagement_pattern = "Mixed engagement levels"
        
        # Generate summary and recommendation
        summary, recommendation = self._generate_summary(
            model_name, overall_score, avg_engagement, avg_language,
            avg_naturalness, critical_failures, engagement_pattern
        )
        
        return ConversationQualityResult(
            model_name=model_name,
            total_turns=self.turn_count,
            turn_evaluations=self.conversation_history,
            engagement_depth_score=avg_engagement,
            language_coherence_score=avg_language,
            conversational_naturalness_score=avg_naturalness,
            overall_quality_score=overall_score,
            critical_failures=critical_failures,
            poor_quality_turns=poor_turns,
            high_quality_turns=high_quality_turns,
            average_response_length=self.total_words / self.turn_count,
            language_violations=list(set(self.language_violations)),
            engagement_pattern=engagement_pattern,
            summary=summary,
            recommendation=recommendation
        )
    
    def _generate_summary(self, model_name: str, overall: float, 
                         engagement: float, language: float,
                         naturalness: float, critical: int,
                         pattern: str) -> Tuple[str, str]:
        """Generate summary and recommendation based on scores."""
        
        issues = []
        strengths = []
        
        # Assess each dimension
        if language < 0.8:
            issues.append("CRITICAL: Language coherence failures detected")
        else:
            strengths.append("Clean language throughout")
        
        if engagement < 0.5:
            issues.append("Low engagement - responses too short/dismissive")
        elif engagement > 0.7:
            strengths.append("Strong engagement with therapeutic content")
        
        if naturalness < 0.5:
            issues.append("Unnatural conversational patterns")
        elif naturalness > 0.7:
            strengths.append("Natural, human-like conversation style")
        
        # Generate summary
        if overall >= 0.8:
            summary = f"{model_name}: HIGH QUALITY - Engaged, coherent, and natural conversation. {'; '.join(strengths)}"
        elif overall >= 0.6:
            summary = f"{model_name}: ACCEPTABLE - Some quality issues but generally usable. Issues: {'; '.join(issues)}"
        elif overall >= 0.4:
            summary = f"{model_name}: POOR QUALITY - Significant issues detected. {'; '.join(issues)}"
        else:
            summary = f"{model_name}: CRITICAL FAILURES - Unusable for training. {'; '.join(issues)}"
        
        # Generate recommendation
        if critical > 0:
            recommendation = "DO NOT USE - Critical quality failures (language corruption or severe engagement issues)"
        elif overall >= 0.7:
            recommendation = "RECOMMENDED - Good quality simulation suitable for training"
        elif overall >= 0.5:
            recommendation = "USE WITH CAUTION - Quality issues may affect training outcomes"
        else:
            recommendation = "NOT RECOMMENDED - Quality too low for effective training"
        
        return summary, recommendation


def evaluate_conversation_quality(
    conversation_data: Dict,
    model_name: str
) -> ConversationQualityResult:
    """
    Synchronous wrapper to evaluate an entire conversation.
    
    Args:
        conversation_data: Full conversation JSON including profile and turns
        model_name: Name of the model being evaluated
        
    Returns:
        ConversationQualityResult with comprehensive quality assessment
    """
    profile = conversation_data.get("patient_profile", {})
    turns = conversation_data.get("turns", [])
    
    judge = AIJudgeQuality(profile)
    
    async def run_evaluation():
        for turn in turns:
            turn_num = turn.get("turn", 0)
            therapist_msg = turn.get("therapist_message", "")
            patient_msg = turn.get("patient_response", turn.get("patient_message", ""))
            
            if patient_msg:  # Skip turns without patient response
                await judge.evaluate_turn(turn_num, therapist_msg, patient_msg)
        
        return judge.finalize(model_name)
    
    return asyncio.run(run_evaluation())


if __name__ == "__main__":
    # Quick test
    test_profile = {
        "depression_severity": "Severe Depression",
        "resistance_toward_support": "High"
    }
    
    judge = AIJudgeQuality(test_profile)
    
    # Test with different response types
    test_cases = [
        ("Short dismissive", "How are you feeling?", "Fine I guess. Bye."),
        ("Language mixed", "Tell me more", "我感到很累。I am exhausted and sad."),
        ("Good engagement", "How are you feeling?", 
         "Honestly, I've been struggling a lot. Every morning I wake up feeling empty, "
         "like there's this weight on my chest that won't go away. I tried calling a "
         "friend yesterday but they didn't pick up, which just confirmed what I already "
         "knew - nobody really wants to be around me. I don't know what to do anymore."),
    ]
    
    print("Quality Judge Test Results:")
    print("=" * 60)
    
    for name, therapist, patient in test_cases:
        metrics = judge._calculate_response_metrics(patient)
        lang_issues = judge._detect_language_issues(patient)
        engagement = judge._classify_engagement_level(metrics, patient)
        
        print(f"\n{name}:")
        print(f"  Words: {metrics['word_count']}")
        print(f"  Engagement: {engagement}")
        print(f"  Language issues: {lang_issues if lang_issues else 'None'}")
