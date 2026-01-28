#!/usr/bin/env python3
"""
Script to save Eeyore datasets to local directory for easier access and viewing.
"""

import json
from pathlib import Path
from datasets import load_dataset
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATASETS = {
    'profile': 'liusiyang/eeyore_profile',
    'sft': 'liusiyang/eeyore_depression_sft',
    'dpo_round1': 'liusiyang/eeyore_depression_generated_preference',
    'dpo_round2': 'liusiyang/eeyore_depression_expert_preference',
}

def main():
    data_dir = Path('./data/datasets')
    data_dir.mkdir(parents=True, exist_ok=True)
    
    for dataset_name, repo_id in DATASETS.items():
        logger.info(f"Loading {dataset_name} ({repo_id})...")
        
        try:
            dataset = load_dataset(repo_id)
            
            # Save to JSON for easy viewing
            output_dir = data_dir / dataset_name
            output_dir.mkdir(parents=True, exist_ok=True)
            
            for split_name, split_data in dataset.items():
                output_file = output_dir / f"{split_name}.json"
                
                # Convert to list of dicts and save as JSON
                data_list = [dict(row) for row in split_data]
                with open(output_file, 'w') as f:
                    json.dump(data_list, f, indent=2)
                
                logger.info(f"✓ Saved {dataset_name}/{split_name} to {output_file}")
                logger.info(f"  - {len(data_list)} examples")
                
                # Also save as Parquet for efficient access
                parquet_file = output_dir / f"{split_name}.parquet"
                split_data.to_parquet(parquet_file)
                logger.info(f"  - Also saved as Parquet: {parquet_file}")
        
        except Exception as e:
            logger.error(f"✗ Failed to save {dataset_name}: {str(e)}")
    
    logger.info(f"\n✓ All datasets saved to: {data_dir.resolve()}")

if __name__ == '__main__':
    main()
