
from langchain_core.tools import tool

from app.rag.retriever import retrieve_context
from app.services.rag_service import generate_rag_response

@tool
def search_travel_knowledge(
    question: str,
    top_k: int = 4
) -> dict:

    """Search the FAISS travel knowledge base for
    destination information, accommodation,
    transportation and travel tips."""

    return retrieve_context(
        query=question,
        top_k=top_k
    )

@tool
def get_travel_advice(
    question: str,
    top_k: int = 4
) -> dict:

    """Generate travel advice using retrieved knowledge
    and Gemini. Does not provide live prices or
    confirmed booking availability."""

    return generate_rag_response(
        question=question,
        top_k=top_k
    )