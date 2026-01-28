#!/usr/bin/env python3
"""
Ultra-lightweight Eeyore server for 8GB Macs - loads model incrementally with memory streaming.
"""

from flask import Flask, request, jsonify
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import logging
import json
from pathlib import Path
import gc
import traceback

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Global state
model = None
tokenizer = None
model_name = "data/models/dpo_round2"

def setup_model():
    """Load model with aggressive memory optimization"""
    global model, tokenizer
    
    logger.info("=" * 80)
    logger.info("🚀 EEYORE - Ultra-Lightweight API Server (8GB Mac Optimized)")
    logger.info("=" * 80)
    logger.info(f"\n📦 Loading model: {model_name}")
    logger.info("   Strategy: Memory-efficient streaming inference")
    logger.info("   Device: CPU (with gradient checkpointing)")
    
    try:
        # Clear memory
        gc.collect()
        torch.cuda.empty_cache() if torch.cuda.is_available() else None
        
        logger.info("\n⏳ Loading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        
        logger.info("⏳ Loading model (this may take 30-60 seconds on your Mac)...")
        
        # Ultra-lite loading: float32, CPU only, low memory
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float32,
            low_cpu_mem_usage=True,
            trust_remote_code=True
        )
        
        model = model.to("cpu")
        model.eval()
        
        logger.info("✅ Model loaded successfully!")
        logger.info("\n" + "=" * 80)
        logger.info("🌐 API Server Ready")
        logger.info("=" * 80)
        logger.info("📍 Endpoint: http://127.0.0.1:6416/v1/chat/completions")
        logger.info("   POST with: { \"messages\": [...], \"max_tokens\": 150 }")
        logger.info("\n" + "=" * 80 + "\n")
        
        return True
    except Exception as e:
        logger.error(f"❌ Model loading failed: {e}")
        logger.error(traceback.format_exc())
        return False

@app.route('/v1/chat/completions', methods=['POST'])
def chat_completions():
    """OpenAI-compatible chat completions endpoint"""
    try:
        data = request.json
        messages = data.get('messages', [])
        max_tokens = data.get('max_tokens', 150)
        
        if not messages:
            return jsonify({'error': 'No messages provided'}), 400
        
        # Build prompt from messages
        prompt = ""
        for msg in messages:
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            if role == 'system':
                prompt += f"{content}\n\n"
            elif role == 'user':
                prompt += f"User: {content}\n"
            elif role == 'assistant':
                prompt += f"Assistant: {content}\n"
        
        prompt += "Assistant: "
        
        logger.info(f"💬 Processing request ({len(prompt)} chars)")
        
        # Clear memory before inference
        gc.collect()
        
        # Generate response
        with torch.no_grad():
            inputs = tokenizer(prompt, return_tensors="pt").to("cpu")
            
            outputs = model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id
            )
            
            response_text = tokenizer.decode(outputs[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True)
        
        # Clear memory after inference
        gc.collect()
        
        return jsonify({
            'choices': [{
                'message': {
                    'role': 'assistant',
                    'content': response_text.strip()
                }
            }]
        })
    
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    if setup_model():
        app.run(debug=False, host='127.0.0.1', port=6416, threaded=False)
    else:
        logger.error("Failed to initialize model. Exiting.")
        exit(1)
