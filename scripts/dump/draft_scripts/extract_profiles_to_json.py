#!/usr/bin/env python3
"""
Script to extract profiles from arrow file and save as individual JSON files.
"""

import json
from pathlib import Path
import pyarrow as pa
from datasets import Dataset

def extract_profiles_to_json():
    """Extract profiles from arrow file and save as JSON files."""
    arrow_file = Path('./data/datasets/profile/default/0.0.0/b16fdb4b00bec21bf727461c88caa96c68ecd286/eeyore_profile-train.arrow')
    output_dir = Path('./data/datasets/profile/json_profiles')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Loading profiles from: {arrow_file}")
    
    # Load arrow file
    with open(str(arrow_file), 'rb') as f:
        reader = pa.ipc.open_stream(f)
        table = reader.read_all()
    
    dataset = Dataset(table)
    print(f"✓ Loaded {len(dataset)} profiles")
    
    # Save each profile as JSON
    print(f"\nExtracting profiles to: {output_dir}")
    for i, profile_data in enumerate(dataset):
        # Create filename from id_source
        profile_id = profile_data.get('id_source', str(i))
        filename = output_dir / f"profile_{profile_id}.json"
        
        # Save profile
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(profile_data, f, indent=2, ensure_ascii=False)
        
        if (i + 1) % 500 == 0:
            print(f"  Extracted {i + 1}/{len(dataset)} profiles...")
    
    print(f"\n✓ Successfully extracted all {len(dataset)} profiles to JSON files")
    print(f"  Location: {output_dir}")
    print(f"\nExample files:")
    for f in sorted(output_dir.glob("*.json"))[:5]:
        print(f"    - {f.name}")

if __name__ == '__main__':
    extract_profiles_to_json()
