"""
rag.py
------
RAG (Retrieval-Augmented Generation) pipeline.
Retrieves relevant chunks from ChromaDB and sends them as context
to the Google Gemini API to answer healthcare-related questions.
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai
from embeddings import retrieve_relevant_chunks
from document_processor import get_gemini_model_name

load_dotenv()

# ── Gemini setup ──────────────────────────────────────────────────────────────

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = get_gemini_model_name()

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)



def _build_prompt(question: str, context_chunks: list) -> str:
    """
    Construct a prompt that injects retrieved context before the question.

    Args:
        question:       The user's question.
        context_chunks: List of (text, source) tuples from ChromaDB.

    Returns:
        Fully formatted prompt string.
    """
    if context_chunks:
        context_block = "\n\n---\n\n".join(
            f"[Source: {src}]\n{chunk}" for chunk, src in context_chunks
        )
        return (
            "You are a knowledgeable and empathetic healthcare assistant. "
            "Use ONLY the medical report excerpts below to answer the patient's question. "
            "If the answer is not found in the excerpts, say so clearly rather than guessing.\n\n"
            "=== MEDICAL REPORT EXCERPTS ===\n"
            f"{context_block}\n\n"
            "=== PATIENT QUESTION ===\n"
            f"{question}\n\n"
            "=== YOUR ANSWER ===\n"
            "Provide a clear, concise, and medically accurate answer based on the excerpts above."
        )
    else:
        # No documents uploaded yet — answer from general knowledge
        return (
            "You are a knowledgeable and empathetic healthcare assistant. "
            "No medical report has been uploaded yet, so answer from general medical knowledge. "
            "Always remind the user to consult a qualified physician for personal medical advice.\n\n"
            f"Question: {question}\n\nAnswer:"
        )


def answer_question(question: str) -> dict:
    """
    Full RAG pipeline: retrieve → augment → generate.

    Args:
        question: The user's natural-language health question.

    Returns:
        dict with keys:
            - answer (str): Gemini's generated response.
            - sources (list[str]): Document IDs of retrieved chunks.
            - chunks_used (int): How many context chunks were retrieved.
    """
    # 1. Retrieve relevant chunks
    context_chunks = retrieve_relevant_chunks(question, n_results=5)

    # 2. Build the augmented prompt
    prompt = _build_prompt(question, context_chunks)

    # 3. Call model (Gemini or Local LLM)
    if GEMINI_API_KEY:
        try:
            model = genai.GenerativeModel(GEMINI_MODEL)
            response = model.generate_content(prompt)
            answer_text = response.text.strip()
        except Exception as exc:
            answer_text = f"Error calling Gemini API: {exc}"
    else:
        from app.ai.local_llm import local_llm_generate
        answer_text = local_llm_generate(prompt)

    # 4. Deduplicate source names
    sources = list({src for _, src in context_chunks})

    return {
        "answer": answer_text,
        "sources": sources,
        "chunks_used": len(context_chunks),
    }
