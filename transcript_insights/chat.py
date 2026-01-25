"""
Interactive Q&A chatbot over transcripts.
"""

import sys
import numpy as np
from pathlib import Path
from openai import OpenAI
try:
    from prompts import QA_PROMPT
except ImportError:
    from transcript_insights.prompts import QA_PROMPT
import json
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


def cosine_similarity(a, b):
    """Compute cosine similarity between two vectors."""
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


def search_transcripts(query: str, top_k: int = 5) -> str:
    """Search transcripts using semantic search with cosine similarity."""
    embeddings, store_metadata = load_vector_store()
    
    if embeddings is None or store_metadata is None:
        return "No relevant transcripts found."
    
    if len(store_metadata.get('documents', [])) == 0:
        return "No relevant transcripts found."
    
    # Get query embedding
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    )
    query_embedding = np.array(response.data[0].embedding, dtype=np.float32)
    
    # Compute cosine similarities
    similarities = np.dot(embeddings, query_embedding) / (
        np.linalg.norm(embeddings, axis=1) * np.linalg.norm(query_embedding)
    )
    
    # Get top k indices
    k = min(top_k, len(similarities))
    top_indices = np.argsort(similarities)[::-1][:k]
    
    documents = store_metadata['documents']
    metadatas = store_metadata['metadatas']
    
    # Format context
    context_parts = []
    for idx in top_indices:
        if idx < len(documents) and idx < len(metadatas):
            doc = documents[idx]
            metadata = metadatas[idx]
            filename = metadata.get('filename', 'Unknown')
            company = metadata.get('company', 'Unknown')
            quarter = metadata.get('quarter', 'Unknown')
            
            context_parts.append(
                f"[From {company} {quarter} ({filename})]\n{doc}\n"
            )
    
    if not context_parts:
        return "No relevant transcripts found."
    
    return "\n---\n".join(context_parts)


def answer_question(question: str) -> str:
    """Answer question using RAG."""
    print(f"Searching transcripts for: {question}...")
    context = search_transcripts(question)
    
    if "No relevant transcripts" in context:
        return context
    
    prompt = QA_PROMPT.format(question=question, context=context)
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an equity research analyst assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )
    
    return response.choices[0].message.content


def main():
    """Interactive chat loop."""
    print("=" * 60)
    print("Earnings Transcript Q&A")
    print("=" * 60)
    print()
    print("Ask questions about the transcripts. Type 'quit' or 'exit' to end.")
    print()
    
    # Check if transcripts are loaded
    embeddings, store_metadata = load_vector_store()
    if embeddings is None or store_metadata is None:
        print("Error: No transcripts found. Please run ingest.py first.")
        return
    
    count = len(store_metadata.get('documents', []))
    print(f"Loaded {count} transcript chunks.")
    print()
    
    while True:
        try:
            question = input("Question: ").strip()
            
            if question.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break
            
            if not question:
                continue
            
            print()
            answer = answer_question(question)
            print(f"Answer: {answer}")
            print()
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")
            print()


if __name__ == "__main__":
    main()
