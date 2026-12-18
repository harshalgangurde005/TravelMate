
import logging

from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from app.models import User

from app.dependencies import get_current_user

from app.redis_client import check_redis_connection

from app.workflows.graph import get_travel_workflow

from app.services.workflow_service import (
    run_travel_workflow,
    get_workflow_info
)

from app.services.memory_service import (
    load_workflow_memory,
    clear_workflow_memory
)

from app.schemas import (
    WorkflowChatRequest,
    WorkflowChatResponse,
    WorkflowSessionResponse,
    WorkflowDeleteResponse,
    WorkflowInfoResponse,
    WorkflowHealthResponse
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/workflow",
    tags=["LangGraph Workflow"]
)


# API 1: Start or continue AI conversation

@router.post(
    "/chat",
    response_model=WorkflowChatResponse
)
def workflow_chat(
    request: WorkflowChatRequest,
    current_user: User = Depends(
        get_current_user
    )
):

    session_id = (
        str(request.session_id)
        if request.session_id is not None
        else None
    )

    if not check_redis_connection():

        raise HTTPException(
            status_code=503,
            detail="Session memory is unavailable."
        )

    try:

        result = run_travel_workflow(
            user_id=current_user.id,
            question=request.question,
            session_id=session_id
        )

    except ValueError as error:

        if str(error) == "Session not found or expired.":

            raise HTTPException(
                status_code=404,
                detail="Session not found or expired."
            )

        raise HTTPException(
            status_code=400,
            detail="Invalid workflow request."
        )

    except Exception as error:

        logger.error(
            "Workflow request failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=503,
            detail="Travel assistant is unavailable."
        )

    if not result["success"]:

        raise HTTPException(
            status_code=503,
            detail=result["response"]
        )

    if not result["memory_saved"]:

        logger.warning(
            "Workflow response generated but memory was not saved"
        )

    return result


# API 2: Retrieve conversation session

@router.get(
    "/session/{session_id}",
    response_model=WorkflowSessionResponse
)
def get_workflow_session(
    session_id: UUID,
    current_user: User = Depends(
        get_current_user
    )
):

    if not check_redis_connection():

        raise HTTPException(
            status_code=503,
            detail="Session memory is unavailable."
        )

    memory = load_workflow_memory(
        user_id=current_user.id,
        session_id=str(session_id)
    )

    if memory is None:

        raise HTTPException(
            status_code=404,
            detail="Session not found or expired."
        )

    return memory


# API 3: Delete conversation session

@router.delete(
    "/session/{session_id}",
    response_model=WorkflowDeleteResponse
)
def delete_workflow_session(
    session_id: UUID,
    current_user: User = Depends(
        get_current_user
    )
):

    if not check_redis_connection():

        raise HTTPException(
            status_code=503,
            detail="Session memory is unavailable."
        )

    memory = load_workflow_memory(
        user_id=current_user.id,
        session_id=str(session_id)
    )

    if memory is None:

        raise HTTPException(
            status_code=404,
            detail="Session not found or expired."
        )

    deleted = clear_workflow_memory(
        user_id=current_user.id,
        session_id=str(session_id)
    )

    if not deleted:

        raise HTTPException(
            status_code=503,
            detail="Unable to delete session."
        )

    return {
        "success": True,
        "message": "Session deleted successfully."
    }


# API 4: Workflow information

@router.get(
    "/info",
    response_model=WorkflowInfoResponse
)
def workflow_info():

    return get_workflow_info()


# API 5: Workflow health check

@router.get(
    "/health",
    response_model=WorkflowHealthResponse
)
def workflow_health():

    try:

        get_travel_workflow()

    except Exception as error:

        logger.error(
            "Graph health check failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=503,
            detail="LangGraph workflow is unavailable."
        )

    if not check_redis_connection():

        raise HTTPException(
            status_code=503,
            detail="Redis memory is unavailable."
        )

    return {
        "status": "healthy",
        "graph": "ready",
        "redis": "connected"
    }


# ==================================================
# MULTI-AGENT WORKFLOW API ENDPOINTS
# ==================================================

from app.schemas import (
    MultiAgentChatRequest,
    MultiAgentChatResponse,
    MultiAgentSessionResponse,
    MultiAgentInfoResponse
)

from app.services.workflow_service import (
    run_multi_agent_workflow,
    get_multi_agent_workflow_info,
    MultiAgentSessionNotFoundError
)

from app.services.memory_service import (
    load_multi_agent_memory,
    clear_multi_agent_memory
)

# --------------------------------------------------
# 1. Multi-Agent Chat API
# --------------------------------------------------

@router.post(
    "/multi-agent/chat",
    response_model=MultiAgentChatResponse,
    tags=["Multi-Agent Workflow"]
)
def multi_agent_chat(
    request: MultiAgentChatRequest,
    current_user: User = Depends(get_current_user)
):

    # Verify Redis connection

    if not check_redis_connection():

        raise HTTPException(
            status_code=503,
            detail="Redis service is unavailable"
        )

    # Execute multi-agent workflow

    try:

        result = run_multi_agent_workflow(
            user_id=current_user.id,
            question=request.question,
            session_id=(
                str(request.session_id)
                if request.session_id
                else None
            )
        )

    except MultiAgentSessionNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Multi-agent session not found"
        )

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid workflow request"
        )

    except Exception:

        logger.exception(
            "Multi-agent API execution failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Internal workflow error"
        )

    # Check workflow result

    if not result["success"]:

        raise HTTPException(
            status_code=503,
            detail="Multi-agent workflow could not complete"
        )

    return result

# --------------------------------------------------
# 2. Get Multi-Agent Session
# --------------------------------------------------

@router.get(
    "/multi-agent/session/{session_id}",
    response_model=MultiAgentSessionResponse,
    tags=["Multi-Agent Workflow"]
)
def get_multi_agent_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user)
):

    if not check_redis_connection():

        raise HTTPException(
            status_code=503,
            detail="Redis service is unavailable"
        )

    memory = load_multi_agent_memory(
        user_id=current_user.id,
        session_id=str(session_id)
    )

    if memory is None:

        raise HTTPException(
            status_code=404,
            detail="Multi-agent session not found"
        )

    return memory

# --------------------------------------------------
# 3. Delete Multi-Agent Session
# --------------------------------------------------

@router.delete(
    "/multi-agent/session/{session_id}",
    response_model=WorkflowDeleteResponse,
    tags=["Multi-Agent Workflow"]
)
def delete_multi_agent_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user)
):

    if not check_redis_connection():

        raise HTTPException(
            status_code=503,
            detail="Redis service is unavailable"
        )

    memory = load_multi_agent_memory(
        user_id=current_user.id,
        session_id=str(session_id)
    )

    if memory is None:

        raise HTTPException(
            status_code=404,
            detail="Multi-agent session not found"
        )

    deleted = clear_multi_agent_memory(
        user_id=current_user.id,
        session_id=str(session_id)
    )

    if not deleted:

        raise HTTPException(
            status_code=503,
            detail="Unable to delete session"
        )

    return {
        "success": True,
        "message": "Multi-agent session deleted successfully"
    }

# --------------------------------------------------
# 4. Multi-Agent Workflow Information
# --------------------------------------------------

@router.get(
    "/multi-agent/info",
    response_model=MultiAgentInfoResponse,
    tags=["Multi-Agent Workflow"]
)
def multi_agent_workflow_info():

    return get_multi_agent_workflow_info()