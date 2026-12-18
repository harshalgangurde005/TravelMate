
import logging

from app.rag.retriever import retrieve_context
from app.services.llm_service import generate_response
from app.prompts.agent_prompts import RAG_PROMPT


logger = logging.getLogger(__name__)


def generate_rag_response(
    question: str,
    top_k: int | None = None
) -> dict:

    """Generate a travel response using RAG."""

    # Step 1: Validate user question
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    question = question.strip()

    # Step 2: Retrieve relevant travel information
    retrieved_data = retrieve_context(
        query=question,
        top_k=top_k
    )

    context = retrieved_data["context"]
    sources = retrieved_data["sources"]
    total_documents = retrieved_data["total_documents"]

    logger.info(
        "Retrieved %s documents for RAG",
        total_documents
    )

    # Step 3: Handle empty context
    if not context.strip():

        return {
            "success": False,
            "question": question,
            "response": (
                "No relevant travel information "
                "was found in the knowledge base."
            ),
            "sources": [],
            "total_documents": 0
        }

    # Step 4: Build RAG prompt
    prompt = RAG_PROMPT.format(
        context=context,
        question=question
    )

    # Step 5: Generate response using Gemini
    response = generate_response(prompt)

    logger.info(
        "RAG response generated successfully"
    )

    # Step 6: Return structured response
    return {
        "success": True,
        "question": question,
        "response": response,
        "sources": sources,
        "total_documents": total_documents
    }
