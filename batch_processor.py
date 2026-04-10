"""
METADATA DOCUMENTATION
----------------------
Script Name: batch_processor.py
Description: Local batch CSV processor optimized for Mac Mini GPU.
Organization: Sycamore Informatics
Version: 2.0.0
"""

import torch
import pandas as pd
import argparse
import os
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
from tqdm import tqdm

def process_batch(input_csv, lora_path, model_name):
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    
    # Load Model & Tokenizer
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        dtype=torch.float16,
        device_map=device,
        trust_remote_code=True
    )
    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
    
    print("Attaching LoRA adapters...")
    model = PeftModel.from_pretrained(model, lora_path, dtype=torch.float16)

    # Load CSV
    df = pd.read_csv(input_csv)
    if 'prompt' not in df.columns:
        print("❌ Error: CSV must have a 'prompt' column.")
        return

    results = []
    print(f"🚀 Processing {len(df)} prompts on Mac GPU...")

    for _, row in tqdm(df.iterrows(), total=len(df), desc="Generating"):
        # 1. Use the exact prompt template from your reference
        prompt = f"System: Answer based on Sycamore Informatics procedures.\nUser: {row['prompt']}\nAssistant:"
    
        inputs = tokenizer(prompt, return_tensors="pt").to(device)

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=256,
#                temperature=0.1,
                repetition_penalty=1.2,    # Increased to break the Document Control loops
                do_sample=False,           # Use greedy decoding for factual procedures
                pad_token_id=tokenizer.eos_token_id,
                eos_token_id=tokenizer.eos_token_id
            )
        
        # 2. String-based Slicing (More robust than token-slicing for Mac GPU)
        full_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Remove the prompt by finding the last occurrence of "Assistant:"
        if "Assistant:" in full_text:
            answer = full_text.split("Assistant:")[-1].strip()
        else:
            # Fallback: remove the prompt text directly if split fails
            answer = full_text.replace(prompt.replace("\n", " "), "").strip()

        # 3. Stop-String Truncation
        # If the model starts generating a new turn (User: or System:), cut it off
        for stop_word in ["User:", "System:", "Assistant:"]:
            answer = answer.split(stop_word)[0].strip()
            
        results.append(answer)

    df['response'] = results
    output_file = f"results_{os.path.basename(input_csv)}"
    df.to_csv(output_file, index=False)
    print(f"✅ Completed. Saved to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--lora", default="./local_model")
    parser.add_argument("--model", default="Qwen/Qwen3-8B")
    args = parser.parse_args()
    process_batch(args.input, args.lora, args.model)
