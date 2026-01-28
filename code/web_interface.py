#!/usr/bin/env python3
"""
Web interface for interactive therapy session with Eeyore patient.
Uses local 8-bit quantized model server for reliable responses.

Start both servers:
1. API Server (in one terminal):
   python code/deploy_eeyore_8bit.py

2. Web Server (in another terminal):
   python code/web_interface.py

3. Open: http://localhost:5001
"""

from flask import Flask, render_template, request, jsonify
import requests
import json
from pathlib import Path
import logging
import os

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration - Use local 8-bit quantized API server
EEYORE_API_URL = "http://127.0.0.1:6416/v1"

repo_root = Path(__file__).parent.parent

# Store session state
sessions = {}

def load_profile(profile_idx=0):
    """Load a patient profile"""
    profile_path = repo_root / "data" / "datasets" / "profile" / "train.json"
    with open(profile_path, 'r') as f:
        profiles = json.load(f)
    return profiles[profile_idx]

def create_system_prompt_from_profile(profile):
    """Create a system prompt from the patient profile"""
    profile_data = json.loads(profile)
    
    prompt = f"""You are a patient in a therapy session. Based on this profile, respond authentically and naturally:

📋 PATIENT PROFILE:
- Age: {profile_data.get('age', 'Unknown')}
- Situation: {profile_data.get('situation of the client', 'Unknown')}
- Depression Severity: {profile_data.get('depression severity', 'Unknown')}
- Suicidal Ideation: {profile_data.get('suicidal ideation severity', 'None')}

Cognitive Distortions:
{', '.join(profile_data.get('cognition distortion exhibition', {}).keys())}

IMPORTANT: Respond as a first-person patient, not as a therapist. Be authentic and realistic. Keep responses to 1-2 sentences."""
    
    return prompt

@app.route('/')
def index():
    """Serve the web interface"""
    return render_template('index.html')

@app.route('/api/start-session', methods=['POST'])
def start_session():
    """Start a new therapy session with a patient"""
    try:
        data = request.json
        profile_idx = data.get('profile_idx', 0)
        session_id = data.get('session_id', 'default')
        
        # Load profile
        profile = load_profile(profile_idx)
        profile_data = json.loads(profile["profile"])
        system_prompt = create_system_prompt_from_profile(profile["profile"])
        
        # Initialize session
        sessions[session_id] = {
            'messages': [{"role": "system", "content": system_prompt}],
            'profile': profile_data,
            'profile_idx': profile_idx
        }
        
        # Get initial patient greeting
        initial_prompt = "Tell me a bit about what's been going on with you lately."
        sessions[session_id]['messages'].append({"role": "user", "content": initial_prompt})
        
        # Get patient response via local API
        logger.info(f"Calling local Eeyore API for session {session_id}...")
        response = requests.post(
            f"{EEYORE_API_URL}/chat/completions",
            json={
                "messages": sessions[session_id]['messages'],
                "temperature": 1.0,
                "top_p": 0.8,
                "max_tokens": 512,
            },
            timeout=120
        )
        response.raise_for_status()
        data = response.json()
        patient_response = data["choices"][0]["message"]["content"]
        
        sessions[session_id]['messages'].append({"role": "assistant", "content": patient_response})
        
        return jsonify({
            'success': True,
            'profile': profile_data,
            'initial_greeting': initial_prompt,
            'patient_response': patient_response,
            'session_id': session_id
        })
    
    except requests.exceptions.ConnectionError:
        return jsonify({
            'success': False, 
            'error': 'Cannot connect to Eeyore server. Make sure deploy_eeyore_8bit.py is running on port 6416.'
        }), 503
    except requests.exceptions.Timeout:
        return jsonify({'success': False, 'error': 'Request timed out. Try again.'}), 504
    except Exception as e:
        logger.error(f"Error starting session: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/send-message', methods=['POST'])
def send_message():
    """Send a therapist message and get patient response"""
    try:
        data = request.json
        therapist_message = data.get('message', '').strip()
        session_id = data.get('session_id', 'default')
        
        if not therapist_message:
            return jsonify({'success': False, 'error': 'Empty message'}), 400
        
        if session_id not in sessions:
            return jsonify({'success': False, 'error': 'Session not found'}), 400
        
        # Add therapist message
        sessions[session_id]['messages'].append({"role": "user", "content": therapist_message})
        
        # Get patient response via local API
        logger.info(f"Calling local Eeyore API for session {session_id}...")
        response = requests.post(
            f"{EEYORE_API_URL}/chat/completions",
            json={
                "messages": sessions[session_id]['messages'],
                "temperature": 1.0,
                "top_p": 0.8,
                "max_tokens": 512,
            },
            timeout=120
        )
        response.raise_for_status()
        data = response.json()
        patient_response = data["choices"][0]["message"]["content"]
        
        # Add patient response to session
        sessions[session_id]['messages'].append({"role": "assistant", "content": patient_response})
        
        return jsonify({
            'success': True,
            'patient_response': patient_response,
            'turn': len([m for m in sessions[session_id]['messages'] if m['role'] == 'user'])
        })
    
    except requests.exceptions.Timeout:
        return jsonify({'success': False, 'error': 'Request timed out. Try again.'}), 504
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/get-profiles', methods=['GET'])
def get_profiles():
    """Get list of available profiles"""
    try:
        profile_path = repo_root / "data" / "datasets" / "profile" / "train.json"
        with open(profile_path, 'r') as f:
            profiles = json.load(f)
        
        # Return summary of first 10 profiles
        profile_list = []
        for i in range(min(10, len(profiles))):
            p = json.loads(profiles[i]["profile"])
            profile_list.append({
                'index': i,
                'age': p.get('age'),
                'depression': p.get('depression severity'),
                'situation': p.get('situation of the client', '')[:100] + '...'
            })
        
        return jsonify({
            'success': True,
            'total_profiles': len(profiles),
            'profiles': profile_list
        })
    
    except Exception as e:
        logger.error(f"Error getting profiles: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    import sys
    port = 5001
    
    print("\n" + "="*80)
    print("🌐 EEYORE WEB INTERFACE")
    print("="*80)
    print(f"\n✅ Starting web server on http://localhost:{port}")
    print("\n📋 Features:")
    print("   • 10 patient profiles loaded")
    print("   • Interactive therapy chat")
    print("   • Profile-based patient responses")
    print("\n🔌 Using Local 8-bit Quantized Model")
    print("   Start the API server with:")
    print("   python code/deploy_eeyore_8bit.py")
    print("\n   Then open http://localhost:5001")
    print("\n" + "="*80 + "\n")
    
    app.run(debug=False, host='127.0.0.1', port=port)
