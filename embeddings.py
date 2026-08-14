"""
embeddings.py
-------------
Handles text extraction from PDFs, chunking, embedding generation
using Sentence Transformers, and storage in ChromaDB.
"""

import os
import fitz  # PyMuPDF
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Tuple, Any
from document_processor import process_document



# ── Constants ────────────────────────────────────────────────────────────────
VECTOR_DB_PATH = os.path.join(os.path.dirname(__file__), "vector_db")
COLLECTION_NAME = "medical_reports"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
CHUNK_SIZE = 500        # characters per chunk
CHUNK_OVERLAP = 100     # overlap between consecutive chunks


# ── Singleton helpers ─────────────────────────────────────────────────────────

_embed_model: SentenceTransformer | None = None
_chroma_client: Any = None


def get_embed_model() -> SentenceTransformer:
    """Lazy-load and cache the Sentence Transformer model."""
    global _embed_model
    if _embed_model is None:
        print("[embeddings] Loading Sentence Transformer model…")
        _embed_model = SentenceTransformer(EMBED_MODEL_NAME)
    return _embed_model


def get_chroma_client() -> Any:
    """Lazy-load and cache the ChromaDB persistent client."""
    global _chroma_client
    if _chroma_client is None:
        os.makedirs(VECTOR_DB_PATH, exist_ok=True)
        _chroma_client = chromadb.PersistentClient(path=VECTOR_DB_PATH)
    return _chroma_client


def get_collection():
    """Return (or create) the ChromaDB collection for medical reports."""
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


# ── PDF processing ────────────────────────────────────────────────────────────

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract all plain text from a PDF file using PyMuPDF.

    Args:
        pdf_path: Absolute path to the PDF file.

    Returns:
        Concatenated text from every page.
    """
    doc = fitz.open(pdf_path)
    pages_text = []
    for page in doc:
        pages_text.append(page.get_text("text"))
    doc.close()
    return "\n".join(pages_text)


def split_into_chunks(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """
    Split a long string into overlapping fixed-size character chunks.

    Args:
        text:       The source text to split.
        chunk_size: Maximum characters per chunk.
        overlap:    Number of characters shared between consecutive chunks.

    Returns:
        List of text chunk strings.
    """
    chunks = []
    start = 0
    text = text.strip()
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return [c for c in chunks if c.strip()]  # drop empty chunks


# ── Embedding & storage ───────────────────────────────────────────────────────

def embed_and_store(pdf_path: str, doc_id: str, processed_result: dict = None, patient_id: int = None, user_id: int = None) -> int:
    """
    Extract text from a PDF or image, chunk it page-by-page, embed each chunk,
    and persist to ChromaDB. Returns the number of chunks stored.

    Args:
        pdf_path: Path to the uploaded PDF or image file.
        doc_id:   A unique identifier (e.g. filename without extension).
        processed_result: Optional pre-extracted document data dict.
        patient_id: Optional database ID of the Patient who owns this document.
        user_id: Optional database ID of the User who uploaded this document.

    Returns:
        Number of chunks successfully embedded.
    """
    # 1. Extract text and page metadata using document_processor if not pre-processed
    if processed_result is None:
        result = process_document(pdf_path, os.path.basename(pdf_path))
    else:
        result = processed_result
        
    pages = result["pages"]

    chunks = []
    metadatas = []
    chunk_overall_idx = 0

    # Chunk page-by-page to preserve page number context
    for page_data in pages:
        page_num = page_data["page"]
        page_text = page_data["text"]

        page_chunks = split_into_chunks(page_text)
        for p_chunk in page_chunks:
            chunks.append(p_chunk)
            meta = {
                "source": doc_id,
                "page": page_num,
                "chunk_index": chunk_overall_idx
            }
            if patient_id is not None:
                meta["patient_id"] = patient_id
            if user_id is not None:
                meta["user_id"] = user_id
            metadatas.append(meta)
            chunk_overall_idx += 1

    if not chunks:
        raise ValueError("No extractable text found in the document.")

    # 2. Generate embeddings
    model = get_embed_model()
    embeddings = model.encode(chunks, show_progress_bar=False).tolist()

    # 3. Prepare IDs
    ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]

    # 4. Upsert into ChromaDB (idempotent on re-upload)
    collection = get_collection()
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas,
    )

    print(f"[embeddings] Stored {len(chunks)} chunks for document '{doc_id}'.")
    return len(chunks)


def retrieve_relevant_chunks(query: str, n_results: int = 5, patient_id: int = None) -> List[Tuple[str, str]]:
    """
    Embed a query and retrieve the top-N most similar chunks from ChromaDB.
    Constructs source strings with page numbers where available.
    Filters by patient_id if provided to enforce data isolation.

    Args:
        query:     The user's natural-language question.
        n_results: How many chunks to retrieve.
        patient_id: Optional ID of the patient to filter records for.

    Returns:
        List of (chunk_text, formatted_source_string) tuples.
    """
    model = get_embed_model()
    query_embedding = model.encode([query], show_progress_bar=False).tolist()

    collection = get_collection()

    # Guard: if collection is empty, return nothing
    if collection.count() == 0:
        return []

    # Enforce data protection by applying patient_id filter in database query
    where_filter = {}
    if patient_id is not None:
        where_filter["patient_id"] = patient_id

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(n_results, collection.count()),
        where=where_filter if where_filter else None,
        include=["documents", "metadatas"],
    )

    chunks = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        source = meta.get("source", "unknown")
        page = meta.get("page")
        if page is not None:
            source = f"{source} (Page {page})"
        chunks.append((doc, source))
    return chunks


