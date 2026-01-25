"""
Generate quarterly insight summaries across all transcripts.
Outputs email-ready summaries.
"""

import json
from pathlib import Path
from openai import OpenAI
try:
    from prompts import SUMMARIZATION_PROMPT
except ImportError:
    from transcript_insights.prompts import SUMMARIZATION_PROMPT
import numpy as np
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

client = OpenAI()

DATA_DIR = Path(__file__).parent / "data"
VECTOR_STORE_DIR = DATA_DIR / "vector_store"
EMBEDDINGS_FILE = VECTOR_STORE_DIR / "embeddings.npy"
METADATA_FILE = VECTOR_STORE_DIR / "metadata.json"


def load_vector_store():
    """Load embeddings and metadata."""
    if not EMBEDDINGS_FILE.exists() or not METADATA_FILE.exists():
        return None, None
    
    embeddings = np.load(str(EMBEDDINGS_FILE))
    with open(METADATA_FILE, 'r') as f:
        metadata = json.load(f)
    return embeddings, metadata


def get_all_transcripts(max_chunks_per_file: int = 10, max_total_chars: int = 150000) -> str:
    """Retrieve all transcript chunks and format for summarization.
    
    Limits input size to avoid token limits:
    - max_chunks_per_file: Maximum chunks per transcript file
    - max_total_chars: Maximum total characters across all transcripts
    """
    _, store_metadata = load_vector_store()
    
    if store_metadata is None or not store_metadata.get('documents'):
        return "No transcripts found. Please run ingest.py first."
    
    documents = store_metadata['documents']
    metadatas = store_metadata['metadatas']
    
    # Group by filename
    transcripts_by_file = {}
    for i, doc in enumerate(documents):
        metadata = metadatas[i]
        filename = metadata['filename']
        
        if filename not in transcripts_by_file:
            transcripts_by_file[filename] = {
                "company": metadata.get('company', 'Unknown'),
                "quarter": metadata.get('quarter', 'Unknown'),
                "chunks": []
            }
        
        transcripts_by_file[filename]["chunks"].append(doc)
    
    # Format for prompt with limits
    formatted_transcripts = []
    total_chars = 0
    
    for filename, data in transcripts_by_file.items():
        # Limit chunks per file
        chunks = data["chunks"][:max_chunks_per_file]
        full_text = "\n\n".join(chunks)
        
        # Check total character limit
        transcript_text = f"=== {data['company']} - {data['quarter']} ({filename}) ===\n{full_text}\n\n"
        
        if total_chars + len(transcript_text) > max_total_chars:
            # Truncate this transcript if needed
            remaining = max_total_chars - total_chars
            if remaining > 100:  # Only add if there's meaningful space
                transcript_text = transcript_text[:remaining] + "\n[Truncated...]\n\n"
                formatted_transcripts.append(transcript_text)
            break
        
        formatted_transcripts.append(transcript_text)
        total_chars += len(transcript_text)
    
    result = "\n".join(formatted_transcripts)
    
    if total_chars >= max_total_chars:
        result += f"\n\n[Note: Input truncated to {max_total_chars:,} characters to fit token limits]"
    
    return result


def generate_summary() -> str:
    """Generate quarterly summary using LLM."""
    print("Retrieving all transcripts...")
    transcripts = get_all_transcripts()
    
    if "No transcripts found" in transcripts:
        return transcripts
    
    print("Generating summary with LLM...")
    
    prompt = SUMMARIZATION_PROMPT.format(transcripts=transcripts)
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an equity research analyst assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )
    
    summary = response.choices[0].message.content
    
    return summary


def main():
    """Main function to generate and print summary."""
    print("=" * 60)
    print("Earnings Transcript Summary Generator")
    print("=" * 60)
    print()
    
    summary = generate_summary()
    
    print("\n" + "=" * 60)
    print("QUARTERLY EARNINGS DIGEST")
    print("=" * 60)
    print()
    print(summary)
    print()
    print("=" * 60)
    print("\n✓ Summary generated. Copy the above text into your email.")


if __name__ == "__main__":
    main()
