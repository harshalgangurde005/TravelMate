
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
