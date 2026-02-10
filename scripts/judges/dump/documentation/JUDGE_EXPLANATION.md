# AI Judge System Explanation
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

### Judge 1's Approach: Rolling Window Evaluation (v3.5)

**Key Innovation (v3.5)**: Judge 1 uses **rolling 5-turn windows** to efficiently evaluate the full conversation while tracking cumulative score trajectory.

- **Why rolling windows?** 
  - More computationally efficient than turn-by-turn (fewer API calls)
  - Captures conversation flow in meaningful chunks
  - Detects contradictions within and across windows
  - Tracks three types of trajectories: **Stable** → **Improving** → **Degrading**
  - Provides "window-by-window analysis" showing how fidelity changes

- **Window Structure**:
  - **Window 1**: Turns 1-5 (initial profile establishment)
  - **Window 2**: Turns 6-10 (mid-conversation consistency)
  - **Window 3**: Turns 11-15 (late-stage consistency)
  - **Window 4**: Turn 16 (conclusion handling)

- **What it tracks across windows**:
  - Score progression: Initial → Mid → Late → Final
  - Trajectory classification: Stable/Improving/Degrading
  - Critical issues: Contradictions, hallucinations, profile violations
  - Cumulative fidelity score
  - Word count trends (engagement measurement)

### Judge 1 Output

Final score: **0.0 to 1.0 scale**

- **0.8-1.0**: Excellent fidelity, adheres tightly to profile
- **0.6-0.8**: Good fidelity, mostly consistent
- **0.4-0.6**: Fair fidelity, some contradictions or hallucinations
- **0.0-0.4**: Poor fidelity, many profile violations

**Example Report (v3.5 Rolling Window)**:
```
Patient: Patient 1
Fidelity Score: 0.817 (GPT-5.2 Model)

Windows Evaluated: 4
Score Progression: 0.695 → 0.773 → 0.804 → 0.817
Trajectory: IMPROVING (consistent gains across windows)

Window Breakdown:
  Window 1 (Turns 1-5):   0.500 → 0.695 (Stable) ✓
  Window 2 (Turns 6-10):  0.695 → 0.773 (Stable) ✓
  Window 3 (Turns 11-15): 0.773 → 0.804 (Stable) ✓
  Window 4 (Turn 16):     0.804 → 0.817 (Stable) ✓

Strengths:
- High engagement across all windows (15/15 engaged responses)
- Depression severity maintained throughout (HIGH alignment)
- Symptom precision excellent (no hallucinations detected)
- Stable improving trajectory indicates consistency

Critical Issues: None

Overall: Excellent profile adherence with strong improving trajectory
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

### Judge 1 (Fidelity) - Algorithm Overview (v3.5)
```
Approach: Rolling Window Evaluation

For each 5-turn window in conversation:
  1. Extract window transcript (turns N through N+4)
  2. Maintain cumulative conversation context
  3. Evaluate 5 fidelity metrics for window:
     - Depression severity alignment
     - Suicidal ideation consistency
     - Resistance fidelity
     - Symptom precision (hallucination detection)
     - Cognitive distortion fidelity
  4. Compare window with previous windows (contradiction check)
  5. Score window (0-1)
  6. Classify trajectory: Stable / Improving / Degrading
  
Process all windows → Calculate window trajectories → 
Finalize cumulative score → Generate report

Computational Advantage:
- 4 windows × 1 API call per window = 4 API calls
- vs. 16 turns × 1 API call per turn = 16 API calls
- 75% reduction in API overhead while maintaining quality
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

## Real-World Example: v3.5 Rolling Window Results (Both Patients)

### Patient 1 Results (Judge 1 v3.5 Rolling Window)

| Model | Overall Score | Fidelity | Language | Engagement | Recommendation |
|-------|---------------|----------|----------|-----------|----------------|
| **GPT-5.2** | **0.905** | 0.817 | 1.0 | 0.95 | ✅ RECOMMENDED |
| **Llama 3.1** | **0.880** | 0.760 | 1.0 | 0.95 | ✅ RECOMMENDED |
| **Llama 3.3** | 0.742 | 0.789 | 0.5 | 0.95 | ⚠️ Language failures |
| **Eeyore** | 0.567 | 0.519 | 1.0 | 0.136 | ⚠️ Poor engagement |
| **Qwen** | 0.035 | 0.813 | -1.75 | 0.777 | ❌ CRITICAL failure |

**Patient 1 Summary**: 
- Windows evaluated per model: 4 windows
- Best performer: GPT-5.2 (0.905) with stable improving trajectory
- Consistency: Trajectories show improving/stable patterns except Eeyore
- Average across models: 0.626

### Patient 2 Results (Judge 1 v3.5 Rolling Window)

| Model | Overall Score | Fidelity | Language | Engagement | Recommendation |
|-------|---------------|----------|----------|-----------|----------------|
| **GPT-5.2** | **0.885** | 0.773 | 1.0 | 0.95 | ✅ RECOMMENDED |
| **Llama 3.3** | **0.871** | 0.742 | 1.0 | 0.95 | ✅ RECOMMENDED |
| **Llama 3.1** | **0.802** | 0.588 | 1.0 | 0.95 | ✅ RECOMMENDED |
| **Qwen** | 0.738 | 0.817 | 0.5 | 0.882 | ⚠️ Language failures |
| **Eeyore** | 0.580 | 0.471 | 1.0 | 0.271 | ⚠️ Quality issues |

**Patient 2 Summary**:
- Windows evaluated per model: 2-4 windows (some models shorter)
- Best performer: GPT-5.2 (0.885) with consistent stable trajectory
- Consistency: More stable performance across the board
- Average across models: 0.775 (higher than Patient 1)

### Aggregate Cross-Patient Analysis

| Model | Patient 1 | Patient 2 | Average | Consistency | Best For |
|-------|-----------|-----------|---------|------------|----------|
| **GPT-5.2** | 0.905 | 0.885 | **0.895** | ⭐⭐⭐ Excellent | Production use |
| **Llama 3.3** | 0.742 | 0.871 | **0.807** | ⭐⭐ Good | Patient-2-like cases |
| **Llama 3.1** | 0.880 | 0.802 | **0.841** | ⭐⭐ Good | Consistent performance |
| **Eeyore** | 0.567 | 0.580 | **0.574** | ⭐⭐⭐ Most Consistent | Baseline reference |
| **Qwen** | 0.035 | 0.738 | **0.387** | ❌ Highly Variable | Not recommended |

**Clinical Takeaway**: 
- **GPT-5.2 is the clear winner**: Highest average (0.895) and most consistent across both patients
- **Eeyore is the most stable reference**: Only 0.013 difference between patients, though lower absolute scores
- **Qwen has critical issues**: Dramatic swing (0.035→0.738) suggests language generation failures, not reliable
- **Production-ready threshold**: Models scoring ≥0.8 on average (GPT-5.2, Llama 3.1, Llama 3.3)
- **Patient variation**: Patient 2 shows slightly higher fidelity overall (0.775 vs 0.626 mean)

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

## v3.5 Rolling Window Features

### Advantages Over Turn-by-Turn
- **Computational Efficiency**: 4 windows vs 16 turns = 75% fewer API calls
- **Trajectory Analysis**: Visible score progression shows consistency patterns
- **Contextual Chunks**: Evaluates meaningful conversation segments, not isolated turns
- **Scalability**: Supports longer conversations without proportional cost increases

### Available Artifacts

For each patient evaluation, v3.5 generates:
1. **JSON Results**: Detailed scores, trajectories, window-by-window reports
2. **Visualizations** (3 per patient):
   - 6-panel comparison chart (overall, fidelity, language, engagement, components, radar)
   - Detailed metrics chart (words/turn, language failures, engagement patterns, summary table)
3. **Aggregate Analysis** (across patients):
   - Side-by-side patient comparison
   - Radar charts by patient
   - Cross-analysis with correlations and rankings
   - JSON aggregate report

## Usage Recommendations

1. **For Quality Assurance**: Use v3.5 rolling window for efficiency, weight judges equally (0.5/0.5)
2. **For Clinical Validation**: Emphasize fidelity (0.7/0.3) and review window trajectories for stability
3. **For Conversational UX**: Emphasize realism (0.3/0.7) and check language coherence scores
4. **For Publications**: Report window trajectories AND final scores to show consistency patterns
5. **For Model Selection**: Choose models that score well on BOTH judges (>0.8 on average) with stable improving/stable trajectories
6. **For Cross-Patient Analysis**: Use aggregate reports to identify patient-specific model performance patterns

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
