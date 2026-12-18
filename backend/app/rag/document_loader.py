
# ============================================================
# app/rag/document_loader.py
# ============================================================

import json
import logging

from pathlib import Path
from langchain_core.documents import Document


logger = logging.getLogger(__name__)


# Knowledge base directory
BASE_DIR = Path(__file__).resolve().parents[2]

KNOWLEDGE_BASE_DIR = BASE_DIR / "data" / "knowledge_base"


def load_json_file(file_path: Path) -> list:

    """Read and validate a JSON knowledge file."""

    with open(file_path, "r", encoding="utf-8-sig") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(
            f"{file_path.name} must contain a list of records."
        )

    return data


def format_record(record: dict) -> str:

    """Convert a JSON record into readable text."""

    lines = []

    for key, value in record.items():

        if key == "id":
            continue

        label = key.replace("_", " ").title()

        if isinstance(value, list):

            value = ", ".join(str(item) for item in value)

        elif isinstance(value, dict):

            value = ", ".join(
                f"{k}: {v}" for k, v in value.items()
            )

        lines.append(f"{label}: {value}")

    return "\n".join(lines)


def load_documents() -> list[Document]:

    """Load all JSON files as LangChain documents."""

    documents = []

    if not KNOWLEDGE_BASE_DIR.exists():
        raise FileNotFoundError(
            f"Knowledge base not found: {KNOWLEDGE_BASE_DIR}"
        )

    json_files = sorted(KNOWLEDGE_BASE_DIR.glob("*.json"))

    if not json_files:
        raise FileNotFoundError(
            "No JSON files found in the knowledge base."
        )

    for file_path in json_files:

        records = load_json_file(file_path)

        for index, record in enumerate(records):

            if not isinstance(record, dict):
                raise ValueError(
                    f"Invalid record in {file_path.name}"
                )

            content = format_record(record)

            if not content.strip():
                continue

            title = (
                record.get("name")
                or record.get("category")
                or record.get("mode")
                or record.get("type")
                or "General Travel Information"
            )

            document = Document(
                page_content=content,
                metadata={
                    "source": file_path.name,
                    "document_type": file_path.stem,
                    "title": title,
                    "record_index": index
                }
            )

            documents.append(document)

        logger.info(
            "Loaded %s records from %s",
            len(records),
            file_path.name
        )

    logger.info(
        "Total documents loaded: %s",
        len(documents)
    )

    return documents


# ============================================================
# app/rag/embeddings.py
# ============================================================

import logging

from functools import lru_cache

from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import settings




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


# ============================================================
# app/rag/text_splitter.py
# ============================================================

#Parameter	             Value
#Chunk size	             500 characters
#Chunk overlap	         100 characters
#Length function	       len()
#Splitting method	       Recursive character splitting


import logging

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter




# Text splitting configuration
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100


def create_text_splitter():

    """Create and configure the text splitter."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    return splitter


def split_documents(
    documents: list[Document]
) -> list[Document]:

    """Split LangChain documents into smaller chunks."""

    if not documents:
        raise ValueError("No documents provided for splitting.")

    splitter = create_text_splitter()

    chunks = splitter.split_documents(documents)

    # Add additional metadata to every chunk
    for index, chunk in enumerate(chunks):

        chunk.metadata["chunk_id"] = index

        chunk.metadata["chunk_size"] = len(
            chunk.page_content
        )

    logger.info(
        "Original documents: %s",
        len(documents)
    )

    logger.info(
        "Generated chunks: %s",
        len(chunks)
    )

    return chunks
