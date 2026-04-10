# ==========================================
# SYCAMORE INFORMATICS - MASTER AI PIPELINE
# ==========================================
# Description: End-to-end workflow for Qwen3-8B SFT
# Version: 3.0.0 (Mac-Optimized)

# --- Configuration ---
UV           := uv run python
DATA_DIR     := ./data
RAW_PDFS     := $(DATA_DIR)/pdfs
DATASET_NAME := refined_dataset.jsonl
RAW_JSONL    := $(DATA_DIR)/$(DATASET_NAME)
PROMPTS_CSV  := $(DATA_DIR)/prompts.csv

# --- Tinker Cloud Vars ---
# Replace with your actual run ID from the Tinker dashboard
RUN_ID       := ed8f11d8-932f-5c4e-8d0b-673d6f960a5b:train:0
TRAIN_STATE  := tinker://$(RUN_ID)/weights/qwen3_epoch_3_optimized

# --- Local Mac Vars ---
LOCAL_LORA   := ./qwen3_lora
ARCHIVE      := qwen3_epoch3_final.tar
BASE_MODEL   := Qwen/Qwen3-8B

# --- Targets ---

.PHONY: help all setup prepare train download chat batch clean

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

all: prepare train download batch ## Run the entire pipeline from scratch

setup: ## Install necessary local dependencies
	uv pip install torch transformers peft pandas tqdm accelerate

# --- Stage 1: Data Engineering ---

prepare: ## Extract PDF text and validate for Tinker
	@echo "--- 📄 Processing Sycamore Documents ---"
	mkdir -p $(DATA_DIR)
	$(UV) pdf2sft.py --input $(RAW_PDFS) --output $(RAW_JSONL)
	$(UV) validate_tinker.py $(RAW_JSONL)
	$(UV) split_train_validate.py $(RAW_JSONL) --ratio 0.8

# --- Stage 2: Cloud Training ---

train: ## Trigger SFT Training on Tinker Cloud
	@echo "--- ☁️ Starting Tinker Cloud Training ---"
	$(UV) train_tinker.py --input_dir $(DATA_DIR) --dataset $(DATASET_NAME)

# --- Stage 3: Weight Extraction ---

download: ## Convert training state to sampler and fetch .tar
	@echo "--- 📡 Fetching Weights from Tinker ---"
	$(UV) sampler.py
	@echo "--- 📦 Extracting to $(LOCAL_LORA) ---"
	mkdir -p $(LOCAL_LORA)
	tar -xvf $(ARCHIVE) -C $(LOCAL_LORA)
	@echo "✅ Weights ready for Apple Silicon."

# --- Stage 4: Local Inference (MPS Optimized) ---

chat: ## Launch interactive local chat (Uses Mac GPU)
	@echo "--- 🚀 Starting Mac-Optimized Chat ---"
	$(UV) chat_client.py --lora $(LOCAL_LORA) --model $(BASE_MODEL)

batch: ## Process CSV prompts locally (Uses Mac GPU)
	@echo "--- 🚀 Starting Local Batch Processing ---"
	$(UV) batch_processor.py --input $(PROMPTS_CSV) --lora $(LOCAL_LORA) --model $(BASE_MODEL)

# --- Cleanup ---

clean: ## Wipe local data and models
	@echo "--- 🧹 Cleaning Workspace ---"
	rm -rf $(LOCAL_LORA)
	rm -f $(DATA_DIR)/*.jsonl
	rm -f $(ARCHIVE)
	rm -f results_*.csv
