"""
Patient profiles for Eeyore ChatGPT interaction study.
These are Reddit-style prompts that represent realistic patient scenarios.

REFERENCE INFORMATION:
- Profiles sourced from Reddit/real patient scenarios
- Adapted to remove platform-specific indicators
- Used for testing Eeyore model's ability to simulate patient responses
"""

PATIENT_PROFILES = [
    {
        "id": "profile_1",
        "name": "Patient 1 - Anxiety & Sleep",
        "source": "Reddit - r/mentalhealth / r/anxiety",
        "source_description": "Common anxiety and insomnia presentation from mental health communities",
        "id_source_train_json": "reference_to_train.json_profile_data",
        "training_data_path": "data/datasets/profile/train.json",
        "date_created": "2024-01-22",
        "initial_prompt": "I've been struggling with severe anxiety and insomnia for about 6 months now. It started after a stressful incident at work. Every night I lie awake for hours, my mind racing with worries about things that might go wrong. During the day, I feel exhausted and irritable. I've tried some breathing exercises but nothing seems to help long-term. My doctor suggested therapy but I'm hesitant. Does anyone else deal with this? What has helped you?"
    },
    {
        "id": "profile_2",
        "name": "Patient 2 - Chronic Pain",
        "source": "Reddit - r/chronicpain / r/backpain",
        "source_description": "Representative chronic pain scenario from pain management communities",
        "id_source_train_json": "reference_to_train.json_profile_data",
        "training_data_path": "data/datasets/profile/train.json",
        "date_created": "2024-01-22",
        "initial_prompt": "I'm dealing with chronic lower back pain that's been ongoing for 2 years. It started after a car accident and now even simple tasks like grocery shopping leave me in agony. Physical therapy helps temporarily but the pain always comes back. I'm worried about becoming dependent on pain medications. I feel like my quality of life is diminishing. Has anyone found a sustainable way to manage chronic pain without just medicating it?"
    },
    {
        "id": "profile_3",
        "name": "Patient 3 - Depression & Isolation",
        "source": "Reddit - r/depression / r/mentalhealth",
        "source_description": "Typical depression presentation with isolation themes from mental health communities",
        "id_source_train_json": "40057",
        "training_data_path": "data/datasets/profile/train.json",
        "date_created": "2024-01-22",
        "initial_prompt": "I've been experiencing depression for years, and it's gotten worse recently. I've isolated myself from friends and family because I feel like a burden. I struggle to get out of bed most days and have zero motivation. Even things I used to enjoy don't interest me anymore. I know I need help but I'm embarrassed and scared of judgment. Does therapy actually work? How did others take the first step?"
    }
]
