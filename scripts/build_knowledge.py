#!/usr/bin/env python3
"""Build the BM25 knowledge index from source documents."""

import json
import re
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import config

# Optional PDF support
try:
    from pypdf import PdfReader
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False


def tokenize(text: str) -> list[str]:
    """Simple tokenization: lowercase, split on non-alphanumeric."""
    return re.findall(r'\b\w+\b', text.lower())


def chunk_text(text: str, chunk_size: int = 200, overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks of approximately chunk_size words."""
    words = text.split()
    chunks = []
    
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = ' '.join(words[start:end])
        if chunk.strip():
            chunks.append(chunk)
        start += chunk_size - overlap
        
    return chunks


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extract all text from a PDF file."""
    if not PDF_SUPPORT:
        print(f"    Skipping PDF (pypdf not installed): {pdf_path.name}")
        return ""
    
    try:
        reader = PdfReader(str(pdf_path))
        text_parts = []
        total_pages = len(reader.pages)
        
        for i, page in enumerate(reader.pages):
            if i % 50 == 0:
                print(f"    Extracting page {i+1}/{total_pages}...")
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        return "\n".join(text_parts)
    except Exception as e:
        print(f"    Error extracting PDF: {e}")
        return ""


def build_index():
    """Build the BM25 index from knowledge source files."""
    source_dir = config.KNOWLEDGE_SOURCE_DIR
    output_path = config.KNOWLEDGE_INDEX_PATH
    
    if not source_dir.exists():
        print(f"Error: Knowledge source directory not found: {source_dir}")
        print("Create it and add .txt, .md, or .pdf files.")
        return False
    
    # Find all supported files
    txt_files = list(source_dir.glob("*.txt")) + list(source_dir.glob("*.md"))
    pdf_files = list(source_dir.glob("*.pdf"))
    
    if not txt_files and not pdf_files:
        print(f"No .txt, .md, or .pdf files found in {source_dir}")
        return False
    
    print(f"Found {len(txt_files)} text files, {len(pdf_files)} PDF files")
    
    # Process files into chunks
    chunks = []
    tokenized_chunks = []
    doc_freqs: dict[str, int] = {}
    chunk_id = 0
    
    # Process text files
    for file_path in txt_files:
        print(f"  Processing: {file_path.name}")
        
        try:
            text = file_path.read_text(encoding="utf-8")
        except Exception as e:
            print(f"    Error reading file: {e}")
            continue
            
        file_chunks = chunk_text(text)
        
        for chunk_text_content in file_chunks:
            tokens = tokenize(chunk_text_content)
            
            unique_tokens = set(tokens)
            for token in unique_tokens:
                doc_freqs[token] = doc_freqs.get(token, 0) + 1
            
            chunks.append({
                "text": chunk_text_content,
                "source": file_path.name,
                "chunk_id": chunk_id
            })
            tokenized_chunks.append(tokens)
            chunk_id += 1
    
    # Process PDF files
    for pdf_path in pdf_files:
        print(f"  Processing PDF: {pdf_path.name}")
        
        text = extract_text_from_pdf(pdf_path)
        if not text:
            continue
        
        file_chunks = chunk_text(text)
        print(f"    Generated {len(file_chunks)} chunks from PDF")
        
        for chunk_text_content in file_chunks:
            tokens = tokenize(chunk_text_content)
            
            unique_tokens = set(tokens)
            for token in unique_tokens:
                doc_freqs[token] = doc_freqs.get(token, 0) + 1
            
            chunks.append({
                "text": chunk_text_content,
                "source": pdf_path.name,
                "chunk_id": chunk_id
            })
            tokenized_chunks.append(tokens)
            chunk_id += 1
    
    if not chunks:
        print("No chunks generated from source files")
        return False
    
    # Calculate average document length
    total_tokens = sum(len(tc) for tc in tokenized_chunks)
    avg_doc_len = total_tokens / len(tokenized_chunks)
    
    # Save index
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    index_data = {
        "chunks": chunks,
        "tokenized_chunks": tokenized_chunks,
        "doc_freqs": doc_freqs,
        "avg_doc_len": avg_doc_len
    }
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(index_data, f, indent=2)
    
    print(f"\nIndex built successfully!")
    print(f"  Chunks: {len(chunks)}")
    print(f"  Unique terms: {len(doc_freqs)}")
    print(f"  Avg chunk size: {avg_doc_len:.1f} tokens")
    print(f"  Saved to: {output_path}")
    
    return True


if __name__ == "__main__":
    success = build_index()
    sys.exit(0 if success else 1)

