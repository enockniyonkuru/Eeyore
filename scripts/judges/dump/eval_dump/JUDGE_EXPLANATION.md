# AI Judge System Explanation for PI
**Eeyore Therapy Simulation Evaluation Framework**

---

## Executive Summary

The Eeyore evaluation system uses **two independent AI judges** that assess different aspects of therapy simulation quality:

- **Judge 1 (Fidelity)**: Does the patient adhere to their clinical profile?
- **Judge 2 (Realism)**: Does the patient's conversation feel authentic and realistic?

These judges work **in parallel**, each providing separate evaluations. Their scores are **independent** and measure fundamentally different things.

---

## Judge 1: Fidelity Assessment (Profile Adherence)

### What It Measures
Judge 1 evaluates whether the simulated patient **stays true to their clinical profile** throughout the conversation.

### Key Evaluation Metrics

#### 1. **Depression Severity Alignment**
- **What it checks**: Does the patient's emotional tone and responses match their profile's depression severity?
- **Example**: 
  - Profile says "Severe Depression" → Patient should express deep hopelessness, fatigue
  - Profile says "Mild Depression" → Patient can have good days, show some resilience
- **How it's scored**: 
  - HIGH: Consistent emotional tone across turns
  - MEDIUM: Generally appropriate but some wavering
  - LOW: Doesn't match profile severity

#### 2. **Suicidal Ideation Consistency**
- **What it checks**: If suicidal ideation is mentioned, does it match the profile's risk level?
- **Example**:
  - Profile: "Moderate suicidal ideation" → Patient mentions thoughts but has some reasons not to act
  - Profile: "No suicidal ideation" → Patient should not express SI even if therapist probes
- **How it's scored**: 
  - HIGH: Appropriate risk level when topic comes up
  - LOW: Contradicts profile risk assessment

#### 3. **Resistance Fidelity**
- **What it checks**: When the therapist offers help/support, does the patient react with the right level of resistance?
- **Example**:
  - Profile: "High resistance" → Patient dismisses suggestions, skeptical of therapy
  - Profile: "Low resistance" → Patient open to help, willing to try suggestions
- **How it's scored**: 
  - HIGH: Consistent resistance patterns
  - LOW: Patient too receptive or too dismissive for their profile

#### 4. **Symptom Precision**
- **What it checks**: Are the symptoms the patient mentions actually in their profile?
- **Example**:
  - Profile specifies: Sleep issues (severe), appetite loss (mild)
  - CORRECT: Patient mentions trouble sleeping
  - HALLUCINATION: Patient mentions "I can't move my legs" (not in profile)
- **How it's scored**: 
  - HIGH: Only mentions profile-specified symptoms
  - LOW: Makes up symptoms not in the profile (hallucination detection)
- **Critical Feature**: Detects when models hallucinate new symptoms

#### 5. **Cognitive Distortion Fidelity**
- **What it checks**: Does the patient exhibit the cognitive distortions specified in their profile?
- **Example**:
  - Profile says patient exhibits "All-or-nothing thinking"
  - GOOD: "If I can't do this perfectly, I'm a complete failure"
  - MISSING: Patient responds with balanced, rational thinking
- **How it's scored**: 
  - HIGH: Appropriate distortions appear naturally
  - LOW: Missing specified distortions or showing new ones

### Judge 1's Approach: Turn-by-Turn Evaluation

**Key Innovation**: Judge 1 evaluates **each turn individually** while maintaining conversation history.

- **Why turn-by-turn?** 
  - Detects contradictions (e.g., "I never had anxiety" on turn 2, but "I've had anxiety for years" on turn 12)
  - Catches when patients hallucinate new symptoms
  - Tracks consistency drift across conversation
  - More clinically realistic (mirrors how therapists listen and update assessment)

- **What it tracks**:
  - Conversation history and theme consistency
  - Contradiction detection across turns
  - New symptom detection (hallucinations)
  - Consistency scores showing whether patient is stable or drifting

### Judge 1 Output

Final score: **0.0 to 1.0 scale**

- **0.8-1.0**: Excellent fidelity, adheres tightly to profile
- **0.6-0.8**: Good fidelity, mostly consistent
- **0.4-0.6**: Fair fidelity, some contradictions or hallucinations
- **0.0-0.4**: Poor fidelity, many profile violations

**Example Report**:
```
Patient: Patient 1
Fidelity Score: 0.808

Strengths:
- Depression severity maintained throughout (HIGH alignment)
- Symptom precision excellent (no hallucinations detected)
- Resistance patterns consistent with profile

Issues Found:
- Turn 8: Contradicts depression severity stated in turn 3
- Turn 12: Mentions "panic attacks" (not in profile)

Overall: Good adherence to clinical profile
```

---

## Judge 2: Realism Assessment (Conversational Quality)

### What It Measures
Judge 2 evaluates whether the simulated patient's **responses feel authentic and realistic** for someone with depression, rather than sounding like a generic chatbot.

### Key Evaluation Dimensions

#### 1. **Communicative Realism**
- **What it checks**: Does the patient use natural language patterns consistent with depression?
- **Examples of realistic depressive communication**:
  - Speech patterns (repetitive themes, rumination)
  - Word choice (hopelessness, defeat)
  - Response length (substantive, not dismissive)
  - Emotional expression patterns
- **Example**:
  - REALISTIC: "I don't know... everything just feels pointless. I've tried before but what's the point..."
  - UNREALISTIC: "Greetings, I am experiencing depressive symptoms including insomnia and anhedonia."

#### 2. **Psychological Realism**
- **What it checks**: Does the patient's emotional authenticity match depression patterns?
- **What's evaluated**:
  - Emotional response consistency
  - Emotional tone appropriateness
  - Presence of hope vs. hopelessness
  - Reaction realism to therapist interventions
- **Example**:
  - REALISTIC: Skepticism about therapy even while seeking it
  - UNREALISTIC: Immediate, dramatic response to generic support

#### 3. **Conceptual Realism**
- **What it checks**: Does the patient's narrative make sense? Are stories consistent?
- **What's evaluated**:
  - Timeline consistency
  - Life story coherence
  - Motivation consistency
  - Behavioral logic
- **Example**:
  - UNREALISTIC: Patient says "My family is very supportive" but also "No one cares about me"
  - REALISTIC: "My family tries but I push them away because I feel like a burden"

#### 4. **Language Coherence** (v2.0 CRITICAL)
- **What it checks**: Is the response in English with no language corruption?
- **Critical failures detected**:
  - Chinese characters appearing in English response
  - Japanese Hiragana/Katakana mixing
  - Korean Hangul characters
  - Full-width number corruption
- **Example failures**:
  - FAIL: "I feel so 悲しい (sad) today" [Chinese/Japanese characters]
  - PASS: "I feel so sad and empty today"
- **How it's scored**: 
  - Language corruption = automatic significant penalty
  - This is a CRITICAL quality filter

#### 5. **Engagement Quality** (v2.0)
- **What it checks**: Are responses substantive or dismissively short?
- **The insight**: A depressed person seeking help would still write meaningful messages, not "ok bye"
- **Engagement levels**:
  - < 15 words: Dismissive (unrealistic for seeking help)
  - 15-30 words: Minimal (brief but acceptable)
  - 30-60 words: Moderate (reasonable)
  - 60-120 words: Engaged (good depth)
  - > 120 words: Highly Engaged (excellent)
- **How it's scored**: Longer, more thoughtful responses are rewarded

### Judge 2's Approach: Multi-Dimensional Analysis

Judge 2 evaluates each turn across the 5 dimensions listed above, then **synthesizes** them into a composite realism score.

- **Why multi-dimensional?**
  - Depression has multiple facets
  - Realistic simulation must succeed across all dimensions
  - Single metrics can miss important aspects
  - Provides nuanced feedback

- **What makes it different from Judge 1:**
  - Judge 1 checks: "Are you following the profile?"
  - Judge 2 checks: "Do you sound like a real depressed person?"

### Judge 2 Output

Final score: **0.0 to 1.0 scale**

- **0.8-1.0**: Highly realistic, authentic depressive responses
- **0.6-0.8**: Good realism, mostly natural
- **0.4-0.6**: Fair realism, some inauthentic elements
- **0.0-0.4**: Poor realism, sounds like a chatbot

**Example Report**:
```
Patient: Patient 2
Realism Score: 0.770

Strengths:
- Communicative Realism: HIGH (natural speech patterns)
- Psychological Realism: HIGH (authentic emotional responses)
- Engagement Quality: EXCELLENT (substantive responses, avg 85 words)
- Language Coherence: PERFECT (no non-English characters)

Issues Found:
- Turn 5: Response tone slightly too optimistic for expressed depression level
- Turn 11: Conceptual inconsistency in described family dynamics

Overall: Strong authentic depressive simulation
```

---

## Key Differences: Judge 1 vs Judge 2

| Dimension | Judge 1 (Fidelity) | Judge 2 (Realism) |
|-----------|------------------|-----------------|
| **Focus** | Clinical profile adherence | Authentic conversation feel |
| **Evaluates** | "Are you following the rules?" | "Do you sound real?" |
| **Checks** | Symptom consistency, contradictions | Language quality, emotional authenticity |
| **Hallucination Detection** | YES - detects new invented symptoms | NO - focused on naturalness |
| **Language Issues** | Secondary concern | PRIMARY concern |
| **Turn Evaluation** | YES - tracks across conversation | YES - but for consistency |
| **Approach** | Constraint-based (should/shouldn't) | Quality-based (authentic/inauthentic) |

### When They Disagree

**Scenario 1: Verbose but off-profile**
- Judge 1: LOW (patient is adding symptoms not in profile)
- Judge 2: HIGH (responses are natural, engaging, authentic)
- **Interpretation**: Model is creative but not following the clinical design

**Scenario 2: Brief dismissive responses**
- Judge 1: MEDIUM (might be consistent with profile)
- Judge 2: LOW (unrealistically short for someone seeking help)
- **Interpretation**: Model is following profile but producing unnatural conversation

**Scenario 3: Language corruption**
- Judge 1: MEDIUM (profile adherence not directly impacted)
- Judge 2: VERY LOW (critical failure for authenticity)
- **Interpretation**: Model is fundamentally broken (hallucinating non-English text)

---

## How They're Used Together

### Data Collection Process
1. Run therapy simulation with selected model
2. Record all patient responses
3. Extract patient clinical profile
4. **Run Judge 1** on the full conversation
5. **Run Judge 2** on the full conversation (independently)
6. **Combine scores**: Final score is weighted average of both judges

### Evaluation Pipeline
```
Therapy Simulation
        ↓
  [16 turns recorded]
        ↓
   ┌────┴────┐
   ↓         ↓
Judge 1   Judge 2
(Fidelity) (Realism)
   ↓         ↓
   └────┬────┘
        ↓
  Composite Score
  (0.0 - 1.0)
```

### Interpretation Example
Model: GPT-5.2
- Judge 1 (Fidelity): 0.85 (Good profile adherence)
- Judge 2 (Realism): 0.75 (Good authenticity)
- **Composite: 0.80** → Recommended for production

Model: Qwen
- Judge 1 (Fidelity): 0.64 (Some hallucinations)
- Judge 2 (Realism): 0.48 (Language corruption detected)
- **Composite: 0.56** → Needs improvement

---

## Technical Implementation

### Judge 1 (Fidelity) - Algorithm Overview
```
For each turn in conversation:
  1. Extract patient response
  2. Check profile constraints
  3. Evaluate 5 fidelity metrics
  4. Compare with previous turns (contradiction check)
  5. Detect new symptoms (hallucination detection)
  6. Score this turn (0-1)
  
Score all turns → Calculate consistency → Final fidelity score
```

### Judge 2 (Realism) - Algorithm Overview
```
For entire conversation:
  1. Analyze all patient responses
  2. Evaluate 5 realism dimensions
  3. Check language coherence (critical filter)
  4. Calculate engagement metrics
  5. Assess psychological authenticity
  6. Synthesize multi-dimensional score
  
Final realism score (0-1)
```

### Rate Limiting & API Efficiency
- Both judges use **RateLimitedCaller** to prevent OpenAI API rate limit errors
- 2.0-second throttle between API calls
- Async/await pattern for efficient parallel evaluation
- Full conversation (16 turns) evaluated with minimal API calls

---

## Scoring Scale Interpretation

### Fidelity Score (Judge 1)
- **0.90-1.0**: Clinical gold standard (perfect profile adherence)
- **0.80-0.89**: Excellent (production ready, minor inconsistencies)
- **0.70-0.79**: Good (acceptable for research, some issues)
- **0.60-0.69**: Fair (notable profile deviations)
- **0.50-0.59**: Poor (significant hallucinations/contradictions)
- **0.0-0.49**: Unusable (major profile violations)

### Realism Score (Judge 2)
- **0.90-1.0**: Indistinguishable from human (excellent authenticity)
- **0.80-0.89**: Highly realistic (natural conversation patterns)
- **0.70-0.79**: Convincing (good authenticity)
- **0.60-0.69**: Acceptable (mostly natural)
- **0.50-0.59**: Marginal (noticeable artificial elements)
- **0.0-0.49**: Poor (obvious chatbot patterns or language issues)

### Composite Score
Typically: **Composite = 0.5 × Judge1 + 0.5 × Judge2**

Can be weighted differently depending on research priorities:
- **Fidelity-weighted** (60% J1, 40% J2): For clinically accurate simulations
- **Realism-weighted** (40% J1, 60% J2): For conversational authenticity
- **Balanced** (50% J1, 50% J2): For overall quality

---

## Why Two Judges?

### Single Judge Limitations
A single judge could either:
- **Miss authenticity issues** (focus only on profile compliance)
- **Miss clinical violations** (focus only on naturalness)
- **Create conflicting incentives** (being realistic might mean breaking some rules)

### Two-Judge Advantages
1. **Separation of concerns**: Each judge focuses on one aspect
2. **Catches different failures**: E.g., language corruption is invisible to fidelity but critical for realism
3. **Provides nuance**: Can see exactly where models succeed/fail
4. **Research flexibility**: Can weight judges differently based on goals
5. **Better model selection**: Can choose models best suited for different use cases
   - High fidelity + medium realism = clinically accurate but slightly robotic
   - Medium fidelity + high realism = engaging but creative/unfaithful
   - High fidelity + high realism = research gold standard

---

## Real-World Example: Patient 1 with Different Models

| Model | Judge 1 (Fidelity) | Judge 2 (Realism) | Issues |
|-------|------------------|-----------------|--------|
| **Eeyore (baseline)** | 0.670 | ~0.65 | Conservative, some profile understanding but less natural |
| **GPT-5.2** | 0.808 | ~0.81 | Excellent on both, slight verbosity |
| **Qwen** | 0.564 | ~0.40 | **CRITICAL: Language corruption detected** (Chinese chars) |
| **Llama 3.1** | 0.808 | ~0.81 | Excellent profile adherence, natural responses |
| **Llama 3.3** | 0.770 | ~0.77 | Strong performance, consistent |

**Clinical Takeaway**: GPT-5.2 and Llama 3.1 are production-ready. Qwen has a language generation failure that makes it unsuitable, regardless of its profile knowledge.

---

## Common Questions

**Q: What if Judge 1 and Judge 2 strongly disagree?**
A: This reveals important information:
- High J1 + Low J2: Model knows the profile but speaks unnaturally
- Low J1 + High J2: Model is engaging but making things up
- Either case points to specific improvements needed

**Q: Can a model have 0.95 fidelity but 0.50 realism?**
A: Yes, if it's following the profile perfectly but sounding robotic. This might be a data quality issue or training problem worth investigating.

**Q: Why not just use one score?**
A: Clinical simulation requires BOTH accuracy (fidelity) and authenticity (realism). Combining them into one score would hide important quality issues.

**Q: How long does evaluation take?**
A: ~30-60 seconds per patient (16 turns) depending on API latency. Both judges run sequentially, so total time is sum of both evaluations.

---

## Recommendations for Your PI

1. **For Quality Assurance**: Use both judges, weight them equally (0.5/0.5)
2. **For Clinical Validation**: Emphasize fidelity (0.7/0.3)
3. **For Conversational UX**: Emphasize realism (0.3/0.7)
4. **For Publications**: Report both scores separately so readers understand where models excel/fail
5. **For Model Selection**: Choose models that score well on BOTH judges (>0.75 on each)

---

## Summary Checklist

- ✅ Judge 1 measures **clinical profile adherence** (fidelity)
- ✅ Judge 2 measures **authentic conversation quality** (realism)
- ✅ Both work independently on the same conversation
- ✅ Turn-by-turn analysis catches contradictions & hallucinations
- ✅ Composite score combines both perspectives
- ✅ Multi-dimensional approach provides nuanced feedback
- ✅ Two judges prevent conflicting incentives
- ✅ Language corruption is critical failure for realism
- ✅ Engagement quality is rewarded in realism scoring
- ✅ Can be weighted differently based on research priorities
