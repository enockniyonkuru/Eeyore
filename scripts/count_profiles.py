import json

# Load profile dataset
with open('data/datasets/profile/train.json', 'r') as f:
    profile_data = json.load(f)

# Load sft dataset  
with open('data/datasets/sft/train.json', 'r') as f:
    sft_data = json.load(f)

print('=== PROFILE DATASET ===')
print(f'Total entries: {len(profile_data)}')

# Count unique profiles in profile dataset
profile_profiles = set()
for item in profile_data:
    if 'profile' in item:
        profile_profiles.add(item['profile'])
print(f'Unique profiles: {len(profile_profiles)}')

# Count unique id_sources
profile_ids = set()
for item in profile_data:
    if 'id_source' in item:
        profile_ids.add(item['id_source'])
print(f'Unique id_source values: {len(profile_ids)}')

print()
print('=== SFT DATASET ===')
print(f'Total entries: {len(sft_data)}')

# Count unique system prompts (which contain profiles) in SFT
sft_profiles = set()
for item in sft_data:
    messages = item.get('messages', [])
    for msg in messages:
        if msg.get('role') == 'system':
            sft_profiles.add(msg.get('content', ''))
            break
print(f'Unique system prompts (profiles): {len(sft_profiles)}')
