#!/usr/bin/env python3
"""
Script to load and explore Eeyore profile examples.
"""

import os
import json
from pathlib import Path
import pyarrow as pa
from datasets import Dataset

def load_profiles():
    """Load profile dataset from arrow file."""
    arrow_file = Path('./data/datasets/profile/default/0.0.0/b16fdb4b00bec21bf727461c88caa96c68ecd286/eeyore_profile-train.arrow')
    print(f"Loading profiles from: {arrow_file}")
    
    # Load arrow file
    with open(str(arrow_file), 'rb') as f:
        reader = pa.ipc.open_stream(f)
        table = reader.read_all()
    
    dataset = Dataset(table)
    return dataset

def display_profile(profile, index=0):
    """Display a single profile example."""
    print(f"\n{'='*80}")
    print(f"PROFILE #{index + 1}")
    print(f"{'='*80}")
    
    # Pretty print the profile
    if isinstance(profile, dict):
        for key, value in profile.items():
            print(f"\n{key.upper()}:")
            if isinstance(value, str):
                # Wrap long text
                if len(value) > 100:
                    print(f"  {value[:200]}...")
                else:
                    print(f"  {value}")
            elif isinstance(value, list):
                for i, item in enumerate(value[:3]):  # Show first 3 items
                    if isinstance(item, dict):
                        print(f"  [{i}]: {json.dumps(item, indent=6)}")
                    else:
                        print(f"  [{i}]: {item}")
                if len(value) > 3:
                    print(f"  ... and {len(value) - 3} more items")
            else:
                print(f"  {value}")

def main():
    """Main function."""
    # Load profiles
    dataset = load_profiles()
    print(f"\n✓ Successfully loaded dataset")
    print(f"  Total examples: {len(dataset)}")
    
    # Get dataset info
    print(f"\nDataset columns: {dataset.column_names}")
    print(f"First example keys: {list(dataset[0].keys())}")
    
    # Display first 3 profiles
    print(f"\n\nDISPLAYING FIRST 3 PROFILES:")
    for i in range(min(3, len(dataset))):
        profile = dataset[i]
        display_profile(profile, i)
    
    # Show summary statistics
    print(f"\n{'='*80}")
    print("DATASET SUMMARY")
    print(f"{'='*80}")
    
    print(f"Total profiles: {len(dataset)}")
    print(f"Columns: {', '.join(dataset.column_names)}")
    
    # Analyze column types
    print(f"\nColumn information:")
    for col in dataset.column_names:
        first_val = dataset[0][col]
        if isinstance(first_val, str):
            lengths = [len(str(dataset[i][col])) for i in range(min(100, len(dataset)))]
            print(f"  {col}: string (avg length: {sum(lengths)//len(lengths)} chars)")
        elif isinstance(first_val, list):
            sizes = [len(dataset[i][col]) for i in range(min(100, len(dataset)))]
            print(f"  {col}: list (avg size: {sum(sizes)//len(sizes)} items)")
        else:
            print(f"  {col}: {type(first_val).__name__}")
    
    print(f"\n✓ Dataset exploration complete!")
    print(f"\nDataset location: ./data/datasets/profile")

if __name__ == '__main__':
    main()
