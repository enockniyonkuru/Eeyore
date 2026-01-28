# Eeyore Datasets

This folder contains all the Eeyore datasets for depression simulation training and evaluation.

## Dataset Structure

```
data/
├── datasets/           # Extracted and formatted datasets (viewable format)
│   ├── profile/        # Patient profiles and conversation examples
│   ├── sft/            # SFT (Supervised Fine-Tuning) instruction data
│   ├── dpo_round1/     # DPO Round 1 - Model-generated preference pairs
│   └── dpo_round2/     # DPO Round 2 - Expert-annotated preference pairs
│
├── models/             # Pre-trained Eeyore models (~48 GB)
│   ├── sft/                                    # SFT model (~16 GB)
│   ├── eeyore_sft_epoch2_dpo_round1_epoch1.../  # DPO Round 1 (~16 GB)
│   ├── eeyore_sft_epoch2_dpo_round2_epoch1.../  # DPO Round 2 (~16 GB) - BEST
│   └── README.md                               # Model documentation
│
├── test_profile_cognitive_model.json  # Test profiles for evaluation
├── huggingface_cache/  # Hugging Face cache (ignored by git)
└── README.md           # This file
```

## Datasets

### 1. Profile Dataset (`profile/train.json`)
- **Source**: `liusiyang/eeyore_profile`
- **Examples**: 3,209
- **Format**: Patient profiles and conversation transcripts
- **Use**: Reference profiles showing conversation examples with depression traits
- **Files**: `train.json`, `train.parquet`

### 2. SFT Dataset (`sft/train.json`)
- **Source**: `liusiyang/eeyore_depression_sft`
- **Examples**: 3,209
- **Format**: Instruction-tuning data with chat messages
- **Use**: Training the base model with supervised fine-tuning (SFT)
- **Files**: `train.json`, `train.parquet`

### 3. DPO Round 1 Dataset (`dpo_round1/train.json`)
- **Source**: `liusiyang/eeyore_depression_generated_preference`
- **Examples**: 1,605
- **Format**: Preference pairs (chosen/rejected responses)
- **Use**: First round of Direct Preference Optimization using model-generated pairs
- **Files**: `train.json`, `train.parquet`

### 4. DPO Round 2 Dataset (`dpo_round2/train.json`)
- **Source**: `liusiyang/eeyore_depression_expert_preference`
- **Examples**: 317
- **Format**: Preference pairs (chosen/rejected responses)
- **Use**: Second round of DPO using expert-annotated preference pairs
- **Files**: `train.json`, `train.parquet`

## File Formats

Each dataset is provided in two formats for flexibility:

### JSON Format (`.json`)
- **Advantages**: Human-readable, easy to inspect, standard format
- **Use case**: Exploration, inspection, prototyping
- **Viewing**: Open in any text editor or use `jq` for filtering

### Parquet Format (`.parquet`)
- **Advantages**: Efficient storage, faster I/O, columnar format
- **Use case**: Training scripts, production use
- **Viewing**: Use pandas or datasets library:
  ```python
  import pandas as pd
  df = pd.read_parquet('data/datasets/profile/train.parquet')
  print(df.head())
  ```

## Total Dataset Size

```
Total: 66 MB (across all datasets and formats)
- Profile: ~8 MB (3,209 examples)
- SFT: ~8 MB (3,209 examples)
- DPO Round 1: ~3 MB (1,605 examples)
- DPO Round 2: ~0.1 MB (317 examples)
```

## Data Schema

### Profile/SFT Data
```json
{
  "messages": [
    {
      "role": "assistant|user",
      "content": "message text"
    }
  ],
  "source": "Red_depression",
  "id_source": "unique_id",
  "profile": {
    "age": "age_range",
    "situation_of_the_client": "description",
    "symptom_severity": {...},
    "cognition_distortion_exhibition": {...},
    "depression_severity": "level",
    ...
  }
}
```

### DPO Data
```json
{
  "prompt": "initial message",
  "chosen": "preferred response",
  "rejected": "non-preferred response"
}
```

## Usage

### Loading with Datasets Library
```python
from datasets import load_dataset
import pandas as pd

# Load from HuggingFace (cached locally)
dataset = load_dataset('liusiyang/eeyore_profile')

# Or load local parquet files
df = pd.read_parquet('data/datasets/profile/train.parquet')
```

### Loading with Pandas
```python
import pandas as pd
import json

# Load JSON
with open('data/datasets/profile/train.json') as f:
    data = json.load(f)

# Load Parquet
df = pd.read_parquet('data/datasets/profile/train.parquet')
```

### For Training Scripts
The training scripts reference these datasets by their HuggingFace IDs:
```bash
--dataset liusiyang/eeyore_depression_sft
--dataset liusiyang/eeyore_depression_generated_preference
--dataset liusiyang/eeyore_depression_expert_preference
```

The `load_dataset()` call will automatically use the cached versions if available.

## Gitignore

These datasets and models are added to `.gitignore` to prevent them from being committed to git:

```ignore
# Hugging Face Datasets and Cache
data/huggingface_cache/
data/models/
.cache/

# Model weights
*.bin
*.pt
*.pth
*.ckpt
*.safetensors
```

**Size considerations**: 
- Datasets: ~66 MB (viewable JSON + Parquet)
- Models: ~48 GB (3 large language models)
- These are excluded from git to keep repo size manageable

## Downloading Fresh Data

To re-download the datasets, run:
```bash
export HF_TOKEN=your_hf_token
python code/download_datasets.py
python code/save_datasets_locally.py
```

Or download only specific datasets:
```bash
python code/download_datasets.py --datasets profile sft
```

## Downloading Models

To download the pre-trained models (~48 GB total):

```bash
export HF_TOKEN=your_hf_token
python code/download_models.py

# Download specific models:
python code/download_models.py --models dpo_round2        # Best model only
python code/download_models.py --models sft dpo_round1    # SFT + DPO Round 1

# List available models:
python code/download_models.py --list
```

See [models/README.md](models/README.md) for detailed model information and usage instructions.

## Notes

- All datasets are **gated datasets** on Hugging Face - you need to:
  1. Create a HuggingFace account
  2. Accept the dataset agreements on each dataset page
  3. Use an HF token for authentication

- The cache directory `data/huggingface_cache/` is ignored by git and can be safely deleted
- The extracted datasets in `data/datasets/` contain all the raw data you need to explore and use
