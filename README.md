<h1 align="center">  <img src="https://github.com/MichiganNLP/Eeyore/blob/main/icon.png" width="50" height="50"> Eeyore: Realistic Depression Simulation  <br /> with Expert-in-the-Loop Supervised and Preference Optimization </h1>

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Repository Structure](#repository-structure)
- [Model Data](#model-data)
- [Model Training](#model-training)
- [Model Deployment](#model-deployment)
- [Evaluation Framework](#evaluation-framework)
- [Automatic Evaluation](#automatic-evaluation)
- [Citation](#citation)

---

## 🚀 Quick Start

See [docs/QUICK_START.md](docs/QUICK_START.md) for setup instructions and basic usage.

---

## 📁 Repository Structure

```
Eeyore/
├── docs/                          # Documentation
│   ├── QUICK_START.md            # Setup and basic usage
│   ├── ARCHITECTURE.md           # Technical architecture
│   ├── EVALUATION_FRAMEWORK.md   # Dual-judge evaluation system
│   └── START_HERE.md             # Getting started guide
│
├── code/                          # Core application and deployment code
│   ├── deploy_eeyore.py          # Eeyore model server
│   ├── deploy_eeyore_*.py        # Lightweight deployment variants
│   ├── automatic_eval.py         # Automated evaluation
│   ├── train_sft_slurm_example.sh    # SFT training script
│   ├── train_dpo_slurm_example.sh    # DPO training script
│   ├── monitor_models.py         # Model monitoring
│   ├── web_interface.py          # Web UI
│   └── templates/                # Web interface templates
│
├── scripts/                       # Analysis and evaluation scripts
│   ├── analysis/                 # Data analysis scripts
│   │   ├── analysis_*.py        # Comprehensive analysis tools
│   │   └── ANALYSIS_REPORT.md   # Analysis results
│   │
│   ├── conversations/            # Conversation data
│   │   └── conversations_v1.0/  # Versioned conversation sets
│   │
│   ├── evaluation/               # Evaluation utilities
│   │   ├── [evaluation scripts]
│   │
│   ├── judges/                   # Evaluation judges
│   │   ├── core_judges/         # Core judge implementations
│   │   │   ├── ai_judge_1_fidelity.py       # Character consistency judge
│   │   │   └── ai_judge_2_realism.py        # Conversational realism judge
│   │   └── README.md            # Judge documentation
│   │
│   └── v4_judges/               # Latest dual-judge evaluation (ACTIVE)
│       ├── judge1/              # Judge 1: Profile Fidelity
│       │   ├── code/
│       │   ├── results/
│       │   └── visualizations/
│       │
│       ├── judge2/              # Judge 2: Conversational Realism
│       │   ├── code/
│       │   ├── results/
│       │   └── visualizations/
│       │
│       └── combined_evaluation/ # Unified dual-judge framework
│           ├── combined_evaluation_all_results.csv
│           ├── create_multipanel_visualization.py
│           ├── split_multipanel_visualization.py
│           ├── generate_judge_comparison_charts.py
│           ├── create_executive_dashboard.py
│           └── visualizations/
│               ├── executive_summary_panel.png          # Full summary view
│               ├── executive_dashboard.html             # Interactive dashboard
│               └── executive_summary_panels/            # Individual panel exports
│                   ├── 01_model_rankings.png
│                   ├── 02_judge_comparison.png
│                   ├── 03_performance_consistency.png
│                   ├── 04_patient_performance_line.png
│                   ├── 05_metrics_radar.png
│                   ├── 06_metrics_breakdown.png
│                   └── CAPTIONS.md                      # Figure descriptions
│
├── data/                          # Dataset and model storage
│   ├── datasets/
│   │   ├── sft/                 # SFT training data
│   │   ├── dpo_round1/          # DPO round 1 preference data
│   │   ├── dpo_round2/          # DPO round 2 preference data
│   │   └── profile/             # Patient profile data
│   │
│   ├── models/
│   │   ├── sft/                 # SFT model checkpoints
│   │   ├── dpo_round1/          # DPO round 1 models
│   │   └── dpo_round2/          # DPO round 2 models
│   │
│   └── huggingface_cache/       # HF model cache
│
├── dump/                          # Archive of old experiments and drafts
│   ├── draft_scripts/
│   ├── tmpv4_cbv9s/
│   ├── v2_5_experiments_2_patients/
│   ├── v4_experiments_10_patients/
│   └── [other old evaluation runs]
│
├── README.md                      # This file
├── requirements.txt              # Python dependencies
└── .env                          # Environment configuration
```

### Key Shortcuts

- **Latest Evaluation:** `scripts/v4_judges/combined_evaluation/`
- **Executive Summary:** `scripts/v4_judges/combined_evaluation/visualizations/executive_summary_panel.png`
- **Interactive Dashboard:** `scripts/v4_judges/combined_evaluation/visualizations/executive_dashboard.html`
- **Core Judges API:** `scripts/judges/core_judges/`
- **Documentation:** `docs/`

---

## 📊 Model Data

| Stage | Link |
|-------|------|
| Separated Profiles and Dialogues | [liusiyang/eeyore_profile](https://huggingface.co/datasets/liusiyang/eeyore_profile) |
| Instruction-tuning Data for SFT | [liusiyang/eeyore_depression_sft](https://huggingface.co/datasets/liusiyang/eeyore_depression_sft) |
| Model-generated Preference Data for DPO S1 | [liusiyang/eeyore_depression_generated_preference](https://huggingface.co/datasets/liusiyang/eeyore_depression_generated_preference) |
| Expert-annotated Preference Data for DPO S2 | [liusiyang/eeyore_depression_expert_preference](https://huggingface.co/datasets/liusiyang/eeyore_depression_expert_preference) |

---

## 🤖 Model Checkpoints

| Stage | Link |
|-------|------|
| SFT | [liusiyang/eeyore_sft_llama3.1_8B_epoch2](https://huggingface.co/liusiyang/eeyore_sft_llama3.1_8B_epoch2) |
| DPO-1 | [liusiyang/eeyore_sft_epoch2_dpo_round1_epoch1_llama3.1_8B](https://huggingface.co/liusiyang/eeyore_sft_epoch2_dpo_round1_epoch1_llama3.1_8B) |
| DPO-2 | [liusiyang/eeyore_sft_epoch2_dpo_round2_epoch1_llama3.1_8B](https://huggingface.co/liusiyang/eeyore_sft_epoch2_dpo_round2_epoch1_llama3.1_8B) |

---

## 🎯 Model Training

### SFT Script with Slurm
```
# Load any necessary modules
source ~/.bashrc
cd $LOG_DIR
export PATH=$CONDA_ENV_PATH/bin:$PATH
conda init bash
conda activate $CONDA_ENV_NAME
deepspeed  --module openrlhf.cli.train_sft \
   --max_len 4096 \
   --dataset liusiyang/eeyore_depression_sft \
   --input_key messages \
   --train_batch_size 16 \
   --micro_train_batch_size 2 \
   --apply_chat_template \
   --tokenizer_chat_template "{% set loop_messages = messages %}{% for message in loop_messages %}{% set content = '<|start_header_id|>' + message['role'] + '<|end_header_id|>\n\n'+ message['content'] | trim + '<|eot_id|>' %}{% if loop.index0 == 0 %}{% set content = bos_token + content %}{% endif %}{{ content }}{% endfor %}{% if add_generation_prompt %}{{ '<|start_header_id|>assistant<|end_header_id|>\n\n' }}{% endif %}" \
   --max_samples 3500 \
   --pretrain meta-llama/Llama-3.1-8B-Instruct \
   --save_path $SAVE_PATH \
   --save_steps -1 \
   --eval_dataset liusiyang/eeyore_depression_sft \
   --eval_split train \
   --logging_steps 1 \
   --eval_steps 30 \
   --zero_stage 3 \
   --max_epochs 2 \
   --bf16 \
   --flash_attn \
   --l2 1e-3 \
   --multiturn \
   --learning_rate 5e-6 \
   --use_wandb $WANDB_API_KEY \
   --gradient_checkpointing \
```

[DPO Script with Slurm](https://github.com/MichiganNLP/Eeyore/blob/main/code/train_dpo_slurm_example.sh)

```
# Load any necessary modules
source ~/.bashrc
cd $LOG_DIR
export PATH=$CONDA_ENV_PATH/bin:$PATH
conda init bash
conda activate $CONDA_ENV_NAME


deepspeed  --module openrlhf.cli.train_dpo \
   --save_path $SAVE_PATH \
   --save_steps 30 \
   --logging_steps 30 \
   --eval_dataset liusiyang/eeyore_depression_generated_preference \ #Just to see the metrics on the training set
   --eval_steps 200 \
   --eval_split train \
   --train_batch_size 8 \
   --micro_train_batch_size 1 \
   --pretrain $SFT_MODEL \
   --bf16 \
   --max_epochs 1 \
   --max_len 5120 \
   --zero_stage 3 \
   --learning_rate 5e-7 \
   --beta 0.1 \
   --dataset liusiyang/eeyore_depression_generated_preference \
   --apply_chat_template \
   --chosen_key chosen \
   --rejected_key rejected \
   --prompt_key prompt \
   --flash_attn \
   --gradient_checkpointing \
   --use_wandb $WANDB_API_KEY \
   --ref_offload \
```

# Model Deployment

We provide an OpenAI similar web server for easy integration and evaluation. The server accepts standard OpenAI chat completion requests and returns responses in the same format.

## Start with Generation Parameters used in Experiments
```bash
export PYTHONPATH=${project_dir}
# cd where you put the eeyore model
cd ./output_dir
python ../code/deploy_eeyore.py \
  --model ${model_name} \
  --host 127.0.0.1 \
  --port 6416 \
  --temperature 1.0 \
  --top-p 0.8 \
  --max-new-tokens 4096 \
  --sequence-bias "[[[128009], -4.0]]" \
  --exponential-decay-length-penalty 0 1.01
```

## API Usage
The server provides OpenAI-compatible endpoints:

### Chat Completions
```bash
curl -X POST http://127.0.0.1:6416/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "How are you feeling today?"}
    ]
  }'
```

---

## 📈 Evaluation Framework

### Dual-Judge Evaluation System

Eeyore uses a comprehensive dual-judge evaluation framework to assess model quality across multiple dimensions:

#### Judge 1: Profile Fidelity (Character Consistency)
Evaluates how well models maintain personality profiles and character consistency:
- **Language Coherence:** Consistent vocabulary, speaking style, and grammar
- **Engagement Quality:** Natural responsiveness and conversation engagement
- **Profile Fidelity:** Adherence to established personality traits and backstory

**Implementation:** `scripts/judges/core_judges/ai_judge_1_fidelity.py`

#### Judge 2: Conversational Realism (Authenticity)
Measures how authentically conversational and emotionally intelligent responses are:
- **Language Coherence:** Natural flow and readability
- **Conversational Realism:** Human-like dialogue without robotic patterns
- **Emotional Consistency:** Appropriate emotional tone matching context

**Implementation:** `scripts/judges/core_judges/ai_judge_2_realism.py`

### Latest Evaluation Results

**Test Set:** 30 conversations (10 patients × 3 models)
**Evaluated Models:**
- GPT-5.2 (Reference)
- Llama 3.1 70B (Competitor)
- Eeyore (Our Model)

**Key Findings:**
- **Winner:** GPT-5.2 with 0.564 aggregated score
- **Profile Fidelity Leader:** GPT-5.2 (0.874/1.0)
- **Consistency Champion:** GPT-5.2 (97.3% across patients)

See `scripts/v4_judges/combined_evaluation/visualizations/executive_summary_panels/CAPTIONS.md` for detailed results and analysis.

### How to Run Evaluation

```bash
# Evaluate a new model
cd scripts/v4_judges/judge1/code
python evaluate_v4_judge1_all_patients.py

cd ../judge2/code
python evaluate_v4_judge2_all_patients.py

# Generate combined evaluation
cd ../combined_evaluation
python combined_evaluation.py
python create_multipanel_visualization.py
python create_executive_dashboard.py
```

---

# 🔍 Automatic Evaluation

### Reproducing Eeyore and Evaluating

First, deploy the Eeyore model as mentioned in Model Deployment.

```bash
export PYTHONPATH=${project_dir}
python ./code/automatic_eval.py --experiment-name=eeyore --experiment-model=${model_name} --base-url="http://127.0.0.1:6416/v1"
```

### Reproducing Baselines and Evaluating

If you find our reproduction useful, please also cite our work. Thank you!

```bash
export PYTHONPATH=${project_dir}
python ./code/automatic_eval.py --experiment-name=roleplay-doh --experiment-model="gpt-4o-2024-08-06" --base-url="https://api.openai.com/v1" --api-key=${api_key} --temperature=0.7 --top-p=1.0
```

```bash
export PYTHONPATH=${project_dir}
python ./code/automatic_eval.py --experiment-name=patient-psi --experiment-model="gpt-4o-2024-08-06" --base-url="https://api.openai.com/v1" --api-key=${api_key} --temperature=0.8 --top-p=1.0
```

---

# 📚 Citation
```
@inproceedings{liu-etal-2025-eeyore,
    title = "Eeyore: Realistic Depression Simulation via Expert-in-the-Loop Supervised and Preference Optimization",
    author = "Liu, Siyang  and
      Brie, Bianca  and
      Li, Wenda  and
      Biester, Laura  and
      Lee, Andrew  and
      Pennebaker, James  and
      Mihalcea, Rada",
    editor = "Che, Wanxiang  and
      Nabende, Joyce  and
      Shutova, Ekaterina  and
      Pilehvar, Mohammad Taher",
    booktitle = "Findings of the Association for Computational Linguistics: ACL 2025",
    month = jul,
    year = "2025",
    address = "Vienna, Austria",
    publisher = "Association for Computational Linguistics",
    url = "https://aclanthology.org/2025.findings-acl.707/",
    pages = "13750--13770",
    ISBN = "979-8-89176-256-5",
    abstract = "Large Language Models (LLMs) have been previously explored for mental healthcare training and therapy client simulation, but they still fall short in authentically capturing diverse client traits and psychological conditions. We introduce \textbf{Eeyore} , an 8B model optimized for realistic depression simulation through a structured alignment framework, incorporating expert input at every stage.First, we systematically curate real-world depression-related conversations, extracting depressive traits to guide data filtering and psychological profile construction, and use this dataset to instruction-tune Eeyore for profile adherence. Next, to further enhance realism, Eeyore undergoes iterative preference optimization{---}first leveraging model-generated preferences and then calibrating with a small set of expert-annotated preferences.Throughout the entire pipeline, we actively collaborate with domain experts, developing interactive interfaces to validate trait extraction and iteratively refine structured psychological profiles for clinically meaningful role-play customization.Despite its smaller model size, the Eeyore depression simulation outperforms GPT-4o with SOTA prompting strategies, both in linguistic authenticity and profile adherence."
}
```


