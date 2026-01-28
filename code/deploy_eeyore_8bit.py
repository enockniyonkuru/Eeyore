#!/usr/bin/env python3
"""
Ultra-optimized Eeyore server for Mac - loads quantized model in 8-bit.
Works on 8GB RAM by using bitsandbytes quantization.
"""

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from flask import Flask, request, jsonify
import logging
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
    """Load model with 8-bit quantization for low memory"""
    global model, tokenizer
    
    logger.info("=" * 80)
    logger.info("🚀 EEYORE - 8-bit Quantized API Server (Mac Optimized)")
    logger.info("=" * 80)
    logger.info(f"\n📦 Loading model: {model_name}")
    logger.info("   Strategy: 8-bit quantization")
    logger.info("   Device: CPU with bitsandbytes")
    
    try:
        # Clear memory
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        logger.info("\n⏳ Loading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        
        logger.info("⏳ Loading model with 8-bit quantization...")
        logger.info("   (This uses bitsandbytes - significantly reduces memory)")
        
        # 8-bit quantization config for CPU
        quantization_config = BitsAndBytesConfig(
            load_in_8bit=True,
            llm_int8_threshold=6.0,
            llm_int8_enable_fp32_cpu_offload=True,  # Enable CPU offload for Mac
        )
        
        # Load with 8-bit quantization
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            quantization_config=quantization_config,
            device_map="auto",
            trust_remote_code=True,
        )
        
        model.eval()
        
        logger.info("✅ Model loaded successfully (8-bit quantized)!")
        logger.info("\n" + "=" * 80)
        logger.info("🌐 API Server Ready")
        logger.info("=" * 80)
        logger.info("📍 Endpoint: http://127.0.0.1:6416/v1/chat/completions")
        logger.info("   POST with: { \"messages\": [...], \"max_tokens\": 150 }")
        logger.info("\n" + "=" * 80 + "\n")
        
        return True
    except ImportError:
        logger.warning("⚠️  bitsandbytes not installed. Trying float16 mode...")
        return setup_model_float16()
    except Exception as e:
        logger.error(f"❌ Model loading failed: {e}")
        logger.error(traceback.format_exc())
        return False

def setup_model_float16():
    """Fallback: Load model in float16 (uses more memory but works on Mac)"""
    global model, tokenizer
    
    try:
        logger.info("⏳ Loading model in float16 (CPU mode)...")
        
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
        )
        
        model = model.to("cpu")
        model.eval()
        
        logger.info("✅ Model loaded (float16)!")
        logger.info("\n" + "=" * 80)
        logger.info("🌐 API Server Ready (float16 mode)")
        logger.info("=" * 80 + "\n")
        
        return True
    except Exception as e:
        logger.error(f"❌ Float16 loading failed: {e}")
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
            inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
            
            outputs = model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id
            )
            
            response_text = tokenizer.decode(
                outputs[0][inputs['input_ids'].shape[1]:], 
                skip_special_tokens=True
            )
        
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
        logger.error(traceback.format_exc())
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
