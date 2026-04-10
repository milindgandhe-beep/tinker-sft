"""
METADATA DOCUMENTATION
----------------------
Script Name: validate_tinker.py
Description: Validates JSONL files against the Tinker SFT (Supervised Fine-Tuning) 
             schema to ensure structural integrity and role consistency.
Organization: Sycamore Informatics
Version: 1.0.0
Dependencies: Standard Python Libraries (json, os, sys)

USAGE GUIDELINES
----------------
1. Run from the command line:
   python validate_tinker.py your_dataset.jsonl
2. If no file is specified, the script defaults to 'refined_dataset.jsonl'.
3. The validator checks for:
   - Proper JSON syntax per line.
   - Presence of the "messages" top-level key as a list.
   - Existence of "role" and "content" keys in every message.
   - Adherence to valid roles: 'system', 'user', or 'assistant'.
4. Review the Summary at the end of the execution for a pass/fail count.
"""

import json
import os
import sys

def validate_tinker_jsonl(file_path):
    """
    Parses a JSONL file and validates it against the expected Tinker SFT format.
    
    Args:
        file_path (str): The path to the .jsonl file to be validated.
        
    Returns:
        None: Results and statistics are printed directly to the console.
    """
    if not os.path.exists(file_path):
        print(f"❌ Error: File '{file_path}' not found.")
        return

    stats = {"valid": 0, "invalid": 0}
    valid_roles = {"system", "user", "assistant"}
    
    print(f"--- Validating Tinker Format: {file_path} ---")

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f, 1):
                line = line.strip()
                if not line: continue
                
                try:
                    data = json.loads(line)
                    
                    # 1. Check top-level "messages" key
                    if "messages" not in data or not isinstance(data["messages"], list):
                        print(f"⚠️ Line {i}: Must start with '{{\"messages\": ['")
                        stats["invalid"] += 1
                        continue

                    # 2. Validate internal message structure
                    messages = data["messages"]
                    is_row_valid = True
                    
                    if len(messages) == 0:
                        print(f"⚠️ Line {i}: 'messages' list is empty.")
                        is_row_valid = False

                    for idx, msg in enumerate(messages):
                        # Check for role and content keys
                        if not all(k in msg for k in ("role", "content")):
                            print(f"⚠️ Line {i}, Message {idx}: Missing 'role' or 'content'.")
                            is_row_valid = False
                            break
                        
                        # Check for valid roles (optional but recommended)
                        if msg["role"] not in valid_roles:
                            print(f"⚠️ Line {i}, Message {idx}: Invalid role '{msg['role']}'.")
                            is_row_valid = False
                            break

                    if is_row_valid:
                        stats["valid"] += 1
                    else:
                        stats["invalid"] += 1
                        
                except json.JSONDecodeError as e:
                    print(f"❌ Line {i}: Syntax Error - {e}")
                    stats["invalid"] += 1
    except Exception as e:
        print(f"❌ Fatal error reading file: {e}")
        return

    print("\n--- Summary ---")
    print(f"✅ Perfectly Formatted: {stats['valid']}")
    print(f"❌ Failed Validation:  {stats['invalid']}")

    if stats["invalid"] == 0 and stats["valid"] > 0:
        print("\n🚀 Format looks perfect for Tinker SFT!")
    else:
        print(f"\n🛠️ Please resolve the {stats['invalid']} issues found.")

def main():
    """
    Main entry point for the validation utility. 
    Handles command-line argument parsing.
    """
    # Determine the target file from arguments or use the default
    target = sys.argv[1] if len(sys.argv) > 1 else "refined_dataset.jsonl"
    
    try:
        validate_tinker_jsonl(target)
    except KeyboardInterrupt:
        print("\nValidation interrupted by user.")
    except Exception as e:
        print(f"An unexpected runtime error occurred: {e}")

if __name__ == "__main__":
    main()
