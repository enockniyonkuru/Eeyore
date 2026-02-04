# Eeyore Scripts

This directory contains utility scripts and notebooks for the Eeyore project.

## New Scripts (Created during setup)

### Data Processing Scripts

#### `create_train_json_files.py`
- **Purpose**: Converts all dataset Arrow files to JSON format for easier access
- **Output**: Creates `train.json` in each dataset directory with all examples
- **Usage**: 
  ```bash
  python scripts/create_train_json_files.py
  ```

#### `extract_profiles_to_json.py`
- **Purpose**: Extracts individual profiles from Arrow format into separate JSON files
- **Output**: Creates `json_profiles/` directory with individual profile JSONs
- **Usage**: 
  ```bash
  python scripts/extract_profiles_to_json.py
  ```

#### `explore_profiles.py`
- **Purpose**: Load and display sample profile data from the profile dataset
- **Features**: Shows dataset structure and displays example profiles
- **Usage**: 
  ```bash
  python scripts/explore_profiles.py
  ```

### Model Testing Scripts

#### `test_local_model.py`
- **Purpose**: Test the locally downloaded Eeyore models with the virtual environment
- **Features**: 
  - Loads models from `data/models/` directory
  - Tests single-turn and multi-turn conversations
  - Displays GPU status
  - Validates full setup
- **Usage**: 
  ```bash
  source ../venv/bin/activate
  python scripts/test_local_model.py
  ```

### Jupyter Notebooks

#### `Eeyore_Local_Testing.ipynb`
- **Purpose**: Interactive notebook for testing models locally without Colab
- **Features**:
  - Single-turn conversation examples
  - Multi-turn conversation examples
  - Patient profile testing
  - Uses locally downloaded models
- **Usage**:
  ```bash
  source ../venv/bin/activate
  jupyter notebook scripts/Eeyore_Local_Testing.ipynb
  ```

#### `Eeyore_Colab.ipynb`
- **Purpose**: Original notebook for Google Colab testing
- **Status**: Requires Colab GPU and authentication
- **Alternative**: Use `Eeyore_Local_Testing.ipynb` for local testing

## Existing Scripts

- `Eeyore_ChatGPT_Interaction.ipynb` - Interaction examples with ChatGPT
- `eeyore_chatgpt_interaction.py` - Python version of ChatGPT interactions
- `conversation_logger.py` - Logging utility for conversations
- `patient_profiles.py` - Patient profile utilities
- `count_profiles.py` - Count profiles in datasets
- `fix_json.py` - JSON fixing utilities

## Quick Start

### 1. Set up virtual environment
```bash
cd /nas/ucb/enockniyonkuru/Eeyore
source venv/bin/activate
```

### 2. Test local models
```bash
python scripts/test_local_model.py
```

### 3. Explore datasets
```bash
python scripts/explore_profiles.py
```

### 4. Create JSON files from datasets
```bash
python scripts/create_train_json_files.py
```

### 5. Interactive Jupyter notebook
```bash
jupyter notebook scripts/Eeyore_Local_Testing.ipynb
```

## Dataset Access

All datasets are available in multiple formats:

- **Arrow format** (fast loading): `data/datasets/{dataset}/default/0.0.0/{hash}/`
- **JSON format** (human-readable): `data/datasets/{dataset}/train.json`
- **Individual profiles**: `data/datasets/profile/json_profiles/profile_*.json`

## Available Models

Pre-trained models are available in `data/models/`:
- `sft/` - SFT-tuned model (16 GB)
- `dpo_round1/` - DPO Round 1 model (16 GB)
- `dpo_round2/` - DPO Round 2 model (16 GB) - **Recommended**

## Environment Setup

The project uses a Python 3.8 virtual environment at `venv/` with:
- transformers
- torch
- accelerate
- bitsandbytes
- All other dependencies in requirements.txt

## Notes

- All scripts use the local virtual environment
- GPU support is automatic (NVIDIA RTX A6000 available)
- Models use 4-bit quantization for memory efficiency
- Datasets are pre-cached in `data/` directory
