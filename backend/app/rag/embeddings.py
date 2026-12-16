
import logging

from functools import lru_cache

from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import settings


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_embedding_model():

    """Create and reuse the Gemini embedding model."""

    embeddings = GoogleGenerativeAIEmbeddings(
        model=settings.GEMINI_EMBEDDING_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        output_dimensionality=settings.EMBEDDING_DIMENSIONS
    )

    logger.info(
        "Embedding model initialized: %s",
        settings.GEMINI_EMBEDDING_MODEL
    )

    return embeddings


def generate_query_embedding(text: str) -> list[float]:

    """Generate an embedding vector for a search query."""

    if not text or not text.strip():
        raise ValueError("Query text cannot be empty.")

    embeddings = get_embedding_model()

    vector = embeddings.embed_query(text)

    return vector


def generate_document_embeddings(
    texts: list[str]
) -> list[list[float]]:

    """Generate embedding vectors for document texts."""

    if not texts:
        raise ValueError("Document list cannot be empty.")

    if any(not text.strip() for text in texts):
        raise ValueError("Document text cannot be empty.")

    embeddings = get_embedding_model()

    vectors = embeddings.embed_documents(texts)

    logger.info(
        "Generated embeddings for %s documents",
        len(vectors)
    )

    return vectors
