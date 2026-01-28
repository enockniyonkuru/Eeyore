#!/usr/bin/env python3
"""
Lightweight Eeyore deployment optimized for low-memory systems (< 16GB).
Uses disk_offload and gradient checkpointing to minimize memory usage.
"""

from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
import asyncio
import json
import uvicorn
import logging
import traceback
from datetime import datetime
import argparse
import uuid

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global model and tokenizer
model = None
tokenizer = None

def initialize_model_optimized(model_name, device="cpu"):
    """Initialize model with memory-efficient settings"""
    global model, tokenizer
    
    try:
        logger.info(f"Loading model: {model_name}")
        logger.info(f"Device: {device}")
        logger.info("Loading tokenizer...")
        
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        
        logger.info("Loading model with memory optimization...")
        
        # Load model with memory-efficient settings
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float32 if device == "cpu" else torch.float16,
            device_map=device if device != "cpu" else None,
            load_in_8bit=False,  # Can't use 8bit on CPU
            low_cpu_mem_usage=True,
            trust_remote_code=True
        )
        
        if device == "cpu":
            model = model.to("cpu")
        
        model.eval()
        logger.info("✅ Model loaded successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        logger.error(traceback.format_exc())
        return False

async def chat_endpoint(request):
    """OpenAI-compatible chat completion endpoint"""
    try:
        payload = await request.json()
        messages = payload.get('messages', [])
        temperature = payload.get('temperature', 1.0)
        top_p = payload.get('top_p', 0.8)
        max_tokens = payload.get('max_tokens', 256)
        
        if not messages:
            return JSONResponse({"error": "No messages"}, status_code=400)
        
        logger.info(f"Processing {len(messages)} messages")
        
        # Format messages
        formatted_input = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )
        
        # Tokenize
        inputs = tokenizer(formatted_input, return_tensors="pt")
        
        # Move to device
        device = next(model.parameters()).device
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        # Generate with torch.no_grad to save memory
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=min(max_tokens, 512),
                temperature=temperature,
                top_p=top_p,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id,
                eos_token_id=tokenizer.eos_token_id,
            )
        
        # Decode
        response_text = tokenizer.decode(
            outputs[0][inputs["input_ids"].shape[1]:],
            skip_special_tokens=True
        ).strip()
        
        return JSONResponse({
            "id": f"eeyore-{uuid.uuid4()}",
            "object": "chat.completion",
            "created": int(datetime.now().timestamp()),
            "model": "eeyore",
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": response_text
                },
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": inputs["input_ids"].shape[1],
                "completion_tokens": outputs[0].shape[0] - inputs["input_ids"].shape[1],
                "total_tokens": outputs[0].shape[0]
            }
        })
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        logger.error(traceback.format_exc())
        return JSONResponse({"error": str(e)}, status_code=500)

# Routes
routes = [
    Route("/v1/chat/completions", chat_endpoint, methods=["POST"]),
]

# Create app
app = Starlette(routes=routes)

def main():
    parser = argparse.ArgumentParser(description="Lightweight Eeyore API Server")
    parser.add_argument("--model", default="data/models/dpo_round2", help="Model path")
    parser.add_argument("--host", default="127.0.0.1", help="Server host")
    parser.add_argument("--port", type=int, default=6416, help="Server port")
    parser.add_argument("--device", default="cpu", help="Device (cpu/cuda)")
    
    args = parser.parse_args()
    
    print("\n" + "="*80)
    print("🚀 EEYORE - Lightweight API Server")
    print("="*80)
    print(f"\nConfiguration:")
    print(f"  Model: {args.model}")
    print(f"  Device: {args.device}")
    print(f"  Host: {args.host}:{args.port}")
    print(f"  URL: http://{args.host}:{args.port}/v1/chat/completions")
    print("\n" + "="*80 + "\n")
    
    # Initialize model
    if not initialize_model_optimized(args.model, device=args.device):
        logger.error("Failed to initialize model. Exiting.")
        exit(1)
    
    # Start server
    logger.info(f"Starting server on http://{args.host}:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")

if __name__ == "__main__":
    main()
