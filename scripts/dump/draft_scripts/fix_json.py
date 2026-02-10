#!/usr/bin/env python3
import json

# Read the raw content
with open('10_profiles.json', 'r') as f:
    content = f.read()

# Fix the JSON structure - remove malformed double closing braces with comma
lines = content.split('\n')
fixed_lines = []
skip_next = False

for i, line in enumerate(lines):
    if skip_next:
        skip_next = False
        continue
    
    # Skip extra closing braces with comma before Patient entries
    if line.strip() == '}' and i + 1 < len(lines) and lines[i + 1].strip() == '},':
        if i + 2 < len(lines) and lines[i + 2].strip().startswith('"Patient_'):
            fixed_lines.append('},')
            skip_next = True
            continue
    
    fixed_lines.append(line)

fixed_content = '\n'.join(fixed_lines)

# Write back
with open('10_profiles.json', 'w') as f:
    f.write(fixed_content)

# Validate
try:
    with open('10_profiles.json', 'r') as f:
        data = json.load(f)
    print(f"✓ Fixed JSON - loaded {len(data)} profiles successfully")
    print("Available profiles:", list(data.keys()))
except Exception as e:
    print(f"✗ Error: {e}")
