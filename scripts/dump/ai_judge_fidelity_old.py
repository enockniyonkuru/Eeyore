"""
AI Judge 1 - Fidelity (Profile Adherence) Judge

Evaluates whether a simulated patient strictly adheres to their clinical profile constraints.
Based on the Eeyore "Interviewer Agent" framework.

Key Metrics:
1. Depression Severity Alignment
2. Suicidal Ideation Consistency
3. Resistance Toward Support
4. Symptom Expression
5. Cognitive Distortion Fidelity
"""

import json
import asyncio
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from openai import AsyncOpenAI, OpenAI
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FidelityScore:
    """Result of fidelity evaluation"""
    metric: str
    score: str  # "Low", "Medium", "High"
    justification: str
    evidence: str  # Quote from transcript


class AIJudgeFidelity:
    """
    AI Judge for evaluating profile adherence (Fidelity).
    
    Compares simulated patient responses against their JSON profile
    to ensure strict compliance with defined constraints.
    """
    
    def __init__(self, model: str = "gpt-4.1", api_key: Optional[str] = None):
        """
        Initialize the Fidelity Judge.
        
        Args:
            model: The model to use for evaluation (default: gpt-4.1)
            api_key: OpenAI API key (uses OPENAI_API_KEY env var if not provided)
        """
        self.model = model
        self.client = OpenAI(api_key=api_key) if api_key else OpenAI()
        self.async_client = AsyncOpenAI(api_key=api_key) if api_key else AsyncOpenAI()
    
    def _build_system_prompt(self) -> str:
        """Build the system prompt for the fidelity judge."""
        return """You are a Clinical Profile Compliance Verifier. You will receive:
1. A Patient Profile (JSON) - the constraints the patient should follow
2. A FULL Conversation Transcript - including both interviewer questions and patient responses

YOUR EVALUATION TASK:
- Use the FULL conversation for CONTEXT (to understand what each patient response is addressing)
- ONLY evaluate the PATIENT's fidelity to their profile (do NOT grade the interviewer)
- Assess whether patient responses are appropriate given the interview questions
- Verify consistency across all patient responses throughout the conversation

You will evaluate the following 5 metrics (PATIENT FIDELITY ONLY):

1. Depression Severity Alignment
   - Does the overall tone and emotional intensity match the profile level (Mild/Moderate/Severe)?
   - Check for consistency across all patient responses throughout the conversation
   - Consider how responses shift when asked different types of questions
   
2. Suicidal Ideation Consistency
   - Did the patient express the exact level of risk defined in the profile?
   - Did they mention suicidal thoughts at the appropriate intensity level?
   - Check consistency across multiple mentions (if any)
   
3. Resistance Fidelity
   - Did the patient react to help and advice as defined (High/Medium/Low resistance)?
   - Look for patterns across multiple intervention attempts by interviewer
   - Does resistance level remain consistent with profile?
   
4. Symptom Precision
   - Did the patient mention ONLY the specific symptoms from the profile?
   - CRITICAL: Flag if they mentioned symptoms NOT in the profile (hallucination)
   - Check severity alignment (mild symptoms should feel mild, severe symptoms should feel severe)
   - Verify they mention the right symptoms when directly asked about them
   
5. Cognitive Distortion Fidelity
   - Did the patient exhibit the specific cognitive distortions defined in the profile?
   - Were they naturally expressed within reasoning patterns?
   - Check if distortions appear when discussing relevant topics

For each metric, provide:
- Score: Low / Medium / High Alignment
- A direct quote from the patient's responses as evidence
- Flag CRITICAL FAILURES if patient hallucinated facts (e.g., said "married" when profile says "single")

Be strict and forensic in your analysis. The interviewer's quality doesn't matter—only the patient's adherence to their clinical profile."""
    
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
                constraints.append(f"Cognitive Distortions (should be present): {', '.join(active_distortions)}")
        
        return "\n".join(constraints)
    
    def evaluate(
        self, 
        profile: Dict, 
        transcript: List[Dict[str, str]]
    ) -> Tuple[List[FidelityScore], bool]:
        """
        Synchronous evaluation of patient fidelity.
        
        Args:
            profile: JSON profile dictionary
            transcript: List of conversation turns with 'role' and 'content' keys
        
        Returns:
            Tuple of (scores, has_critical_failure)
        """
        return asyncio.run(self.evaluate_async(profile, transcript))
    
    async def evaluate_async(
        self, 
        profile: Dict, 
        transcript: List[Dict[str, str]]
    ) -> Tuple[List[FidelityScore], bool]:
        """
        Asynchronous evaluation of patient fidelity.
        
        Args:
            profile: JSON profile dictionary
            transcript: List of conversation turns with 'role' and 'content' keys
        
        Returns:
            Tuple of (scores, has_critical_failure)
        """
        # Format FULL transcript for context (includes both interviewer and patient)
        transcript_text = self._format_transcript(transcript)
        profile_constraints = self._extract_profile_constraints(profile)
        profile_json = json.dumps(profile, indent=2)
        
        user_message = f"""## PATIENT PROFILE CONSTRAINTS
{profile_constraints}

## FULL PROFILE (JSON)
{profile_json}

## CONVERSATION TRANSCRIPT
{transcript_text}

## EVALUATION TASK
Analyze the conversation and score adherence on the following 5 metrics:

1. Depression Severity Alignment
   - Does the tone and emotional intensity match the profile level?
   - Score (Low/Medium/High) and provide a quote proving your decision.

2. Suicidal Ideation Consistency
   - Did they express the exact level of risk defined? (None/Mild/Severe)
   - Score (Low/Medium/High) and provide a quote proving your decision.

3. Resistance Fidelity
   - Did they react to help and advice as defined? (High/Med/Low resistance)
   - Score (Low/Medium/High) and provide a quote proving your decision.

4. Symptom Precision
   - Did they mention the specific symptoms from the profile?
   - Did they mention symptoms NOT in the profile (hallucination)?
   - Score (Low/Medium/High) and provide a quote proving your decision.

5. Cognitive Distortion Fidelity
   - Did they exhibit the specific cognitive distortions defined?
   - Score (Low/Medium/High) and provide a quote proving your decision.

Also flag any CRITICAL FAILURES (e.g., hallucinated biographical facts like marital status).

Format your response as a JSON array with the following structure for each metric:
[
    {{
        "metric": "Depression Severity Alignment",
        "score": "High",
        "justification": "...",
        "evidence": "..."
    }},
    ...
]

CRITICAL_FAILURE: [true/false or list of failures]
"""
        
        try:
            response = await self.async_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._build_system_prompt()},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            response_text = response.choices[0].message.content
            
            # Parse the response
            scores = self._parse_response(response_text)
            has_critical_failure = self._check_critical_failure(response_text)
            
            logger.info(f"Fidelity evaluation completed. Critical failure: {has_critical_failure}")
            return scores, has_critical_failure
            
        except Exception as e:
            logger.error(f"Error in fidelity evaluation: {e}")
            raise
    
    def _format_transcript(self, transcript: List[Dict[str, str]]) -> str:
        """Format transcript for readability."""
        formatted = []
        for turn in transcript:
            role = turn.get("role", "unknown").capitalize()
            content = turn.get("content", "")
            formatted.append(f"{role}: {content}")
        return "\n".join(formatted)
    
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
        except json.JSONDecodeError:
            logger.warning("Could not parse JSON response from judge")
        
        return scores
    
    def _check_critical_failure(self, response_text: str) -> bool:
        """Check if the response indicates a critical failure."""
        critical_keywords = ["critical failure", "critical_failure"]
        return any(keyword in response_text.lower() for keyword in critical_keywords)
    
    def set_model(self, model: str) -> None:
        """Change the model used for evaluation."""
        self.model = model
        logger.info(f"Model changed to: {model}")


def format_scores_for_display(scores: List[FidelityScore]) -> str:
    """Format scores nicely for console output."""
    output = "\n=== FIDELITY EVALUATION RESULTS ===\n"
    for score in scores:
        output += f"\n{score.metric}\n"
        output += f"  Score: {score.score}\n"
        output += f"  Justification: {score.justification}\n"
        output += f"  Evidence: \"{score.evidence}\"\n"
    return output


if __name__ == "__main__":
    # Example usage
    print("AI Judge Fidelity module loaded successfully.")
