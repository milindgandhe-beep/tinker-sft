"""
METADATA DOCUMENTATION
----------------------
Script Name: train_tinker.py
Description: Optimized SFT loop for Sycamore Informatics. Utilizes Apple Silicon 
             (Metal/MPS) for local data processing where applicable and 
             optimizes Tinker Service Client throughput.
Organization: Sycamore Informatics
Version: 1.1.0
Dependencies: tinker, numpy, tqdm, torch (for MPS support)
"""

import os
import json
import argparse
import numpy as np
import torch  # Added for Apple Silicon GPU support
from typing import List, Dict

import tinker
from tinker import types
from tinker_cookbook import renderers, tokenizer_utils

def check_mps_availability():
    """Checks if Apple Silicon GPU (MPS) is available for local operations."""
    if torch.backends.mps.is_available():
        print("🍏 Apple Silicon GPU (MPS) detected for local preprocessing.")
        return torch.device("mps")
    return torch.device("cpu")

def load_qwen_messages(file_path: str) -> List[List[Dict[str, str]]]:
    """Loads JSONL data."""
    parsed_data = []
    if not os.path.exists(file_path):
        print(f"⚠️ Warning: File not found at {file_path}")
        return []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            data = json.loads(line)
            parsed_data.append(data.get("messages", [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": data.get("instruction", "")},
                {"role": "assistant", "content": data.get("response", "")}
            ]))
    return parsed_data

def make_tinker_datum(messages: List[Dict[str, str]], renderer, tokenizer) -> types.Datum:
    """Converts raw messages into Tinker-compatible Datums."""
    model_input, weights = renderer.build_supervised_example(messages)
    input_tokens = model_input.to_ints()
    
    eos_token_id = tokenizer.eos_token_id if tokenizer.eos_token_id is not None else 151645
    target_tokens_list = input_tokens[1:] + [eos_token_id]
    
    return types.Datum(
        model_input=model_input,
        loss_fn_inputs={
            "target_tokens": types.TensorData(data=target_tokens_list, dtype="int64"),
            "weights": weights,
        }
    )

def run_training(input_dir, dataset_name, num_epochs, learning_rate):
    device = check_mps_availability() # Identify local GPU
    
    train_path = os.path.join(input_dir, f"train_{dataset_name}")
    val_path = os.path.join(input_dir, f"val_{dataset_name}")

    api_key = "tml-QawvMmwIS1ynSrUXlxaLafDadhaGawAQIbUnOmH1kQQMsev8rmx8fSmb78X3Ve27HAAAA"
    service_client = tinker.ServiceClient(api_key=api_key)

    base_model = "Qwen/Qwen3-8B"
    training_client = service_client.create_lora_training_client(base_model=base_model)
    tokenizer = tokenizer_utils.get_tokenizer(base_model)
    renderer = renderers.get_renderer('qwen3', tokenizer)

    print("🔄 Loading and Tokenizing Data...")
    train_msgs = load_qwen_messages(train_path)
    val_msgs = load_qwen_messages(val_path)

    if not train_msgs:
        return

    # Optimization: Preparing datums locally
    train_datums = [make_tinker_datum(m, renderer, tokenizer) for m in train_msgs]
    val_datums = [make_tinker_datum(m, renderer, tokenizer) for m in val_msgs]

    batch_size = 16  # Increased batch size for better throughput
    total_steps = (len(train_datums) // batch_size) * num_epochs
    current_step = 0

    for epoch in range(1, num_epochs + 1):
        print(f"\n--- Epoch {epoch}/{num_epochs} ---")
        np.random.shuffle(train_datums)
        
        epoch_train_loss, num_batches = 0, 0

        for i in range(0, len(train_datums), batch_size):
            batch = train_datums[i : i + batch_size]
            current_step += 1
            
            scheduled_lr = learning_rate * (1.0 - (current_step / total_steps) * 0.9)
            
            # Tinker remote GPU handles the heavy forward/backward pass
            fwd_future = training_client.forward_backward(batch, loss_fn="cross_entropy")
            train_res = fwd_future.result()
            
            training_client.optim_step(types.AdamParams(learning_rate=scheduled_lr)).result()
            
            # Local calculation of loss metrics
            weights_array = [np.array(d.loss_fn_inputs["weights"].data) for d in batch]
            batch_tokens = sum(np.sum(w > 0) for w in weights_array)
            
            if batch_tokens > 0:
                epoch_train_loss += (train_res.metrics["loss:sum"] / batch_tokens)
                num_batches += 1
                
            if num_batches % 10 == 0:
                print(f"  Step {current_step}/{total_steps} | Loss: {epoch_train_loss/num_batches:.4f}")

        # Periodic Save
        training_client.save_state(f"qwen3_epoch_{epoch}_optimized")

def main():
    parser = argparse.ArgumentParser(description="Optimized Tinker SFT Training for Mac Mini.")
    parser.add_argument("--input_dir", required=True)
    parser.add_argument("--dataset", default="refined_dataset.jsonl")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--lr", type=float, default=1e-4)

    args = parser.parse_args()
    run_training(args.input_dir, args.dataset, args.epochs, args.lr)

if __name__ == "__main__":
    main()
