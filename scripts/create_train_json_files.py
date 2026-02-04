#!/usr/bin/env python3
"""
Script to create train.json files for each dataset combining all examples.
"""

import json
from pathlib import Path
import pyarrow as pa
from datasets import Dataset

DATASETS = {
    'profile': 'b16fdb4b00bec21bf727461c88caa96c68ecd286',
    'sft': 'eeaa0fad0c953e69417a7b2ab738cde700821267',
    'dpo_round1': 'cbb33cb64f74ed8e2596e4eaf1b54ec7e6c0a7b1',
    'dpo_round2': 'ec80bceec622f5fb130145f1909c47726ba5319c'
}

def load_dataset_from_arrow(arrow_file):
    """Load dataset from arrow file."""
    with open(str(arrow_file), 'rb') as f:
        reader = pa.ipc.open_stream(f)
        table = reader.read_all()
    return Dataset(table)

def create_train_json_for_dataset(dataset_name, hash_id):
    """Create train.json file for a specific dataset."""
    # Map dataset names to arrow file names
    arrow_names = {
        'profile': 'eeyore_profile-train.arrow',
        'sft': 'eeyore_depression_sft-train.arrow',
        'dpo_round1': 'eeyore_depression_generated_preference-train.arrow',
        'dpo_round2': 'eeyore_depression_expert_preference-train.arrow'
    }
    
    arrow_file = Path(f'./data/datasets/{dataset_name}/default/0.0.0/{hash_id}/{arrow_names.get(dataset_name, dataset_name + "-train.arrow")}')
    
    if not arrow_file.exists():
        print(f"✗ Arrow file not found: {arrow_file}")
        return False
    
    print(f"\nProcessing {dataset_name}...")
    print(f"  Loading from: {arrow_file}")
    
    # Load dataset
    dataset = load_dataset_from_arrow(arrow_file)
    print(f"  Loaded {len(dataset)} examples")
    
    # Convert to list of dicts
    data = [dict(example) for example in dataset]
    
    # Create output file
    output_file = Path(f'./data/datasets/{dataset_name}/train.json')
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Save as JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"  ✓ Saved to: {output_file}")
    print(f"  File size: {output_file.stat().st_size / (1024*1024):.2f} MB")
    return True

def main():
    """Create train.json for all datasets."""
    print("="*80)
    print("CREATING train.json FILES FOR ALL DATASETS")
    print("="*80)
    
    results = {}
    for dataset_name, hash_id in DATASETS.items():
        try:
            success = create_train_json_for_dataset(dataset_name, hash_id)
            results[dataset_name] = success
        except Exception as e:
            print(f"✗ Error processing {dataset_name}: {str(e)}")
            results[dataset_name] = False
    
    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    
    for dataset_name, success in results.items():
        status = "✓ SUCCESS" if success else "✗ FAILED"
        print(f"{status}: {dataset_name}")
    
    successful = sum(1 for v in results.values() if v)
    total = len(results)
    print(f"\nTotal: {successful}/{total} datasets processed")

if __name__ == '__main__':
    main()
