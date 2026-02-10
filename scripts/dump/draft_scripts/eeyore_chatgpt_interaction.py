"""
Eeyore ChatGPT Multi-turn Conversation Script

This script runs 10-turn conversations between an Eeyore patient and ChatGPT 5.2 API
for 3 different patient profiles with Reddit-style prompts.

Usage:
    python eeyore_chatgpt_interaction.py --api-key YOUR_OPENAI_KEY [--model-path PATH] [--turns N]
    
Requirements:
    - OPENAI_API_KEY environment variable or --api-key argument
    - Eeyore model files (default: ../data/models/dpo_round2)
    - PyTorch, Transformers, OpenAI Python client
"""

import os
import json
import argparse
import torch
from datetime import datetime
from typing import List, Dict, Optional

from transformers import AutoTokenizer, AutoModelForCausalLM
from openai import OpenAI

from patient_profiles import PATIENT_PROFILES
from conversation_logger import ConversationLogger


class EeyorePatientSimulator:
    """Simulates a patient using the Eeyore model."""
    
    def __init__(self, model_path: str):
        """
        Initialize the Eeyore model for patient simulation.
        
        Args:
            model_path: Path to the Eeyore model directory
        """
        print(f"Loading Eeyore model from {model_path}...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            device_map="auto"
        )
        print(f"Model loaded on device: {self.model.device}")
    
    def generate_response(self, patient_context: str, chatgpt_message: str, 
                         conversation_history: List[Dict]) -> str:
        """
        Generate a patient response using the Eeyore model.
        
        Args:
            patient_context: Initial patient profile/condition
            chatgpt_message: The message from ChatGPT
            conversation_history: Full conversation history so far
        
        Returns:
            Patient response from Eeyore model
        """
        # Format the conversation for the model
        system_message = f"You are a patient based on this profile: {patient_context}. Respond naturally as this patient would."
        
        # Build the prompt with conversation history
        prompt = f"{system_message}\n\n"
        for turn in conversation_history[-4:]:  # Use last 4 turns for context
            if turn["role"] == "chatgpt":
                prompt += f"ChatGPT: {turn['content']}\n"
            else:
                prompt += f"Patient: {turn['content']}\n"
        
        prompt += f"ChatGPT: {chatgpt_message}\nPatient: "
        
        # Tokenize and generate
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=150,
                temperature=0.7,
                top_p=0.9,
                do_sample=True
            )
        
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        # Extract just the new generated part
        response = response[len(prompt):].strip()
        # Truncate at sentence boundary
        if "." in response:
            response = response[:response.index(".") + 1]
        
        return response


class ConversationRunner:
    """Manages multi-turn conversations between patient and ChatGPT."""
    
    def __init__(self, api_key: str, patient_simulator: EeyorePatientSimulator,
                 logger: ConversationLogger, model: str = "gpt-4-turbo"):
        """
        Initialize the conversation runner.
        
        Args:
            api_key: OpenAI API key
            patient_simulator: EeyorePatientSimulator instance
            logger: ConversationLogger instance
            model: ChatGPT model to use
        """
        self.client = OpenAI(api_key=api_key)
        self.simulator = patient_simulator
        self.logger = logger
        self.model = model
    
    def run_conversation(self, profile: Dict, num_turns: int = 10) -> Dict:
        """
        Run a multi-turn conversation between Eeyore patient and ChatGPT.
        
        Args:
            profile: Patient profile dict
            num_turns: Number of conversation turns
        
        Returns:
            Conversation log dict
        """
        conversation_log = self.logger.create_conversation_log(profile["id"], profile["name"])
        
        # Start with patient's initial message
        initial_message = profile["initial_prompt"]
        print(f"\n{'='*80}")
        print(f"Starting conversation: {profile['name']}")
        print(f"{'='*80}")
        print(f"\nPatient: {initial_message[:100]}...\n")
        
        # Add initial patient message to transcript
        self.logger.add_transcript_entry(conversation_log, "patient", initial_message)
        
        # Initialize conversation with ChatGPT
        messages = [
            {
                "role": "system",
                "content": "You are a compassionate healthcare assistant speaking with a patient. Be empathetic, supportive, and provide helpful guidance."
            },
            {"role": "user", "content": initial_message}
        ]
        
        for turn_num in range(num_turns):
            print(f"Turn {turn_num + 1}/{num_turns}...")
            
            try:
                # Get ChatGPT response
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=300
                )
                
                chatgpt_message = response.choices[0].message.content
                print(f"ChatGPT: {chatgpt_message[:80]}...")
                
                # Add ChatGPT message
                self.logger.add_transcript_entry(conversation_log, "chatgpt", chatgpt_message)
                messages.append({"role": "assistant", "content": chatgpt_message})
                
                # Generate patient response using Eeyore
                patient_response = self.simulator.generate_response(
                    profile["initial_prompt"],
                    chatgpt_message,
                    conversation_log["full_transcript"]
                )
                print(f"Patient: {patient_response[:80]}...\n")
                
                # Add patient response
                self.logger.add_transcript_entry(conversation_log, "patient", patient_response)
                messages.append({"role": "user", "content": patient_response})
                
                # Log turn
                self.logger.add_turn(conversation_log, turn_num + 1, chatgpt_message, patient_response)
                
            except Exception as e:
                print(f"Error in turn {turn_num + 1}: {e}")
                conversation_log["turns"].append({
                    "turn_number": turn_num + 1,
                    "error": str(e)
                })
        
        return conversation_log


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description="Run Eeyore patient conversations with ChatGPT"
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        help="OpenAI API key (or set OPENAI_API_KEY env var)"
    )
    parser.add_argument(
        "--model-path",
        type=str,
        default="../data/models/dpo_round2",
        help="Path to Eeyore model directory"
    )
    parser.add_argument(
        "--turns",
        type=int,
        default=10,
        help="Number of turns per conversation"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./eeyore_chatgpt_logs",
        help="Directory to save conversation logs"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gpt-4-turbo",
        help="ChatGPT model to use"
    )
    
    args = parser.parse_args()
    
    # Get API key
    api_key = args.api_key or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OpenAI API key not provided. Set OPENAI_API_KEY or use --api-key")
    
    # Initialize components
    patient_simulator = EeyorePatientSimulator(args.model_path)
    logger = ConversationLogger(args.output_dir)
    runner = ConversationRunner(api_key, patient_simulator, logger, args.model)
    
    # Run conversations
    all_logs = []
    for profile in PATIENT_PROFILES:
        conversation_log = runner.run_conversation(profile, args.turns)
        all_logs.append(conversation_log)
        # Save individual log
        filename = logger.save_individual_log(conversation_log)
        print(f"Saved: {filename}")
    
    # Save combined and summary
    combined_file = logger.save_combined_logs(all_logs)
    summary_file = logger.save_summary(all_logs)
    print(f"\nSaved combined log: {combined_file}")
    print(f"Saved summary: {summary_file}")
    
    # Print summary
    print("\n" + "="*80)
    print("EXECUTION SUMMARY")
    print("="*80)
    summary = {
        "execution_date": datetime.now().isoformat(),
        "total_conversations": len(all_logs),
        "turns_per_conversation": args.turns,
        "conversations": [
            {
                "profile_id": log["profile_id"],
                "profile_name": log["profile_name"],
                "turns_completed": len(log["turns"]),
                "timestamp": log["timestamp"]
            }
            for log in all_logs
        ]
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
