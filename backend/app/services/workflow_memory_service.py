
from datetime import datetime, timezone
from uuid import UUID

from langchain_core.messages import (
    HumanMessage,
    AIMessage
)

from app.config import settings

from app.services.cache_service import (
    set_cache,
    get_cache,
    delete_cache
)

# Validate session ID

def validate_session_id(session_id: str) -> str:

    try:
        return str(UUID(session_id))

    except (ValueError, TypeError, AttributeError):

        raise ValueError("Invalid session ID.")

# Generate Redis key

def get_workflow_key(
    user_id: int,
    session_id: str
) -> str:

    if user_id < 1:
        raise ValueError("Invalid user ID.")

    session_id = validate_session_id(session_id)

    return (
        f"travelmate:workflow:"
        f"{user_id}:{session_id}"
    )

# Retrieve previous workflow session

def load_workflow_memory(
    user_id: int,
    session_id: str
) -> dict | None:

    key = get_workflow_key(
        user_id,
        session_id
    )

    return get_cache(key)

# Save completed workflow session

def save_workflow_memory(
    state: dict
) -> bool:

    user_id = state["user_id"]
    session_id = state["session_id"]

    key = get_workflow_key(
        user_id,
        session_id
    )

    history = []

    for message in state["messages"]:

        if isinstance(message, HumanMessage):

            if isinstance(message.content, str):

                history.append({
                    "role": "user",
                    "content": message.content
                })

        elif isinstance(message, AIMessage):

            if message.tool_calls:
                continue

            if isinstance(message.content, str):

                if message.content.strip():

                    history.append({
                        "role": "assistant",
                        "content": message.content
                    })

    # Keep only the latest conversation messages

    history = history[
        -settings.CHAT_MAX_MESSAGES:
    ]

    # Ensure the latest final answer is stored

    final_response = state.get("final_response")

    if final_response:

        if not history or history[-1] != {
            "role": "assistant",
            "content": final_response
        }:

            if history and history[-1]["role"] == "assistant":
                history[-1]["content"] = final_response

            else:
                history.append({
                    "role": "assistant",
                    "content": final_response
                })

    history = history[
        -settings.CHAT_MAX_MESSAGES:
    ]

    memory = {
        "user_id": user_id,
        "session_id": session_id,
        "requirements": state["requirements"],
        "intent": state["intent"],
        "history": history,
        "status": state["status"],
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return set_cache(
        key,
        memory,
        ttl=settings.AGENT_STATE_TTL
    )

# Restore conversation messages

def restore_messages(
    history: list[dict]
) -> list:

    messages = []

    for item in history:

        role = item.get("role")
        content = item.get("content", "")

        if not isinstance(content, str):
            continue

        if role == "user":

            messages.append(
                HumanMessage(content=content)
            )

        elif role == "assistant":

            messages.append(
                AIMessage(content=content)
            )

    return messages

# Delete workflow session

def clear_workflow_memory(
    user_id: int,
    session_id: str
) -> bool:

    key = get_workflow_key(
        user_id,
        session_id
    )

    return delete_cache(key)