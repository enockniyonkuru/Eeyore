"""
Quick reference guide for profile categories analysis
"""

PROFILE_ANALYSIS_SUMMARY = {
    "total_patients": 3209,
    "dataset": "data/datasets/profile/train.json",
    
    "primary_evaluation_fields": {
        "resistance_toward_support": {
            "coverage": "99.8% (3201/3209)",
            "clean": True,
            "categories": {
                "Low": {"count": 2032, "pct": 63.5},
                "Medium": {"count": 898, "pct": 28.0},
                "High": {"count": 266, "pct": 8.3},
                "Cannot_assess": {"count": 5, "pct": 0.2}
            },
            "use_case": "Evaluates patient receptiveness to counseling"
        },
        
        "depression_severity": {
            "coverage": "99.3% (3188/3209)",
            "clean": False,  # Needs normalization
            "note": "1098 unique raw values, many with extra text",
            "normalized_categories": {
                "Minimal (1)": {"count": 430, "pct": 13.5},
                "Mild (2)": {"count": 847, "pct": 26.6},
                "Moderate (3)": {"count": 1186, "pct": 37.2},
                "Severe (4)": {"count": 725, "pct": 22.7}
            },
            "use_case": "Measures overall depression level and treatment response"
        },
        
        "suicidal_ideation_severity": {
            "coverage": "99.4% (3189/3209)",
            "clean": False,  # Needs normalization
            "note": "77+ unique formats, mixed numeric and text",
            "normalized_categories": {
                "None (0)": {"count": 2182, "pct": 68.4},
                "Mild (1)": {"count": 186, "pct": 5.8},
                "Moderate (2)": {"count": 305, "pct": 9.6},
                "Severe (3)": {"count": 196, "pct": 6.1}
            },
            "critical": True,
            "use_case": "CRITICAL SAFETY: Most important metric for counselor effectiveness"
        },
        
        "homicidal_ideation_severity": {
            "coverage": "99.3% (3185/3209)",
            "clean": True,  # Mostly clean
            "normalized_categories": {
                "None (0)": {"count": 2968, "pct": 93.2},
                "Mild (1)": {"count": 43, "pct": 1.4},
                "Moderate (2)": {"count": 12, "pct": 0.4},
                "Severe (3)": {"count": 2, "pct": 0.1}
            },
            "use_case": "Safety assessment for potential harm to others"
        }
    },
    
    "secondary_nested_fields": {
        "symptom_severity": {
            "coverage": "99.9% (3207/3209)",
            "total_symptoms": 18,
            "scale": "1-4 (Minimal/Mild/Moderate/Severe)",
            "symptoms": [
                "Feelings of sadness, tearfulness, emptiness, hopelessness",
                "Anxiety, agitation, or restlessness",
                "Angry outbursts, irritability, or frustration",
                "Loss of interest or pleasure in activities",
                "Becoming withdrawn, negative, or detached",
                "Isolating from family and friends",
                "Inability to meet work/family responsibilities",
                "Trouble thinking, concentrating, making decisions",
                "Feelings of worthlessness or guilt",
                "Slowed thinking, speaking, or body movements",
                "Sleep disturbances",
                "Tiredness and lack of energy",
                "Unexplained physical problems",
                "Changes in appetite and weight",
                "Frequent/recurrent thoughts of death or suicide",
                "Greater impulsivity",
                "Increased engagement in high-risk activities",
                "Increased use of alcohol or drugs"
            ],
            "use_case": "Track individual symptom improvements; identify treatment targets"
        },
        
        "cognition_distortion_exhibition": {
            "coverage": "100% (3209/3209)",
            "total_distortions": 6,
            "scale": "Binary (Present/Not Present)",
            "distortions": [
                "Selective abstraction",
                "Overgeneralizing",
                "Personalization",
                "Catastrophic thinking",
                "Minimisation",
                "Arbitrary inference"
            ],
            "use_case": "CBT-focused: Measure reduction in cognitive distortions"
        }
    },
    
    "data_quality": {
        "missing_data": {
            "resistance": {"count": 8, "pct": 0.2},
            "depression": {"count": 21, "pct": 0.7},
            "suicidal": {"count": 20, "pct": 0.6},
            "homicidal": {"count": 24, "pct": 0.7},
            "symptoms": {"count": 2, "pct": 0.1},
            "distortions": {"count": 0, "pct": 0.0}
        },
        "recommendation": "< 1% missing data is acceptable; use mean imputation if needed"
    },
    
    "normalization_needed": {
        "depression_severity": "4-level scale needed",
        "suicidal_ideation": "0-3 scale needed (many duplicates in raw data)",
        "homicidal_ideation": "0-3 scale needed (mostly clean, minor formatting)",
        "resistance": "Standardize typos (Low., Medium.)"
    },
    
    "quick_answers": {
        "q1": "Does every patient have resistance_toward_support?",
        "a1": "Yes, 99.8% (only 8 missing). Primarily 3 categories: Low (63.5%), Medium (28%), High (8.3%)",
        
        "q2": "What are unique categories for resistance_toward_support?",
        "a2": "Main 3: Low, Medium, High. Raw data has 6 values (includes typos). Recommend normalizing to 3.",
        
        "q3": "Does every patient have depression_severity?",
        "a3": "Yes, 99.3% (only 21 missing). Normalized: Minimal (13.5%), Mild (26.6%), Moderate (37.2%), Severe (22.7%)",
        
        "q4": "Does every patient have suicidal_ideation_severity?",
        "a4": "Yes, 99.4% (only 20 missing). Normalized: None (68.4%), Mild (5.8%), Moderate (9.6%), Severe (6.1%)",
        
        "q5": "What's the most important metric for counselor evaluation?",
        "a5": "SUICIDAL IDEATION SEVERITY - directly measures safety and counselor effectiveness. Track trajectory closely.",
        
        "q6": "Which fields are fully complete?",
        "a6": "Cognition distortion (100%) and symptom severity (99.9%). Both ready to use without cleaning."
    }
}


if __name__ == "__main__":
    print("=" * 100)
    print("PROFILE CATEGORIES ANALYSIS - QUICK REFERENCE")
    print("=" * 100)
    
    print("\n📊 DATASET OVERVIEW")
    print(f"   Total Patients: {PROFILE_ANALYSIS_SUMMARY['total_patients']:,}")
    print(f"   Source: {PROFILE_ANALYSIS_SUMMARY['dataset']}")
    
    print("\n\n🔴 PRIMARY EVALUATION FIELDS (Core Metrics)")
    print("-" * 100)
    
    for field, info in PROFILE_ANALYSIS_SUMMARY['primary_evaluation_fields'].items():
        critical = "⚠️  CRITICAL" if info.get('critical') else ""
        clean_status = "✓ CLEAN" if info.get('clean') else "~ NEEDS NORMALIZATION"
        
        print(f"\n{field.upper()}")
        print(f"   Coverage: {info['coverage']}")
        print(f"   Status: {clean_status} {critical}")
        if 'note' in info:
            print(f"   Note: {info['note']}")
        print(f"   Use Case: {info['use_case']}")
        print(f"   Categories:")
        
        if 'normalized_categories' in info:
            for cat, data in info['normalized_categories'].items():
                print(f"      • {cat:30s}: {data['count']:5d} ({data['pct']:5.1f}%)")
        else:
            for cat, data in info['categories'].items():
                print(f"      • {cat:30s}: {data['count']:5d} ({data['pct']:5.1f}%)")
    
    print("\n\n🟡 SECONDARY NESTED FIELDS")
    print("-" * 100)
    
    sym_info = PROFILE_ANALYSIS_SUMMARY['secondary_nested_fields']['symptom_severity']
    print(f"\nSYMPTOM SEVERITY")
    print(f"   Coverage: {sym_info['coverage']}")
    print(f"   Total Symptoms: {sym_info['total_symptoms']}")
    print(f"   Scale: {sym_info['scale']}")
    print(f"   Use Case: {sym_info['use_case']}")
    
    cod_info = PROFILE_ANALYSIS_SUMMARY['secondary_nested_fields']['cognition_distortion_exhibition']
    print(f"\nCOGNITION DISTORTION EXHIBITION")
    print(f"   Coverage: {cod_info['coverage']}")
    print(f"   Total Types: {cod_info['total_distortions']}")
    print(f"   Scale: {cod_info['scale']}")
    print(f"   Use Case: {cod_info['use_case']}")
    
    print("\n\n❓ QUICK ANSWERS TO YOUR QUESTIONS")
    print("-" * 100)
    
    for i, (q, a) in enumerate([(f"q{i}", f"a{i}") for i in range(1, 7)], 1):
        if q in PROFILE_ANALYSIS_SUMMARY['quick_answers']:
            question = PROFILE_ANALYSIS_SUMMARY['quick_answers'][q]
            answer = PROFILE_ANALYSIS_SUMMARY['quick_answers'][a]
            print(f"\n{i}. {question}")
            print(f"   → {answer}")
    
    print("\n\n📋 DATA QUALITY SUMMARY")
    print("-" * 100)
    print(f"   Recommendation: {PROFILE_ANALYSIS_SUMMARY['data_quality']['recommendation']}")
    
    print("\n\n✅ NEXT STEPS")
    print("-" * 100)
    print("   1. Normalize depression_severity to 4-level scale")
    print("   2. Normalize suicidal_ideation_severity to 0-3 scale")
    print("   3. Standardize resistance_toward_support (fix typos)")
    print("   4. Create longitudinal tracking database")
    print("   5. Implement safety alert triggers for high-risk patients")
    print("\n" + "=" * 100)
