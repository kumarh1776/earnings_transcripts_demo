"""
Detect new PDF files in Research Transcripts/ folder.
Process them and send email digests.

Usage:
    python watcher.py                    # Process all new files
    python watcher.py --file FILE.pdf    # Process specific file
    python watcher.py --files FILE1.pdf FILE2.pdf  # Process multiple files
"""

import os
import json
import argparse
from pathlib import Path
from openai import OpenAI
try:
    from ingest import extract_text_from_pdf, extract_company_quarter
    from prompts import SINGLE_TRANSCRIPT_SUMMARY_PROMPT
    from emailer import send_email
except ImportError:
    from transcript_insights.ingest import extract_text_from_pdf, extract_company_quarter
    from transcript_insights.prompts import SINGLE_TRANSCRIPT_SUMMARY_PROMPT
    from transcript_insights.emailer import send_email
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

client = OpenAI()

# Get project root (parent of transcript_insights folder)
PROJECT_ROOT = Path(__file__).parent.parent
TRANSCRIPTS_FOLDER = PROJECT_ROOT / "Research Transcripts"
DATA_DIR = Path(__file__).parent / "data"
PROCESSED_FILES_JSON = DATA_DIR / "processed_files.json"


def load_processed_files() -> dict:
    """Load list of processed files."""
    if PROCESSED_FILES_JSON.exists():
        with open(PROCESSED_FILES_JSON, 'r') as f:
            return json.load(f)
    return {}


def save_processed_file(filename: str, mtime: float):
    """Mark a file as processed."""
    processed = load_processed_files()
    processed[filename] = {
        "mtime": mtime,
        "processed_at": str(Path().absolute())
    }
    with open(PROCESSED_FILES_JSON, 'w') as f:
        json.dump(processed, f, indent=2)


def is_file_processed(filename: str, current_mtime: float) -> bool:
    """Check if file has been processed."""
    processed = load_processed_files()
    if filename not in processed:
        return False
    
    # Check if modification time matches
    stored_mtime = processed[filename].get('mtime')
    return stored_mtime == current_mtime


def generate_transcript_summary(text: str, company: str, quarter: str) -> str:
    """Generate summary for a single transcript."""
    prompt = SINGLE_TRANSCRIPT_SUMMARY_PROMPT.format(
        company=company,
        quarter=quarter,
        transcript=text
    )
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an equity research analyst assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )
    
    return response.choices[0].message.content


def format_email_body(filename: str, company: str, quarter: str, summary: str) -> str:
    """Format email body for transcript digest."""
    body = f"""New Earnings Transcript Added – {company} {quarter}

Company: {company}
Quarter: {quarter}
File: {filename}

{summary}

---
Generated automatically by Earnings Transcript Insights
"""
    return body


def process_file(pdf_path: Path, force: bool = False) -> bool:
    """Process a single PDF file and send email digest.
    
    Args:
        pdf_path: Path to PDF file
        force: If True, process even if already processed
    
    Returns:
        True if processed successfully, False otherwise
    """
    filename = pdf_path.name
    mtime = pdf_path.stat().st_mtime
    
    # Check if already processed (unless forced)
    if not force and is_file_processed(filename, mtime):
        print(f"Skipping {filename} (already processed). Use --force to reprocess.")
        return False
    
    print(f"\nProcessing {filename}...")
    
    # Extract text
    text = extract_text_from_pdf(pdf_path)
    
    if not text:
        print(f"Warning: No text extracted from {filename}")
        return False
    
    # Extract company and quarter
    company, quarter = extract_company_quarter(filename)
    
    # Generate summary
    print("Generating summary...")
    summary = generate_transcript_summary(text, company, quarter)
    
    # Format email
    subject = f"New Earnings Transcript Added – {company} {quarter}"
    body = format_email_body(filename, company, quarter, summary)
    
    # Send email
    print("Sending email digest...")
    send_email(subject, body)
    
    # Mark as processed
    save_processed_file(filename, mtime)
    
    print(f"✓ Processed and emailed {filename}")
    return True


def check_and_process_new_files(files: list = None, force: bool = False):
    """Check for new PDF files and process them.
    
    Args:
        files: Optional list of specific filenames to process
        force: If True, process even if already processed
    """
    transcripts_folder = Path(TRANSCRIPTS_FOLDER)
    
    if not transcripts_folder.exists():
        print(f"Error: {TRANSCRIPTS_FOLDER} folder not found.")
        return
    
    if files:
        # Process specific files
        pdf_files = []
        for filename in files:
            pdf_path = transcripts_folder / filename
            if not pdf_path.exists():
                print(f"Warning: {filename} not found in {TRANSCRIPTS_FOLDER}/")
                continue
            pdf_files.append(pdf_path)
        
        if not pdf_files:
            print("No valid files found.")
            return
        
        print(f"Processing {len(pdf_files)} specified file(s)...")
        processed_count = 0
        
        for pdf_path in pdf_files:
            if process_file(pdf_path, force=force):
                processed_count += 1
        
        print(f"\n✓ Processed {processed_count} file(s)")
    else:
        # Process all new files (original behavior)
        pdf_files = list(transcripts_folder.glob("*.pdf"))
        
        if not pdf_files:
            print(f"No PDF files found in {TRANSCRIPTS_FOLDER}/")
            return
        
        new_files = []
        
        for pdf_path in pdf_files:
            filename = pdf_path.name
            mtime = pdf_path.stat().st_mtime
            
            if not is_file_processed(filename, mtime) or force:
                new_files.append(pdf_path)
        
        if not new_files:
            print("No new files detected.")
            return
        
        print(f"Found {len(new_files)} new file(s). Processing...")
        processed_count = 0
        
        for pdf_path in new_files:
            if process_file(pdf_path, force=force):
                processed_count += 1
        
        print(f"\n✓ Processed {processed_count} file(s)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Process earnings transcripts and send email digests"
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Process a specific file (e.g., --file NVDA_Q3_2025.pdf)"
    )
    parser.add_argument(
        "--files",
        nargs="+",
        help="Process multiple specific files (e.g., --files FILE1.pdf FILE2.pdf)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Process files even if already processed"
    )
    
    args = parser.parse_args()
    
    files_to_process = None
    if args.file:
        files_to_process = [args.file]
    elif args.files:
        files_to_process = args.files
    
    check_and_process_new_files(files=files_to_process, force=args.force)
