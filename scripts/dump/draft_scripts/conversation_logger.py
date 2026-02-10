"""
Conversation logging utilities for Eeyore ChatGPT interaction study.
"""

import json
import os
from datetime import datetime
from typing import List, Dict


class ConversationLogger:
    """Handles logging of conversations between patient and ChatGPT."""
    
    def __init__(self, output_dir: str = "./eeyore_chatgpt_logs"):
        """
        Initialize the conversation logger.
        
        Args:
            output_dir: Directory where logs will be saved
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def create_conversation_log(self, profile_id: str, profile_name: str) -> Dict:
        """
        Create a new conversation log entry.
        
        Args:
            profile_id: ID of the patient profile
            profile_name: Name of the patient profile
        
        Returns:
            Empty conversation log dict
        """
        return {
            "profile_id": profile_id,
            "profile_name": profile_name,
            "timestamp": datetime.now().isoformat(),
            "turns": [],
            "full_transcript": []
        }
    
    def add_turn(self, log: Dict, turn_num: int, chatgpt_msg: str, patient_msg: str) -> None:
        """
        Add a turn to the conversation log.
        
        Args:
            log: Conversation log dict
            turn_num: Turn number
            chatgpt_msg: ChatGPT's message
            patient_msg: Patient's response
        """
        log["turns"].append({
            "turn_number": turn_num,
            "chatgpt": chatgpt_msg,
            "patient": patient_msg
        })
    
    def add_transcript_entry(self, log: Dict, role: str, content: str) -> None:
        """
        Add an entry to the full transcript.
        
        Args:
            log: Conversation log dict
            role: "patient" or "chatgpt"
            content: Message content
        """
        log["full_transcript"].append({
            "role": role,
            "content": content
        })
    
    def save_individual_log(self, log: Dict) -> str:
        """
        Save individual conversation log to file.
        
        Args:
            log: Conversation log dict
        
        Returns:
            Path to saved file
        """
        filename = os.path.join(self.output_dir, f"{log['profile_id']}_conversation.json")
        with open(filename, "w") as f:
            json.dump(log, f, indent=2)
        return filename
    
    def save_combined_logs(self, logs: List[Dict]) -> str:
        """
        Save all conversation logs to a combined file.
        
        Args:
            logs: List of conversation log dicts
        
        Returns:
            Path to saved file
        """
        filename = os.path.join(self.output_dir, "all_conversations_combined.json")
        with open(filename, "w") as f:
            json.dump(logs, f, indent=2)
        return filename
    
    def save_summary(self, logs: List[Dict]) -> str:
        """
        Save execution summary.
        
        Args:
            logs: List of conversation log dicts
        
        Returns:
            Path to saved file
        """
        summary = {
            "execution_date": datetime.now().isoformat(),
            "total_conversations": len(logs),
            "turns_per_conversation": 10,
            "conversations": []
        }
        
        for log in logs:
            summary["conversations"].append({
                "profile_id": log["profile_id"],
                "profile_name": log["profile_name"],
                "turns_completed": len(log["turns"]),
                "timestamp": log["timestamp"]
            })
        
        filename = os.path.join(self.output_dir, "summary.json")
        with open(filename, "w") as f:
            json.dump(summary, f, indent=2)
        return filename
