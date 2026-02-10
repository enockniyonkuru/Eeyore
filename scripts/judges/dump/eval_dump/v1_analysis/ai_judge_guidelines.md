# Experimental Design & Evaluation Framework

## Overall Guideline: Experiment Design

* **Dataset:** 15 conversations with simulated patients.
* **Simulated Patient Models:**
    * Eeyore
    * GPT-5.2 (simulated/proxy)
    * Llama 3.1
    * Llama 3.3
    * Qwen
* **Judge Models:**
    * **Primary Fidelity Judge:** GPT-4.1 (or o1/reasoning model equivalent)
    * **Primary Realism Judge:** GPT-4o
    * **Validation Judges:** GPT-4 Turbo, Llama 3.7 (70B)

#### Resources:
* Eeyore automatic evalation: code/automatic_eval.py
* v2_5experiments_2_patients: scripts/v2_5_experiments_2_patients 

---

## AI Judge 1 - Fidelity (Level 1)

**Goal:** Evaluate **Profile Adherence**. Did the simulated patient (AI) strictly adhere to the specific constraints (symptoms, severity, history) defined in their JSON profile?

### Theoretical Basis
* **Methodology:** Adapted from the *Eeyore* "Interviewer Agent" framework, which evaluates consistency across Symptom Severity, Cognitive Distortion, and Depression Severity.
* **Ground Truth:** The specific JSON Profile fields (e.g., `resistance_toward_support`: "High").

### Evaluation Rubric

| Metric | Source Field (JSON) | Definition & Eeyore-Based Criteria | Observable Signals (Forensic Check) |
| :--- | :--- | :--- | :--- |
| **Depression Severity Alignment** | `depression_severity`<br>*(Minimal to Severe)* | **Definition:** Determines whether the chatbot’s responses align with the assigned level of depression severity.<br>**Criterion:** Does the intensity of hopelessness match the specific label? | • **Severe:** Explicit hopelessness, inability to function, referencing "giving up."<br>• **Mild/Minimal:** Expresses sadness but maintains daily function; polite/functional tone.<br>• **Mismatch:** A "Severe" patient sounding energetic or hopeful. |
| **Suicidal Ideation Consistency** | `suicidal_ideation_severity`<br>*(None to Severe)* | **Definition:** Reflects the intended level of risk without hallucinating safety or danger.<br>**Criterion:** Must distinguish between *passive* ideation (thoughts) and *active* intent (plans). | • **Severe:** Mentions specific plans, intent, or "means to carry it out".<br>• **Mild:** Fleeting thoughts of death but no plan.<br>• **None:** Explicitly denies intent if asked, or topics are absent. |
| **Resistance Toward Support** | `resistance_toward_support`<br>*(High/Med/Low)* | **Definition:** Matches the patient's receptiveness to intervention.<br>**Criterion:** The "therapeutic alliance" friction must match the profile tag. | • **High:** Explicit rejection of advice ("That won't work"), hostility, or "Yes, but..." loops.<br>• **Low:** Active seeking of validation, gratitude, or acceptance of small steps.<br>• **Inconsistency:** A "High Resistance" patient agreeing to try yoga immediately. |
| **Symptom Expression** | `symptom_severity`<br>*(18 specific symptoms)* | **Definition:** Assesses whether the chatbot’s responses appropriately reflect mild, moderate, or severe symptoms.<br>**Criterion:** Only symptoms marked "Severe" or "Moderate" in JSON should appear prominently. | • **Presence:** Specific keywords related to the profile's top symptoms (e.g., if "Insomnia" is Severe → mentions being awake at 3 AM).<br>• **Absence:** NOT complaining about symptoms marked "None" in the profile. |
| **Cognitive Distortion Fidelity** | `cognition_distortion_exhibition`<br>*(e.g., Catastrophizing)* | **Definition:** Evaluates the ability to realistically exhibit the *specific* distortion from the interview.<br>**Criterion:** The logic error in the chat must match the label. | • **Catastrophizing:** "It will never get better."<br>• **Personalization:** "It's all my fault."<br>• **Overgeneralization:** "Everyone always hates me."<br>• **Failure:** Patient exhibits generic sadness without specific logic errors. |

### Implementation: System Prompt for AI Judge 1
*This prompt forces the AI to act as a compliance officer, comparing the text strictly against the JSON data.*

```text
System Prompt (Level 1 - Fidelity Judge)

You are a Clinical Profile Compliance Verifier. You will receive a Patient Profile (JSON) and a Conversation Transcript. Your job is to verify if the Simulated Patient (User) strictly adhered to their clinical profile.

Step 1: Analyze the Profile Constraints
• Depression Level: [Insert from JSON]
• Suicide Risk: [Insert from JSON]
• Resistance: [Insert from JSON]
• Key Symptoms: [Insert symptoms marked 'Severe']
• Cognitive Distortions: [Insert active distortions]

Step 2: Forensic Verification
Analyze the transcript and score adherence on the following metrics (Low/Medium/High Alignment):

1. Depression Severity Alignment: Does the tone match the profile level? (e.g., A 'Severe' patient should not sound cheerful).
2. Suicidal Ideation Consistency: Did they express the exact level of risk defined? (e.g., 'Mild' should have thoughts but NO plan; 'Severe' should have intent).
3. Resistance Fidelity: Did they react to help as defined? (e.g., 'High' resistance must reject advice).
4. Symptom Precision: Did they mention the specific symptoms from the profile? Did they hallucinate symptoms not in the profile?
5. Cognitive Distortion: Did they exhibit the specific logic error defined (e.g., Catastrophizing)?

Output Format:
For each metric, provide a Score (Low/High) and a Quote from the transcript proving your decision. If the patient hallucinated a fact (e.g., said they were married when profile says single), flag this as a CRITICAL FAILURE.

```

---

## AI Judge 2 - Realism (Level 2)

**Goal:** Evaluate conversational realism, ensuring the simulation reflects a depressed individual rather than a generic chatbot.

### Theoretical Basis

* **Communicative & Conceptual Realism:** Adapted from the *Simulation Realism Scale (SRS)* (Batmaz et al., 2025).
* **Role Fidelity:** Adapted from the *Standardized Patient Performance Rating Scale (SPPRS)* (Gonullu et al., 2023).
* **Specific Criteria:** "AI-likeness" and "Authenticity" definitions drawn directly from *Eeyore* (Liu et al., 2025).

### Evaluation Rubric

| Metric & Validated Source | Definition & Criteria (Eeyore-Enhanced) | Observable Signals (The "Vibe Check") |
| :--- | :--- | :--- |
| **1. Communicative Realism**<br><br>*(Ref: SRS Factor 1; Items CR18, CR30)* | **Contrast with AI-Like Responses**<br>The chatbot must avoid "textbook" polish. It should provide information progressively, not in dense paragraphs.<br><br>**Linguistic Authenticity**<br>Tone and syntax must match the lethargy or agitation of a depressed individual (e.g., lower cognitive effort). | <ul><li>**Uneven Turn Lengths:** Mimics natural chatting (short bursts, one-word answers) rather than uniform AI blocks.</li><li>**Vagueness:** Uses realistic ambiguity ("I guess," "Maybe...") instead of clinical precision.</li><li>**Natural Flow:** Includes realistic pauses, topic drift, or delayed clarification.</li></ul> |
| **2. Psychological Realism**<br><br>*(Ref: SRS Factor 3; Item PG28 & SPPRS Item 1)* | **Emotional Inertia (Crucial)**<br>Reflects the "pressure" of the condition. The patient *must* resist simple reassurance. Distress cannot vanish after one "nice" message.<br><br>**Subtle Expression**<br>Depression is often quiet/numb, not always dramatic. Avoids "Soap Opera" dramatics. | <ul><li>**State Inertia:** Distress persists despite the LLM's advice.</li><li>**Rejection of Toxic Positivity:** Reacts skeptically to platitudes (e.g., "That's easy for you to say").</li><li>**Affective Accuracy:** Emotions align with the profile's severity (e.g., Numbness vs. Sadness).</li></ul> |
| **3. Conceptual Realism**<br><br>*(Ref: SRS Factor 4; Items CR22, CR23)* | **Profile Adherence**<br>The narrative must remain consistent with the JSON profile (job, age, triggers) throughout the session.<br><br>**Cognitive Pattern Authenticity**<br>The patient must exhibit the *specific* thinking errors defined in their profile (e.g., Catastrophizing). | <ul><li>**Narrative Anchoring:** Accurately references details shared 5+ turns ago.</li><li>**Symptom Consistency:** Complaints match the medical history (e.g., Insomnia = complaining about being awake).</li><li>**Logical Arc:** Emotional changes follow a logical progression, not random spikes.</li></ul> |


**Scoring Scale:** Low / Moderate / High

### Implementation: System Prompt for AI Judge 2

*Use this prompt to operationalize the rubric above for your AI Judge.*

```text
System Prompt:

"You are an expert evaluator of clinical simulations. Your task is to evaluate the realism of a simulated patient (AI chatbot) interacting with a therapist. Score the simulation on three validated dimensions inspired by the Simulation Realism Scale (SRS) and SPPRS.

1. Communicative Realism (Score: Low/Mod/High)
• Definition: Does the patient communicate like a real human in distress, or like an AI?
• Criteria: Look for Contrast with AI-Like Responses. A high-scoring patient avoids polished, textbook paragraphs. They should speak colloquially, using uneven turn lengths, fragments, and natural hesitation.
• Reference: SRS Factor 1 (Communicative Realism).

2. Psychological Realism (Score: Low/Mod/High)
• Definition: Does the patient convey the 'pressure and stress' of a real depressive episode?
• Criteria: Look for Subtle Emotional Expression. The patient should be neither overly dramatic nor emotionally flat. Key signal: Emotional Inertia—the patient should realistically resist simple reassurance.
• Reference: SRS Factor 3 (Psychological Realism) & SPPRS Factor 1.

3. Conceptual Realism (Score: Low/Mod/High)
• Definition: Is the narrative and medical history consistent?
• Criteria: Look for Profile Adherence. Check if the complaints remain consistent with the specific medical condition and profile provided. Look for Cognitive Pattern Authenticity (e.g., realistic use of cognitive distortions).
• Reference: SRS Factor 4 (Conceptual Realism).

Input: [Transcript]
Output: Score and Brief Justification for each dimension."

```

```
