
import logging

from langchain_core.documents import Document

from app.config import settings
from app.rag.vector_store import get_vector_store


logger = logging.getLogger(__name__)


def retrieve_documents(
    query: str,
    top_k: int | None = None
) -> list[Document]:

    """Retrieve relevant documents from FAISS."""

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k is None:
        top_k = settings.RAG_TOP_K

    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20.")

    vector_store = get_vector_store()

    documents = vector_store.similarity_search(
        query=query.strip(),
        k=top_k
    )

    logger.info(
        "Retrieved %s relevant documents",
        len(documents)
    )

    return documents


def retrieve_with_scores(
    query: str,
    top_k: int | None = None
) -> list[dict]:

    """Retrieve documents with FAISS distance scores."""

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k is None:
        top_k = settings.RAG_TOP_K

    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20.")

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
        query=query.strip(),
        k=top_k
    )

    documents = []

    for document, score in results:

        documents.append({
            "content": document.page_content,
            "metadata": document.metadata,
            "distance_score": float(score)
        })

    return documents


def build_context(documents: list[Document]) -> str:

    """Convert retrieved documents into LLM context."""

    if not documents:
        return ""

    context_parts = []

    for index, document in enumerate(documents, start=1):

        title = document.metadata.get(
            "title", "Unknown"
        )

        source = document.metadata.get(
            "source", "Unknown"
        )

        context_parts.append(
            f"Document {index}\n"
            f"Title: {title}\n"
            f"Source: {source}\n"
            f"Content:\n{document.page_content}"
        )

    return "\n\n---\n\n".join(context_parts)


def get_sources(documents: list[Document]) -> list[dict]:

    """Extract unique source information."""

    sources = []
    seen = set()

    for document in documents:

        source = document.metadata.get(
            "source", "Unknown"
        )

        title = document.metadata.get(
            "title", "Unknown"
        )

        key = (source, title)

        if key not in seen:

            sources.append({
                "title": title,
                "source": source
            })

            seen.add(key)

    return sources


def retrieve_context(
    query: str,
    top_k: int | None = None
) -> dict:

    """Retrieve documents, context and source information."""

    documents = retrieve_documents(
        query=query,
        top_k=top_k
    )

    return {
        "query": query,
        "context": build_context(documents),
        "sources": get_sources(documents),
        "total_documents": len(documents)
    }
