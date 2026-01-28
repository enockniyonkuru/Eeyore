# Eeyore ChatGPT Interaction - Setup & Usage

This folder contains everything needed to run multi-turn conversations between Eeyore patient simulations and ChatGPT.

## Files

- **eeyore_chatgpt_interaction.py** - Main script for running conversations
- **patient_profiles.py** - Patient profile definitions (Reddit-style prompts)
- **conversation_logger.py** - Logging utilities for conversations
- **colab_notebook.ipynb** - Google Colab version (in root directory)

## Setup

### Requirements
```bash
pip install torch transformers openai safetensors accelerate
```

### API Key
Set your OpenAI API key:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

## Usage

### Run from terminal
```bash
python eeyore_chatgpt_interaction.py \
  --model-path ../data/models/dpo_round2 \
  --turns 10 \
  --output-dir ./eeyore_chatgpt_logs \
  --model gpt-4-turbo
```

### Arguments
- `--api-key` - OpenAI API key (or set OPENAI_API_KEY env var)
- `--model-path` - Path to Eeyore model (default: ../data/models/dpo_round2)
- `--turns` - Number of conversation turns (default: 10)
- `--output-dir` - Output directory for logs (default: ./eeyore_chatgpt_logs)
- `--model` - ChatGPT model to use (default: gpt-4-turbo)

## Output

Logs are saved in the output directory:
- `profile_1_conversation.json` - Individual conversation logs
- `profile_2_conversation.json`
- `profile_3_conversation.json`
- `all_conversations_combined.json` - All conversations in one file
- `summary.json` - Execution summary with metadata

## Patient Profiles

1. **Profile 1** - Anxiety & Sleep Issues
2. **Profile 2** - Chronic Pain Management  
3. **Profile 3** - Depression & Isolation

Each uses a realistic Reddit-style prompt (without Reddit indicators) as the initial patient message.

## Google Colab

For cloud execution, use the notebook in the root directory: `Eeyore_ChatGPT_Interaction.ipynb`

Features:
- Automatic GPU support
- No local dependencies needed
- Integrated logging and reporting
