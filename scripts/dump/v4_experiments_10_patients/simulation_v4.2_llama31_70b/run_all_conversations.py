#!/usr/bin/env python3
"""
Batch runner to generate conversations for all 10 patients using Llama 3.1 70B as patient and ChatGPT as therapist.
Runs llama31_70b_chatgpt_interaction.py for each patient with specified number of turns.

Usage:
    python run_all_conversations.py <num_turns>
    
Example:
    python run_all_conversations.py 15  # Generate 15-turn conversations for all 10 patients
"""

import subprocess
import sys
import json
import os
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
INTERACTION_SCRIPT = SCRIPT_DIR / "llama31_70b_chatgpt_interaction.py"
PROFILES_FILE = SCRIPT_DIR / "10_profiles.json"
# Path to venv python - navigate up to Eeyore root then to venv
VENV_PYTHON = SCRIPT_DIR.parent.parent.parent / "venv" / "bin" / "python3"

def get_num_patients():
    """Get number of patients from profiles file."""
    with open(PROFILES_FILE, 'r', encoding='utf-8') as f:
        profiles = json.load(f)
    return len(profiles)

def main():
    if len(sys.argv) < 2:
        print("\nUsage: python run_all_conversations.py <num_turns>")
        print("\nExample:")
        print("  python run_all_conversations.py 15  # Generate 15-turn conversations for all 10 patients")
        sys.exit(1)
    
    try:
        num_turns = int(sys.argv[1])
    except ValueError:
        print("Error: num_turns must be an integer")
        sys.exit(1)
    
    if not INTERACTION_SCRIPT.exists():
        print(f"Error: Script not found: {INTERACTION_SCRIPT}")
        sys.exit(1)
    
    if not PROFILES_FILE.exists():
        print(f"Error: Profiles file not found: {PROFILES_FILE}")
        sys.exit(1)
    
    num_patients = get_num_patients()
    print(f"Found {num_patients} patients in {PROFILES_FILE}")
    print(f"Starting batch generation with {num_turns} turns per patient...\n")
    
    # Check if venv python exists
    if not VENV_PYTHON.exists():
        print(f"Warning: venv python not found at {VENV_PYTHON}")
        print("Using system python instead")
        python_path = sys.executable
    else:
        python_path = str(VENV_PYTHON)
    
    # Run for each patient
    for patient_num in range(1, num_patients + 1):
        print(f"\n{'='*80}")
        print(f"Generating conversation for Patient_{patient_num} ({patient_num}/{num_patients})")
        print(f"{'='*80}\n")
        
        cmd = [
            python_path,
            str(INTERACTION_SCRIPT),
            str(patient_num),
            str(num_turns)
        ]
        
        # Set up environment to include venv
        env = os.environ.copy()
        venv_activate = SCRIPT_DIR.parent.parent.parent / "venv" / "bin" / "activate"
        if venv_activate.exists():
            # Add venv lib paths to environment
            venv_lib = venv_activate.parent.parent / "lib"
            for py_dir in venv_lib.glob("python*/site-packages"):
                env_path = env.get("PYTHONPATH", "")
                env["PYTHONPATH"] = f"{py_dir}:{env_path}" if env_path else str(py_dir)
        
        try:
            result = subprocess.run(cmd, check=True, env=env)
            if result.returncode != 0:
                print(f"⚠ Warning: Patient_{patient_num} generation returned non-zero exit code")
        except subprocess.CalledProcessError as e:
            print(f"✗ Error running conversation for Patient_{patient_num}: {e}")
            print("  Continuing with next patient...")
            continue
        except KeyboardInterrupt:
            print(f"\n✗ Interrupted by user during Patient_{patient_num}")
            sys.exit(1)
    
    print(f"\n{'='*80}")
    print("BATCH GENERATION COMPLETE")
    print(f"{'='*80}")
    print(f"✓ Generated {num_patients} conversations with {num_turns} turns each")
    print(f"✓ Conversations saved to: {SCRIPT_DIR}")

if __name__ == "__main__":
    main()
