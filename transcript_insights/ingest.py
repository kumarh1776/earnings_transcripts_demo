"""
Ingest PDF transcripts from Research Transcripts/ folder.
Extracts text, chunks it, creates embeddings, and stores in vector database.
"""

import os
import json
import numpy as np
from pathlib import Path
from typing import List, Dict
import pypdf
from openai import OpenAI
import tiktoken
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI()

# Initialize tokenizer for chunking
encoding = tiktoken.get_encoding("cl100k_base")

# Get project root (parent of transcript_insights folder)
PROJECT_ROOT = Path(__file__).parent.parent
TRANSCRIPTS_FOLDER = PROJECT_ROOT / "Research Transcripts"
DATA_DIR = Path(__file__).parent / "data"
RAW_TEXT_DIR = DATA_DIR / "raw_text"
VECTOR_STORE_DIR = DATA_DIR / "vector_store"

# Create directories
DATA_DIR.mkdir(parents=True, exist_ok=True)
RAW_TEXT_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)

# Vector store files (pure numpy/json)
EMBEDDINGS_FILE = VECTOR_STORE_DIR / "embeddings.npy"
METADATA_FILE = VECTOR_STORE_DIR / "metadata.json"

CHUNK_SIZE = 1000  # tokens
CHUNK_OVERLAP = 200  # tokens
EMBEDDING_DIM = 1536  # text-embedding-3-small dimension


def load_vector_store():
    """Load embeddings and metadata."""
    if EMBEDDINGS_FILE.exists() and METADATA_FILE.exists():
        embeddings = np.load(str(EMBEDDINGS_FILE))
        with open(METADATA_FILE, 'r') as f:
            metadata = json.load(f)
        return embeddings, metadata
    else:
        # Create new store
        embeddings = np.empty((0, EMBEDDING_DIM), dtype=np.float32)
        metadata = {"documents": [], "metadatas": []}
        return embeddings, metadata


def save_vector_store(embeddings, metadata):
    """Save embeddings and metadata."""
    np.save(str(EMBEDDINGS_FILE), embeddings)
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extract text from a PDF file."""
    try:
        with open(pdf_path, 'rb') as file:
            reader = pypdf.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        print(f"Error extracting text from {pdf_path}: {e}")
        return ""


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """Split text into chunks based on token count."""
    tokens = encoding.encode(text)
    chunks = []
    
    for i in range(0, len(tokens), chunk_size - overlap):
        chunk_tokens = tokens[i:i + chunk_size]
        chunk_text = encoding.decode(chunk_tokens)
        chunks.append(chunk_text)
        
        if i + chunk_size >= len(tokens):
            break
    
    return chunks


def get_embedding(text: str) -> List[float]:
    """Get embedding for text using OpenAI."""
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding


def extract_company_quarter(filename: str) -> tuple:
    """Extract company and quarter from filename (heuristic)."""
    # Remove extension
    name = Path(filename).stem
    
    # Try to extract company ticker (usually first part before underscore or dash)
    parts = name.replace('_', '-').split('-')
    company = parts[0].upper() if parts else "Unknown"
    
    # Try to find quarter/year pattern
    quarter = "Unknown"
    for part in parts:
        if 'Q' in part.upper() or any(char.isdigit() for char in part):
            quarter = part.upper()
            break
    
    return company, quarter


def ingest_transcripts():
    """Main ingestion function."""
    transcripts_folder = Path(TRANSCRIPTS_FOLDER)
    
    if not transcripts_folder.exists():
        print(f"Error: {TRANSCRIPTS_FOLDER} folder not found.")
        print(f"Please create it and add PDF transcripts.")
        return
    
    pdf_files = list(transcripts_folder.glob("*.pdf"))
    
    if not pdf_files:
        print(f"No PDF files found in {TRANSCRIPTS_FOLDER}/")
        return
    
    print(f"Found {len(pdf_files)} PDF file(s). Processing...")
    
    # Load vector store
    embeddings, store_metadata = load_vector_store()
    
    # Load file metadata
    file_metadata_file = DATA_DIR / "transcript_metadata.json"
    file_metadata = {}
    
    if file_metadata_file.exists():
        with open(file_metadata_file, 'r') as f:
            file_metadata = json.load(f)
    
    processed_count = 0
    error_count = 0
    
    for pdf_path in pdf_files:
        filename = pdf_path.name
        
        # Skip if already processed (check by filename hash or modification time)
        file_key = str(pdf_path)
        if file_key in file_metadata:
            existing_mtime = file_metadata[file_key].get('mtime')
            current_mtime = pdf_path.stat().st_mtime
            if existing_mtime == current_mtime:
                print(f"Skipping {filename} (already processed)")
                continue
        
        print(f"Processing {filename}...")
        
        # Extract text
        text = extract_text_from_pdf(pdf_path)
        
        if not text:
            print(f"Warning: No text extracted from {filename}")
            error_count += 1
            continue
        
        # Save raw text
        raw_text_path = RAW_TEXT_DIR / f"{pdf_path.stem}.txt"
        with open(raw_text_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        # Extract company and quarter
        company, quarter = extract_company_quarter(filename)
        
        # Chunk text
        chunks = chunk_text(text)
        print(f"  Created {len(chunks)} chunks")
        
        # Create embeddings and store
        embeddings_list = []
        metadatas_list = []
        documents_list = []
        
        for i, chunk in enumerate(chunks):
            embedding = get_embedding(chunk)
            chunk_id = f"{pdf_path.stem}_{i}"
            
            embeddings_list.append(embedding)
            metadatas_list.append({
                "filename": filename,
                "company": company,
                "quarter": quarter,
                "chunk_index": i
            })
            documents_list.append(chunk)
        
        # Add to embeddings array
        new_embeddings = np.array(embeddings_list, dtype=np.float32)
        embeddings = np.vstack([embeddings, new_embeddings]) if embeddings.size > 0 else new_embeddings
        
        # Add to metadata
        store_metadata["documents"].extend(documents_list)
        store_metadata["metadatas"].extend(metadatas_list)
        
        # Update file metadata
        file_metadata[file_key] = {
            "filename": filename,
            "company": company,
            "quarter": quarter,
            "chunks": len(chunks),
            "mtime": pdf_path.stat().st_mtime
        }
        
        processed_count += 1
        print(f"  ✓ Processed {filename} ({company}, {quarter})")
    
    # Save everything
    save_vector_store(embeddings, store_metadata)
    
    with open(file_metadata_file, 'w') as f:
        json.dump(file_metadata, f, indent=2)
    
    print(f"\n✓ Ingestion complete!")
    print(f"  Processed: {processed_count} files")
    if error_count > 0:
        print(f"  Errors: {error_count} files")
    
    # Print collection stats
    count = len(store_metadata["documents"])
    print(f"  Total chunks in vector store: {count}")


if __name__ == "__main__":
    ingest_transcripts()
