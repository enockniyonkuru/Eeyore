#!/usr/bin/env python3
"""
Script to download Eeyore datasets from Hugging Face.

Usage:
    python download_datasets.py                          # Uses default cache
    python download_datasets.py --cache-dir ./data       # Uses custom cache directory
    python download_datasets.py --datasets sft profile   # Downloads only specific datasets
"""

import argparse
import os
from pathlib import Path
from datasets import load_dataset
import logging
from huggingface_hub import login

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Login to Hugging Face if token is available
hf_token = os.getenv('HF_TOKEN')
if hf_token:
    try:
        login(token=hf_token, add_to_git_credential=False)
        logger.info("✓ Successfully authenticated with Hugging Face")
    except Exception as e:
        logger.warning(f"Failed to authenticate with Hugging Face: {str(e)}")

# Dataset configurations
DATASETS = {
    'profile': {
        'repo_id': 'liusiyang/eeyore_profile',
        'description': 'Separated Profiles and Dialogues'
    },
    'sft': {
        'repo_id': 'liusiyang/eeyore_depression_sft',
        'description': 'Instruction-tuning Data for SFT'
    },
    'dpo_round1': {
        'repo_id': 'liusiyang/eeyore_depression_generated_preference',
        'description': 'Model-generated Preference Data for DPO S1'
    },
    'dpo_round2': {
        'repo_id': 'liusiyang/eeyore_depression_expert_preference',
        'description': 'Expert-annotated Preference Data for DPO S2'
    }
}


def download_dataset(repo_id, dataset_name, cache_dir=None):
    """
    Download a single dataset from Hugging Face.
    
    Args:
        repo_id: The repository ID on Hugging Face
        dataset_name: Name of the dataset for logging
        cache_dir: Optional custom cache directory
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        logger.info(f"Downloading {dataset_name} ({repo_id})...")
        
        # Create cache directory if provided
        if cache_dir:
            cache_path = Path(cache_dir)
            cache_path.mkdir(parents=True, exist_ok=True)
            os.environ['HF_DATASETS_CACHE'] = str(cache_path.resolve())
        
        # Load and cache the dataset
        dataset = load_dataset(repo_id)
        
        logger.info(f"✓ Successfully downloaded {dataset_name}")
        logger.info(f"  Dataset splits: {list(dataset.keys())}")
        for split, data in dataset.items():
            logger.info(f"    - {split}: {len(data)} examples")
        
        return True
    
    except Exception as e:
        logger.error(f"✗ Failed to download {dataset_name}: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Download Eeyore datasets from Hugging Face',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python download_datasets.py                           # Download all datasets
  python download_datasets.py --cache-dir ./hf_cache    # Use custom cache directory
  python download_datasets.py --datasets sft dpo_round1 # Download specific datasets
  python download_datasets.py --list                    # List available datasets
        """
    )
    
    parser.add_argument(
        '--cache-dir',
        type=str,
        default='./data/huggingface_cache',
        help='Cache directory for datasets (default: ./data/huggingface_cache)'
    )
    
    parser.add_argument(
        '--datasets',
        nargs='+',
        choices=list(DATASETS.keys()),
        default=list(DATASETS.keys()),
        help='Specific datasets to download (default: all)'
    )
    
    parser.add_argument(
        '--list',
        action='store_true',
        help='List available datasets and exit'
    )
    
    args = parser.parse_args()
    
    # List datasets if requested
    if args.list:
        logger.info("Available datasets:")
        for key, info in DATASETS.items():
            logger.info(f"  {key}: {info['description']}")
            logger.info(f"     Repository: {info['repo_id']}")
        return
    
    # Create cache directory if custom path is provided
    if args.cache_dir:
        cache_path = Path(args.cache_dir)
        cache_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Using cache directory: {cache_path.resolve()}")
    
    # Download selected datasets
    logger.info(f"Starting download of {len(args.datasets)} dataset(s)...\n")
    
    results = {}
    for dataset_key in args.datasets:
        dataset_info = DATASETS[dataset_key]
        success = download_dataset(
            dataset_info['repo_id'],
            dataset_key,
            args.cache_dir
        )
        results[dataset_key] = success
        logger.info("")
    
    # Summary
    logger.info("=" * 60)
    logger.info("DOWNLOAD SUMMARY")
    logger.info("=" * 60)
    
    successful = sum(1 for v in results.values() if v)
    total = len(results)
    
    for dataset_key, success in results.items():
        status = "✓ SUCCESS" if success else "✗ FAILED"
        logger.info(f"{status}: {dataset_key}")
    
    logger.info(f"\nTotal: {successful}/{total} datasets downloaded successfully")
    
    if args.cache_dir:
        cache_size = sum(
            f.stat().st_size 
            for f in Path(args.cache_dir).rglob('*') 
            if f.is_file()
        )
        logger.info(f"Cache directory size: {cache_size / (1024**3):.2f} GB")
    
    return 0 if successful == total else 1


if __name__ == '__main__':
    exit(main())
