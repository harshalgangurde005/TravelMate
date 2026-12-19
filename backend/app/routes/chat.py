from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.models import User
from app.dependencies import get_current_user

from app.redis_client import (
    redis_client,
    check_redis_connection
)

from app.schemas import (
    MultiAgentChatResponse,
    MultiAgentSessionResponse
)

from app.routes.workflow import (
    multi_agent_chat,
    get_multi_agent_session,
    delete_multi_agent_session,
    multi_agent_workflow_info
)

from app.services.memory_service import (
    get_multi_agent_key,
    load_multi_agent_memory
)


router = APIRouter(
    prefix="/chat",
    tags=["AI Chatbot"]
)


# ============================================================
# SEND CHAT MESSAGE
# ============================================================

router.add_api_route(
    path="",
    endpoint=multi_agent_chat,
    methods=["POST"],
    response_model=MultiAgentChatResponse,
    summary="Send a message to TravelMate AI"
)


# ============================================================
# CHATBOT INFORMATION
# ============================================================

router.add_api_route(
    path="/info",
    endpoint=multi_agent_workflow_info,
    methods=["GET"],
    summary="Get chatbot information"
)


# ============================================================
# LIST USER CONVERSATIONS
# ============================================================

@router.get("/sessions")
def get_chat_sessions(
    current_user: User = Depends(get_current_user)
):

    if not check_redis_connection():

        raise HTTPException(
            status_code=503,
            detail="Conversation memory is unavailable."
        )

    try:

        sample_id = str(UUID(int=0))

        sample_key = get_multi_agent_key(
            current_user.id,
            sample_id
        )

        key_prefix = sample_key.rsplit(":", 1)[0]

        pattern = f"{key_prefix}:*"

        sessions = []
        seen_sessions = set()

        for key in redis_client.scan_iter(
            match=pattern,
            count=100
        ):

            if isinstance(key, bytes):
                key = key.decode("utf-8")

            session_id = key.rsplit(":", 1)[-1]

            try:
                session_id = str(UUID(session_id))

            except ValueError:
                continue

            if session_id in seen_sessions:
                continue

            memory = load_multi_agent_memory(
                current_user.id,
                session_id
            )

            if not memory:
                continue

            seen_sessions.add(session_id)

            sessions.append({
                "session_id": session_id,
                "intent": memory.get("intent"),
                "status": memory.get("status"),
                "requirements": memory.get(
                    "requirements", {}
                ),
                "updated_at": memory.get("updated_at")
            })

        sessions.sort(
            key=lambda session: str(
                session.get("updated_at") or ""
            ),
            reverse=True
        )

        return {
            "success": True,
            "total_sessions": len(sessions),
            "sessions": sessions
        }

    except Exception as error:

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve conversations."
        ) from error


# ============================================================
# GET CONVERSATION HISTORY
# ============================================================

router.add_api_route(
    path="/sessions/{session_id}",
    endpoint=get_multi_agent_session,
    methods=["GET"],
    response_model=MultiAgentSessionResponse,
    summary="Get conversation history"
)


# ============================================================
# DELETE CONVERSATION
# ============================================================

router.add_api_route(
    path="/sessions/{session_id}",
    endpoint=delete_multi_agent_session,
    methods=["DELETE"],
    summary="Delete conversation"
)