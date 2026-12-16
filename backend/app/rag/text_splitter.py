
#Parameter	             Value
#Chunk size	             500 characters
#Chunk overlap	         100 characters
#Length function	       len()
#Splitting method	       Recursive character splitting


import logging

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


logger = logging.getLogger(__name__)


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
