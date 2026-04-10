"""
METADATA DOCUMENTATION
----------------------
Script Name: chat_client.py
Description: Interactive local chat client optimized for Mac Mini (MPS).
             Loads a base Qwen model and attaches local LoRA adapters.
Organization: Sycamore Informatics
Version: 2.0.0
"""

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import argparse
import sys

def run_chat(lora_path, model_name):
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    
    print(f"Loading {model_name} with Mac-optimized settings...")
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16,
        device_map=device,
        low_cpu_mem_usage=True,
        trust_remote_code=True
    )
    
    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
    tokenizer.pad_token = tokenizer.eos_token

    print(f"Loading LoRA from {lora_path}...")
    model = PeftModel.from_pretrained(model, lora_path, torch_dtype=torch.float16)

    chat_history = []
    print("\n🚀 Sycamore Local Assistant Ready! (Type 'quit' to exit)\n")

    while True:
        user_input = input("User: ")
        if user_input.lower() in ['quit', 'exit']: break
        if not user_input.strip(): continue

        chat_history.append({"role": "user", "content": user_input})
        
        # Simple prompt formatting for Qwen
        prompt = f"System: Answer based on Sycamore Informatics procedures.\nUser: {user_input}\nAssistant:"
        inputs = tokenizer(prompt, return_tensors="pt").to(device)
        input_length = inputs.input_ids.shape[1]

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=512,
                temperature=0.7,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id,
                repetition_penalty=1.1
            )

        new_tokens = outputs[0][input_length:]
        response = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
        print(f"\nAssistant: {response}\n")
        chat_history.append({"role": "assistant", "content": response})

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lora", default="./local_model", help="Path to extracted LoRA weights")
    parser.add_argument("--model", default="Qwen/Qwen3-8B")
    args = parser.parse_args()
    run_chat(args.lora, args.model)
