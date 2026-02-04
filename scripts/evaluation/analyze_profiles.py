import json
import os
from collections import defaultdict, Counter

# Load the train.json file
profile_path = "/nas/ucb/enockniyonkuru/Eeyore/data/datasets/profile/train.json"

with open(profile_path, 'r') as f:
    data = json.load(f)

print(f"Total entries: {len(data)}\n")

# Dictionary to track field presence and values
field_presence = defaultdict(int)
field_values = defaultdict(set)
field_examples = defaultdict(list)

# Parse each entry
for entry in data:
    if 'profile' in entry:
        # The profile is a JSON string, so we need to parse it
        try:
            profile = json.loads(entry['profile'])
        except:
            print(f"Failed to parse profile for id: {entry.get('id_source', 'unknown')}")
            continue
        
        # Track all top-level fields
        for field, value in profile.items():
            field_presence[field] += 1
            
            # Handle nested dicts (like symptom_severity, cognition_distortion_exhibition)
            if isinstance(value, dict):
                field_values[field].add("(dict with nested fields)")
            else:
                # For scalar values, track unique values
                field_values[field].add(str(value))
            
            # Store examples
            if len(field_examples[field]) < 2:
                field_examples[field].append((entry.get('id_source', 'unknown'), value))

# Calculate statistics
print("="*80)
print("FIELD ANALYSIS")
print("="*80)
print(f"\nTotal unique fields found: {len(field_presence)}\n")

# Sort by field name for better readability
sorted_fields = sorted(field_presence.items(), key=lambda x: -x[1])

for field, count in sorted_fields:
    percentage = (count / len(data)) * 100
    print(f"\n{field}:")
    print(f"  Count: {count}/{len(data)} ({percentage:.1f}%)")
    
    # Show unique values
    unique_vals = field_values[field]
    if len(unique_vals) <= 15 and "(dict" not in str(unique_vals):
        print(f"  Unique values: {len(unique_vals)}")
        for val in sorted(unique_vals):
            print(f"    - {val}")
    elif "(dict" in str(unique_vals):
        print(f"  Type: Nested dictionary")
    else:
        print(f"  Unique values: {len(unique_vals)} (too many to list)")

# Specific analysis for the fields the user asked about
print("\n" + "="*80)
print("SPECIFIC FIELD ANALYSIS")
print("="*80)

target_fields = [
    "resistance toward the support",
    "depression severity",
    "suicidal ideation severity",
    "homicidal ideation severity"
]

for target_field in target_fields:
    matching_fields = [f for f in field_presence.keys() if target_field.lower() in f.lower()]
    
    if matching_fields:
        for field in matching_fields:
            print(f"\n{field}:")
            print(f"  Present in: {field_presence[field]}/{len(data)} entries ({field_presence[field]/len(data)*100:.1f}%)")
            print(f"  Unique categories: {len(field_values[field])}")
            for val in sorted(field_values[field]):
                if len(str(val)) < 100:
                    count = sum(1 for entry in data if 'profile' in entry and field in json.loads(entry['profile']) and str(json.loads(entry['profile'])[field]) == val)
                    print(f"    - {val} ({count} entries)")
    else:
        print(f"\n{target_field}: NOT FOUND")

print("\n" + "="*80)
print("SAMPLE PROFILE (First Entry)")
print("="*80)
if data and 'profile' in data[0]:
    sample_profile = json.loads(data[0]['profile'])
    print(json.dumps(sample_profile, indent=2))
