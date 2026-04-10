import os
import json
import re
import argparse
import fitz  # PyMuPDF

"""
METADATA DOCUMENTATION
----------------------
Script Name: pdf2sft.py
Description: A utility to extract, clean, and chunk text from PDF files into 
             a JSONL format suitable for SFT (Supervised Fine-Tuning).
Organization: Sycamore Informatics
Version: 1.1.0
Dependencies: PyMuPDF (fitz)

USAGE GUIDELINES
----------------
1. Ensure PyMuPDF is installed: pip install pymupdf
2. Run from the command line:
   python pdf2sft.py --input "/path/to/pdfs" --output "dataset.jsonl"
3. The --input flag should point to a directory containing your .pdf files.
4. The --output flag is optional (defaults to refined_dataset.jsonl).
"""

def clean_content(text):
    """
    Removes common PDF noise: multiple newlines, weird symbols, and URLs.
    
    Args:
        text (str): The raw extracted text from the PDF.
    Returns:
        str: A sanitized, single-line string.
    """
    # Replace multiple whitespace/newlines with a single space
    text = re.sub(r'\s+', ' ', text)
    # Remove control characters
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\xff]', '', text)
    # Optional: Remove URLs if they clutter your training data
    text = re.sub(r'http\S+', '', text)
    return text.strip()

def extract_clean_text(file_path, margin_pct=0.1):
    """
    Extracts text while ignoring headers and footers based on page height.
    
    Args:
        file_path (str): Path to the PDF file.
        margin_pct (float): The percentage of the top/bottom page to ignore.
    Returns:
        str: Combined text blocks from the PDF.
    """
    text_blocks = []
    try:
        doc = fitz.open(file_path)
        for page in doc:
            page_height = page.rect.height
            # Define header/footer boundaries (e.g., top 10% and bottom 10%)
            header_limit = page_height * margin_pct
            footer_limit = page_height * (1 - margin_pct)
            
            blocks = page.get_text("blocks")
            # Sort blocks by vertical position (y0) then horizontal (x0)
            blocks.sort(key=lambda b: (b[1], b[0]))
            
            for b in blocks:
                # b[1] is the y0 coordinate (top of the block)
                if header_limit < b[1] < footer_limit:
                    text_blocks.append(b[4]) # b[4] is the actual text
        doc.close()
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
    
    return " ".join(text_blocks)

def create_overlapping_chunks(text, chunk_size=1000, overlap=200):
    """
    Splits text into overlapping segments to preserve context.
    
    Args:
        text (str): The full cleaned text.
        chunk_size (int): Character length of each chunk.
        overlap (int): Character overlap between consecutive chunks.
    Returns:
        list: A list of text strings (chunks).
    """
    chunks = []
    step = chunk_size - overlap
    for i in range(0, len(text), step):
        chunk = text[i:i + chunk_size]
        if len(chunk) > 100: # Avoid saving tiny fragments at the end
            chunks.append(chunk)
    return chunks

def process_folder_to_jsonl(root_folder, output_file):
    """
    Walks through a directory, processes all PDFs, and writes results to JSONL.
    
    Args:
        root_folder (str): Directory containing PDF files.
        output_file (str): Path to the resulting .jsonl file.
    """
    count = 0
    with open(output_file, 'w', encoding='utf-8') as f:
        for dirpath, _, filenames in os.walk(root_folder):
            for filename in filenames:
                if filename.lower().endswith(".pdf"):
                    path = os.path.join(dirpath, filename)
                    print(f"Processing: {filename}")
                    raw_text = extract_clean_text(path)
                    cleaned_text = clean_content(raw_text)
                    
                    chunks = create_overlapping_chunks(cleaned_text)
                    
                    for chunk in chunks:
                        payload = {
                            "messages": [
                                {"role": "user", "content": f"Summarize this segment from {filename}:"},
                                {"role": "assistant", "content": chunk}
                            ]
                        }
                        f.write(json.dumps(payload) + '\n')
                    count += 1
    return count

def main():
    """
    Main entry point for the script using command-line arguments.
    """
    parser = argparse.ArgumentParser(description="Convert a folder of PDFs into a JSONL dataset for SFT.")
    parser.add_argument("--input", required=True, help="Path to the directory containing PDFs.")
    parser.add_argument("--output", default="refined_dataset.jsonl", help="Name of the output JSONL file.")
    
    args = parser.parse_args()

    if not os.path.isdir(args.input):
        print(f"Error: The input path '{args.input}' is not a valid directory.")
        return

    try:
        files_processed = process_folder_to_jsonl(args.input, args.output)
        print(f"--- Process Complete ---")
        print(f"Files Processed: {files_processed}")
        print(f"Output saved to: {args.output}")
    except KeyboardInterrupt:
        print("\nProcess interrupted by user.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
