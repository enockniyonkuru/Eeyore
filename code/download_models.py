#!/usr/bin/env python3
"""
Script to download Eeyore models from Hugging Face.

Usage:
    python download_models.py                          # Downloads all models
    python download_models.py --model sft              # Downloads only SFT model
    python download_models.py --models sft dpo_round1  # Downloads specific models
    python download_models.py --list                   # Lists available models
    python download_models.py --cache-dir ./my_models  # Custom cache directory
"""

import argparse
import os
from pathlib import Path
from huggingface_hub import snapshot_download
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Model configurations
MODELS = {
    'sft': {
        'repo_id': 'liusiyang/eeyore_sft_llama3.1_8B_epoch2',
        'description': 'SFT-tuned LLaMA 3.1 8B (Epoch 2)',
        'size': '~16 GB'
    },
    'dpo_round1': {
        'repo_id': 'liusiyang/eeyore_sft_epoch2_dpo_round1_epoch1_llama3.1_8B',
        'description': 'DPO Round 1 (Model-generated preferences)',
        'size': '~16 GB'
    },
    'dpo_round2': {
        'repo_id': 'liusiyang/eeyore_sft_epoch2_dpo_round2_epoch1_llama3.1_8B',
        'description': 'DPO Round 2 (Expert-annotated preferences)',
        'size': '~16 GB'
    }
}


def download_model(repo_id, model_name, local_dir):
    """
    Download a model from Hugging Face.
    
    Args:
        repo_id: The repository ID on Hugging Face
        model_name: Name of the model for logging
        local_dir: Local directory to save the model
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        model_path = Path(local_dir) / model_name
        model_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Downloading {model_name} ({repo_id})...")
        logger.info(f"Destination: {model_path.resolve()}")
        
        # Download the entire model repository
        path = snapshot_download(
            repo_id=repo_id,
            local_dir=str(model_path),
            repo_type="model",
            resume_download=True,  # Resume if interrupted
            local_dir_use_symlinks=False  # Don't use symlinks, actual files
        )
        
        # Get directory size
        total_size = sum(
            f.stat().st_size 
            for f in model_path.rglob('*') 
            if f.is_file()
        )
        size_gb = total_size / (1024**3)
        
        logger.info(f"✓ Successfully downloaded {model_name}")
        logger.info(f"  Location: {model_path}")
        logger.info(f"  Size: {size_gb:.2f} GB")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ Failed to download {model_name}: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Download Eeyore models from Hugging Face',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python download_models.py                           # Download all models
  python download_models.py --cache-dir ./models      # Use custom directory
  python download_models.py --models sft dpo_round1   # Download specific models
  python download_models.py --list                    # List available models
  python download_models.py --models dpo_round2       # Download only DPO Round 2
        """
    )
    
    parser.add_argument(
        '--cache-dir',
        type=str,
        default='./data/models',
        help='Directory to save models (default: ./data/models)'
    )
    
    parser.add_argument(
        '--models',
        nargs='+',
        choices=list(MODELS.keys()),
        default=list(MODELS.keys()),
        help='Specific models to download (default: all)'
    )
    
    parser.add_argument(
        '--list',
        action='store_true',
        help='List available models and exit'
    )
    
    args = parser.parse_args()
    
    # List models if requested
    if args.list:
        logger.info("Available models:")
        total_size = 0
        for key, info in MODELS.items():
            logger.info(f"\n  {key}:")
            logger.info(f"    Description: {info['description']}")
            logger.info(f"    Repository: {info['repo_id']}")
            logger.info(f"    Estimated Size: {info['size']}")
            total_size += 16  # Approximate size in GB
        logger.info(f"\n  Total estimated size: ~{total_size} GB for all models")
        return
    
    # Create cache directory
    cache_path = Path(args.cache_dir)
    cache_path.mkdir(parents=True, exist_ok=True)
    logger.info(f"Using cache directory: {cache_path.resolve()}\n")
    
    # Estimate total size
    estimated_total = len(args.models) * 16  # ~16 GB per model
    logger.info(f"Estimated total size for {len(args.models)} model(s): ~{estimated_total} GB")
    logger.info("⚠️  Make sure you have enough disk space!\n")
    
    # Download selected models
    logger.info(f"Starting download of {len(args.models)} model(s)...\n")
    
    results = {}
    for model_key in args.models:
        model_info = MODELS[model_key]
        success = download_model(
            model_info['repo_id'],
            model_key,
            str(cache_path)
        )
        results[model_key] = success
        logger.info("")
    
    # Summary
    logger.info("=" * 70)
    logger.info("DOWNLOAD SUMMARY")
    logger.info("=" * 70)
    
    successful = sum(1 for v in results.values() if v)
    total = len(results)
    
    for model_key, success in results.items():
        status = "✓ SUCCESS" if success else "✗ FAILED"
        logger.info(f"{status}: {model_key}")
    
    logger.info(f"\nTotal: {successful}/{total} models downloaded successfully")
    
    if successful == total:
        cache_size = sum(
            f.stat().st_size 
            for f in cache_path.rglob('*') 
            if f.is_file()
        )
        size_gb = cache_size / (1024**3)
        logger.info(f"Models directory size: {size_gb:.2f} GB")
        logger.info(f"\n✓ All models ready at: {cache_path.resolve()}")
    
    return 0 if successful == total else 1


if __name__ == '__main__':
    exit(main())
