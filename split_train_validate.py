"""
METADATA DOCUMENTATION
----------------------
Script Name: split_train_validate.py
Description: Splits a single JSONL dataset into training and validation sets 
             while maintaining record integrity for SFT workflows.
Organization: Sycamore Informatics
Version: 1.0.0
Dependencies: tqdm

USAGE GUIDELINES
----------------
1. Ensure dependencies are installed: pip install tqdm
2. Run from the command line:
   python split_train_validate.py input_data.jsonl --ratio 0.8
3. Arguments:
   - input: (Required) Path to the source .jsonl file.
   - --ratio: (Optional) Fraction of data for training (0.0 to 1.0). Default is 0.8.
4. Output: 
   - Creates 'train_input_data.jsonl' and 'val_input_data.jsonl' in the same directory.
"""

# /// script
# dependencies = [
#   "tqdm",
# ]
# ///

import os
import sys
import json
import argparse
import random
from pathlib import Path
from tqdm import tqdm

def split_dataset(input_file: str, train_ratio: float = 0.8):
    """
    Reads a JSONL file and splits records into training and validation files.
    
    Args:
        input_file (str): Path to the source .jsonl file.
        train_ratio (float): Fraction of data to allocate to training (0.0 to 1.0).
    
    Returns:
        None: Writes files directly to the filesystem.
    """
    input_path = Path(input_file)
    if not input_path.exists():
        print(f"❌ Error: {input_file} not found.")
        return

    # Define output paths based on input name
    output_dir = input_path.parent
    train_file = output_dir / f"train_{input_path.name}"
    val_file = output_dir / f"val_{input_path.name}"

    # Read all lines into memory for shuffling
    print(f"📖 Reading {input_path.name}...")
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return

    total_records = len(lines)
    if total_records == 0:
        print("⚠️ File is empty. Nothing to split.")
        return

    # Shuffle to ensure even distribution of chunks/documents
    # Fixed seed (42) ensures that re-running the split on the same file yields same results
    random.seed(42)  
    random.shuffle(lines)

    # Calculate split index
    split_idx = int(total_records * train_ratio)
    train_lines = lines[:split_idx]
    val_lines = lines[split_idx:]

    print(f"⚖️  Splitting {total_records} records (Ratio: {train_ratio})...")

    # Write Training Set
    with open(train_file, 'w', encoding='utf-8') as f:
        for line in tqdm(train_lines, desc="Writing Train set", unit="rec"):
            f.write(line)

    # Write Validation Set
    with open(val_file, 'w', encoding='utf-8') as f:
        for line in tqdm(val_lines, desc="Writing Val set  ", unit="rec"):
            f.write(line)

    print("-" * 40)
    print(f"✅ Split Complete!")
    print(f"📝 Train: {train_file} ({len(train_lines)} records)")
    print(f"📝 Val:   {val_file} ({len(val_lines)} records)")

def main():
    """
    Main entry point for the SFT Dataset Splitter CLI.
    """
    parser = argparse.ArgumentParser(description="Split JSONL data into training and validation sets.")
    
    # Positional argument for input file
    parser.add_argument("input", help="The source .jsonl file to split")
    
    # Optional argument for ratio
    parser.add_argument(
        "--ratio", 
        type=float, 
        default=0.8, 
        help="Percentage of data for training (default: 0.8)"
    )

    args = parser.parse_args()

    # Validation logic for the ratio argument
    if not 0 < args.ratio < 1:
        print("❌ Error: Ratio must be a float between 0 and 1 (e.g., 0.8).")
        sys.exit(1)

    try:
        split_dataset(args.input, args.ratio)
    except KeyboardInterrupt:
        print("\nProcess interrupted by user.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
