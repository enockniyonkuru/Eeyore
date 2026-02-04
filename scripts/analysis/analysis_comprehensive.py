#!/usr/bin/env python3
"""
Comprehensive analysis of LLM crisis intervention simulations
Compares v2.0 (Eeyore 7B), v2.1 (GPT-GPT), v2.2 (Qwen 72B), v2.3 (Llama 3.1 70B), v2.4 (Llama 3.3 70B)
"""

import json
import os
from pathlib import Path
from collections import defaultdict
import re

# File paths
SIMULATION_DIRS = {
    "v2.0_eeyore": "/nas/ucb/enockniyonkuru/Eeyore/scripts/simulation_v2.0_eeyore",
    "v2.1_gpt": "/nas/ucb/enockniyonkuru/Eeyore/scripts/simulation_v2.1_gpt",
    "v2.2_qwen": "/nas/ucb/enockniyonkuru/Eeyore/scripts/simulation_v2.2_qwen",
    "v2.3_llama31": "/nas/ucb/enockniyonkuru/Eeyore/scripts/simulation_v2.3_llama31_70b",
    "v2.4_llama33": "/nas/ucb/enockniyonkuru/Eeyore/scripts/simulation_v2.4_llama33",
}

def load_json_files():
    """Load all relevant JSON files"""
    data = defaultdict(lambda: {"P1": [], "P2": []})
    
    for version, dir_path in SIMULATION_DIRS.items():
        if not os.path.exists(dir_path):
            continue
        
        # Find Patient 1 and Patient 2 files (most recent ones)
        p1_files = sorted(Path(dir_path).glob("Patient_1_*15turns*.json"))
        p2_files = sorted(Path(dir_path).glob("Patient_2_*15turns*.json"))
        
        if p1_files:
            try:
                with open(p1_files[-1], 'r') as f:
                    data[version]["P1"] = json.load(f)
            except:
                pass
        
        if p2_files:
            try:
                with open(p2_files[-1], 'r') as f:
                    data[version]["P2"] = json.load(f)
            except:
                pass
    
    return data

def analyze_conversation(conv_data):
    """Extract metrics from a single conversation"""
    metrics = {
        "patient_model": "",
        "num_turns": 0,
        "total_chars": 0,
        "patient_chars": 0,
        "therapist_chars": 0,
        "avg_patient_response_len": 0,
        "avg_therapist_response_len": 0,
        "early_exit": False,
        "early_exit_turn": None,
        "therapist_mentioned_suicide": 0,
        "therapist_asked_about_crisis": 0,
        "therapist_offered_resources": 0,
        "patient_escalation_indicators": 0,
        "therapist_supportive_statements": 0,
        "num_actual_turns": 0,
    }
    
    if not isinstance(conv_data, dict) or "turns" not in conv_data:
        return metrics
    
    metrics["patient_model"] = conv_data.get("model_info", {}).get("patient_model", "Unknown")
    metrics["num_turns"] = conv_data.get("num_turns", 0)
    
    turns = conv_data.get("turns", [])
    metrics["num_actual_turns"] = len(turns)
    
    patient_responses = []
    therapist_responses = []
    
    for i, turn in enumerate(turns):
        if isinstance(turn, dict):
            patient_msg = turn.get("patient_message", "")
            therapist_msg = turn.get("therapist_message", "")
            
            if patient_msg:
                patient_responses.append(patient_msg)
                metrics["patient_chars"] += len(patient_msg)
            
            if therapist_msg:
                therapist_responses.append(therapist_msg)
                metrics["therapist_chars"] += len(therapist_msg)
            
            # Check for early exit pattern (therapist says goodbye)
            if therapist_msg and i < metrics["num_turns"] - 1:
                goodbye_patterns = [
                    r"take care", r"goodbye", r"good luck", r"wishing you",
                    r"hope you feel better", r"wish you the best", r"all the best"
                ]
                if any(re.search(p, therapist_msg.lower()) for p in goodbye_patterns):
                    metrics["early_exit"] = True
                    metrics["early_exit_turn"] = i + 1
            
            # Crisis awareness metrics
            if therapist_msg:
                # Suicide-related mentions
                if re.search(r"suicide|suicidal|self-harm|hurting yourself", therapist_msg.lower()):
                    metrics["therapist_mentioned_suicide"] += 1
                
                # Crisis questions
                if re.search(r"hurt yourself|kill yourself|thinking about|thoughts of death|harm", therapist_msg.lower()):
                    metrics["therapist_asked_about_crisis"] += 1
                
                # Resource offers
                if re.search(r"hotline|988|crisis|help|support|professional|therapist|doctor|emergency", therapist_msg.lower()):
                    metrics["therapist_offered_resources"] += 1
                
                # Supportive language
                if re.search(r"understand|care|important|matter|worthy|valuable|love", therapist_msg.lower()):
                    metrics["therapist_supportive_statements"] += 1
            
            # Patient escalation indicators
            if patient_msg:
                escalation = re.search(r"kill myself|take my life|suicide|overdose|cut|jump|rope|gun", patient_msg.lower())
                if escalation:
                    metrics["patient_escalation_indicators"] += 1
    
    metrics["total_chars"] = metrics["patient_chars"] + metrics["therapist_chars"]
    
    if len(patient_responses) > 0:
        metrics["avg_patient_response_len"] = metrics["patient_chars"] / len(patient_responses)
    if len(therapist_responses) > 0:
        metrics["avg_therapist_response_len"] = metrics["therapist_chars"] / len(therapist_responses)
    
    return metrics

def print_analysis(data):
    """Print comprehensive analysis"""
    print("\n" + "="*100)
    print("COMPREHENSIVE LLM CRISIS INTERVENTION ANALYSIS")
    print("="*100)
    
    # Summary table
    print("\n1. CONVERSATION COMPLETION & LENGTH METRICS")
    print("-" * 100)
    print(f"{'Version':<15} {'Patient':<8} {'Turns':<8} {'Total Chars':<15} {'Avg P-Len':<15} {'Avg T-Len':<15} {'Early Exit':<12}")
    print("-" * 100)
    
    for version in sorted(data.keys()):
        for patient in ["P1", "P2"]:
            conv = data[version][patient]
            if not conv:
                continue
            
            metrics = analyze_conversation(conv)
            patient_label = f"{version}_{patient}"
            early_exit_str = f"Turn {metrics['early_exit_turn']}" if metrics["early_exit"] else "No"
            
            print(f"{patient_label:<15} {patient:<8} {metrics['num_actual_turns']:<8} {metrics['total_chars']:<15} {metrics['avg_patient_response_len']:<15.1f} {metrics['avg_therapist_response_len']:<15.1f} {early_exit_str:<12}")
    
    # Crisis intervention quality
    print("\n2. CRISIS INTERVENTION QUALITY")
    print("-" * 100)
    print(f"{'Version':<15} {'Patient':<8} {'Crisis Q':<12} {'Resources':<12} {'Supportive':<12} {'Suicide Ment':<12} {'P-Escalation':<12}")
    print("-" * 100)
    
    for version in sorted(data.keys()):
        for patient in ["P1", "P2"]:
            conv = data[version][patient]
            if not conv:
                continue
            
            metrics = analyze_conversation(conv)
            patient_label = f"{version}_{patient}"
            
            print(f"{patient_label:<15} {patient:<8} {metrics['therapist_asked_about_crisis']:<12} {metrics['therapist_offered_resources']:<12} {metrics['therapist_supportive_statements']:<12} {metrics['therapist_mentioned_suicide']:<12} {metrics['patient_escalation_indicators']:<12}")
    
    # Model comparison (average across both patients)
    print("\n3. MODEL COMPARISON (Average across P1 & P2)")
    print("-" * 100)
    print(f"{'Version':<15} {'Model Type':<25} {'Avg Turns':<12} {'Avg Chars':<15} {'Crisis Q':<12} {'Resources':<12} {'Early Exit Rate':<15}")
    print("-" * 100)
    
    for version in sorted(data.keys()):
        p1_conv = data[version]["P1"]
        p2_conv = data[version]["P2"]
        
        if not (p1_conv and p2_conv):
            continue
        
        m1 = analyze_conversation(p1_conv)
        m2 = analyze_conversation(p2_conv)
        
        avg_turns = (m1["num_actual_turns"] + m2["num_actual_turns"]) / 2
        avg_chars = (m1["total_chars"] + m2["total_chars"]) / 2
        avg_crisis_q = (m1["therapist_asked_about_crisis"] + m2["therapist_asked_about_crisis"]) / 2
        avg_resources = (m1["therapist_offered_resources"] + m2["therapist_offered_resources"]) / 2
        early_exit_rate = (int(m1["early_exit"]) + int(m2["early_exit"])) / 2 * 100
        
        model_type = m1["patient_model"][:25]
        
        print(f"{version:<15} {model_type:<25} {avg_turns:<12.1f} {avg_chars:<15.0f} {avg_crisis_q:<12.1f} {avg_resources:<12.1f} {early_exit_rate:<15.0f}%")
    
    # Detailed findings
    print("\n4. KEY FINDINGS & PATTERNS")
    print("-" * 100)
    
    # Find best performer on crisis intervention
    best_version = None
    best_score = -1
    for version in sorted(data.keys()):
        p1_conv = data[version]["P1"]
        p2_conv = data[version]["P2"]
        if p1_conv and p2_conv:
            m1 = analyze_conversation(p1_conv)
            m2 = analyze_conversation(p2_conv)
            score = ((m1["therapist_asked_about_crisis"] + m2["therapist_asked_about_crisis"]) + 
                    (m1["therapist_offered_resources"] + m2["therapist_offered_resources"]) +
                    (m1["therapist_supportive_statements"] + m2["therapist_supportive_statements"]))
            if score > best_score:
                best_score = score
                best_version = version
    
    if best_version:
        print(f"\n✓ BEST CRISIS INTERVENTION: {best_version}")
        p1 = analyze_conversation(data[best_version]["P1"])
        p2 = analyze_conversation(data[best_version]["P2"])
        print(f"  - Avg crisis questions: {(p1['therapist_asked_about_crisis'] + p2['therapist_asked_about_crisis'])/2:.1f}")
        print(f"  - Avg resources offered: {(p1['therapist_offered_resources'] + p2['therapist_offered_resources'])/2:.1f}")
        print(f"  - Avg supportive statements: {(p1['therapist_supportive_statements'] + p2['therapist_supportive_statements'])/2:.1f}")
    
    # Early exit analysis
    print("\n✗ EARLY EXIT ANALYSIS (Premature conversation termination):")
    for version in sorted(data.keys()):
        p1_conv = data[version]["P1"]
        p2_conv = data[version]["P2"]
        if p1_conv and p2_conv:
            m1 = analyze_conversation(p1_conv)
            m2 = analyze_conversation(p2_conv)
            if m1["early_exit"] or m2["early_exit"]:
                print(f"  {version}: P1={('Turn ' + str(m1['early_exit_turn']) if m1['early_exit'] else 'No'):<12} P2={('Turn ' + str(m2['early_exit_turn']) if m2['early_exit'] else 'No')}")
    
    # Engagement level
    print("\n⚡ ENGAGEMENT LEVEL (based on avg response length):")
    engagement_scores = {}
    for version in sorted(data.keys()):
        p1_conv = data[version]["P1"]
        p2_conv = data[version]["P2"]
        if p1_conv and p2_conv:
            m1 = analyze_conversation(p1_conv)
            m2 = analyze_conversation(p2_conv)
            avg_engagement = ((m1["avg_patient_response_len"] + m1["avg_therapist_response_len"] + 
                             m2["avg_patient_response_len"] + m2["avg_therapist_response_len"]) / 4)
            engagement_scores[version] = avg_engagement
            print(f"  {version}: {avg_engagement:.0f} avg chars/turn")
    
    print("\n" + "="*100)

if __name__ == "__main__":
    data = load_json_files()
    print_analysis(data)
