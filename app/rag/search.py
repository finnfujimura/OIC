"""BM25-based knowledge search for RAG."""

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from app import config
from app.util.log import debug, info, warn


@dataclass
class Chunk:
    """A chunk of text from the knowledge base."""
    text: str
    source: str
    chunk_id: int


class KnowledgeBase:
    """BM25-based knowledge base for retrieval."""
    
    def __init__(self):
        self.chunks: list[Chunk] = []
        self.tokenized_chunks: list[list[str]] = []
        self.doc_freqs: dict[str, int] = {}
        self.avg_doc_len: float = 0.0
        self.loaded: bool = False
        
    def load(self, index_path: Optional[Path] = None) -> bool:
        """Load the pre-built index from disk."""
        path = index_path or config.KNOWLEDGE_INDEX_PATH
        
        if not path.exists():
            warn("Knowledge index not found", path=str(path))
            return False
            
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            self.chunks = [
                Chunk(text=c["text"], source=c["source"], chunk_id=c["chunk_id"])
                for c in data["chunks"]
            ]
            self.tokenized_chunks = data["tokenized_chunks"]
            self.doc_freqs = data["doc_freqs"]
            self.avg_doc_len = data["avg_doc_len"]
            self.loaded = True
            
            info("Knowledge base loaded", chunks=len(self.chunks))
            return True
            
        except Exception as e:
            warn("Failed to load knowledge base", error=str(e))
            return False
    
    def _tokenize(self, text: str) -> list[str]:
        """Simple tokenization: lowercase, split on non-alphanumeric."""
        return re.findall(r'\b\w+\b', text.lower())
    
    def _bm25_score(self, query_tokens: list[str], doc_tokens: list[str]) -> float:
        """Calculate BM25 score for a document given a query."""
        k1 = 1.5
        b = 0.75
        
        score = 0.0
        doc_len = len(doc_tokens)
        n_docs = len(self.chunks)
        
        # Count term frequencies in this document
        doc_term_freqs: dict[str, int] = {}
        for token in doc_tokens:
            doc_term_freqs[token] = doc_term_freqs.get(token, 0) + 1
        
        for token in query_tokens:
            if token not in doc_term_freqs:
                continue
                
            tf = doc_term_freqs[token]
            df = self.doc_freqs.get(token, 0)
            
            if df == 0:
                continue
                
            # IDF component
            idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1)
            
            # TF component with length normalization
            tf_norm = (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * doc_len / self.avg_doc_len))
            
            score += idf * tf_norm
            
        return score
    
    def search(self, query: str, top_k: int = 3) -> list[Chunk]:
        """Search for relevant chunks using BM25."""
        if not self.loaded:
            return []
            
        query_tokens = self._tokenize(query)
        
        if not query_tokens:
            return []
        
        # Score all documents
        scores = []
        for i, doc_tokens in enumerate(self.tokenized_chunks):
            score = self._bm25_score(query_tokens, doc_tokens)
            if score > 0:
                scores.append((score, i))
        
        # Sort by score descending
        scores.sort(reverse=True)
        
        # Return top k chunks
        results = []
        for score, idx in scores[:top_k]:
            results.append(self.chunks[idx])
            debug("RAG match", score=f"{score:.2f}", source=self.chunks[idx].source)
            
        return results


# Global knowledge base instance
_kb: Optional[KnowledgeBase] = None


def get_knowledge_base() -> KnowledgeBase:
    """Get or initialize the global knowledge base."""
    global _kb
    if _kb is None:
        _kb = KnowledgeBase()
        _kb.load()
    return _kb


def retrieve(query: str, top_k: Optional[int] = None) -> list[str]:
    """
    Retrieve relevant context for a query.
    
    Returns a list of text chunks relevant to the query.
    """
    kb = get_knowledge_base()
    k = top_k or config.RAG_TOP_K
    
    chunks = kb.search(query, top_k=k)
    
    return [chunk.text for chunk in chunks]
