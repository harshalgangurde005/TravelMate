
import logging

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_current_user

from app.rag_schemas import (
    RAGRequest,
    RAGResponse,
    RAGSearchResponse,
    RAGHealthResponse
)

from app.services.rag_service import generate_rag_response
from app.services.llm_service import LLMUnavailableError
from app.rag.retriever import retrieve_context
from app.rag.vector_store import get_vector_store_info


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/rag",
    tags=["RAG Travel Assistant"]
)


# 1. RAG Chat API

@router.post("/chat", response_model=RAGResponse)
def rag_chat(
    request: RAGRequest,
    current_user=Depends(get_current_user)
):

    try:

        result = generate_rag_response(
            question=request.question,
            top_k=request.top_k
        )

        return result

    except LLMUnavailableError:

        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable."
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=503,
            detail="Travel knowledge base is unavailable."
        )

    except Exception as error:

        logger.error(
            "RAG chat failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="Unable to generate travel response."
        )


# 2. Knowledge Search API

@router.post("/search", response_model=RAGSearchResponse)
def search_knowledge(
    request: RAGRequest,
    current_user=Depends(get_current_user)
):

    try:

        result = retrieve_context(
            query=request.question,
            top_k=request.top_k
        )

        return result

    except FileNotFoundError:

        raise HTTPException(
            status_code=503,
            detail="Travel knowledge base is unavailable."
        )

    except Exception as error:

        logger.error(
            "Knowledge search failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve travel information."
        )


# 3. Vector Database Health API

@router.get("/health", response_model=RAGHealthResponse)
def rag_health():

    try:

        info = get_vector_store_info()

        return {
            "status": "healthy",
            "index_name": info["index_name"],
            "total_vectors": info["total_vectors"],
            "dimensions": info["dimensions"],
            "embedding_model": info["embedding_model"]
        }

    except Exception as error:

        logger.error(
            "RAG health check failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=503,
            detail="Vector database is unavailable."
        )
