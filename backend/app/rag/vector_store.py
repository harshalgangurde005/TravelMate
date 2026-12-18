
import json
import logging

from pathlib import Path
from functools import lru_cache

from langchain_community.vectorstores import FAISS

from app.config import settings
from app.rag.document_loader import load_documents
from app.rag.document_loader import split_documents
from app.rag.document_loader import get_embedding_model


logger = logging.getLogger(__name__)


BASE_DIR = Path(__file__).resolve().parents[2]

VECTOR_STORE_DIR = BASE_DIR / "data" / "vector_store"

INDEX_NAME = settings.FAISS_INDEX_NAME

METADATA_FILE = VECTOR_STORE_DIR / "metadata.json"


def vector_store_exists() -> bool:

    """Check whether the saved FAISS index exists."""

    index_file = VECTOR_STORE_DIR / f"{INDEX_NAME}.faiss"

    pickle_file = VECTOR_STORE_DIR / f"{INDEX_NAME}.pkl"

    return (
        index_file.is_file()
        and pickle_file.is_file()
        and METADATA_FILE.is_file()
    )


def create_vector_store() -> FAISS:

    """Create and save a FAISS vector database."""

    documents = load_documents()

    chunks = split_documents(documents)

    embeddings = get_embedding_model()

    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings,
        normalize_L2=True
    )

    VECTOR_STORE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    vector_store.save_local(
        folder_path=str(VECTOR_STORE_DIR),
        index_name=INDEX_NAME
    )

    metadata = {
        "embedding_model": settings.GEMINI_EMBEDDING_MODEL,
        "embedding_dimensions": vector_store.index.d,
        "total_documents": len(documents),
        "total_chunks": len(chunks)
    }

    METADATA_FILE.write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8"
    )

    get_vector_store.cache_clear()

    logger.info(
        "FAISS vector store created with %s chunks",
        len(chunks)
    )

    return vector_store


def load_vector_store() -> FAISS:

    """Load the locally generated FAISS vector database."""

    if not vector_store_exists():
        raise FileNotFoundError(
            "FAISS index not found. Create the vector store first."
        )

    metadata = json.loads(
        METADATA_FILE.read_text(encoding="utf-8")
    )

    if (
        metadata["embedding_model"]
        != settings.GEMINI_EMBEDDING_MODEL
        or metadata["embedding_dimensions"]
        != settings.EMBEDDING_DIMENSIONS
    ):
        raise ValueError(
            "Embedding configuration changed. "
            "Rebuild the FAISS vector store."
        )

    embeddings = get_embedding_model()

    vector_store = FAISS.load_local(
        folder_path=str(VECTOR_STORE_DIR),
        embeddings=embeddings,
        index_name=INDEX_NAME,
        normalize_L2=True,
        allow_dangerous_deserialization=True
    )

    logger.info(
        "FAISS vector store loaded successfully"
    )

    return vector_store


@lru_cache(maxsize=1)
def get_vector_store() -> FAISS:

    """Load and reuse the existing vector store."""

    return load_vector_store()


def get_vector_store_info() -> dict:

    """Return information about the FAISS database."""

    vector_store = get_vector_store()

    return {
        "index_name": INDEX_NAME,
        "total_vectors": vector_store.index.ntotal,
        "dimensions": vector_store.index.d,
        "embedding_model": settings.GEMINI_EMBEDDING_MODEL,
        "storage_path": str(VECTOR_STORE_DIR)
    }
