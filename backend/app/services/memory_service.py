
# ============================================================
# app/services/agent_state_service.py
# ============================================================

from uuid import uuid4
from datetime import datetime, timezone

from app.config import settings

from app.services.cache_service import (
    set_cache,
    get_cache,
    delete_cache
)


# Generate a unique planning session ID
def create_session_id():

    return str(uuid4())


# Generate a user-specific Redis key
def get_state_key(user_id, session_id):

    return f"travelmate:agent:{user_id}:{session_id}"


# Initialize a new agent state
def initialize_agent_state(user_id, session_id):

    state = {
        "user_id": user_id,
        "session_id": session_id,

        "origin": None,
        "destination": None,
        "start_date": None,
        "end_date": None,

        "days": None,
        "budget": None,
        "travelers": None,
        "interests": [],
        "travel_mode": None,

        "current_stage": "requirements",

        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "updated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    key = get_state_key(user_id, session_id)

    saved = set_cache(
        key,
        state,
        settings.AGENT_STATE_TTL
    )

    return state if saved else None


# Retrieve agent state
def get_agent_state(user_id, session_id):

    key = get_state_key(user_id, session_id)

    return get_cache(key)


# Update existing agent state
def update_agent_state(user_id, session_id, updates):

    state = get_agent_state(user_id, session_id)

    if state is None:
        return None

    allowed_fields = {
        "origin",
        "destination",
        "start_date",
        "end_date",
        "days",
        "budget",
        "travelers",
        "interests",
        "travel_mode",
        "current_stage"
    }

    for field, value in updates.items():

        if field not in allowed_fields:
            raise ValueError(
                f"Invalid state field: {field}"
            )

        state[field] = value

    state["updated_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    key = get_state_key(user_id, session_id)

    saved = set_cache(
        key,
        state,
        settings.AGENT_STATE_TTL
    )

    return state if saved else None


# Delete agent state
def clear_agent_state(user_id, session_id):

    key = get_state_key(user_id, session_id)

    return delete_cache(key)


# ============================================================
# app/services/conversation_service.py
# ============================================================

import json
import logging

from datetime import datetime, timezone
from uuid import uuid4

from redis.exceptions import RedisError

from app.config import settings
from app.redis_client import redis_client


logger = logging.getLogger(__name__)


# Generate a unique conversation ID
def create_conversation_id():

    return str(uuid4())


# Generate user-specific Redis key
def get_conversation_key(user_id, conversation_id):

    return (
        f"travelmate:chat:{user_id}:"
        f"{conversation_id}:messages"
    )


# Add a message to conversation history
def add_message(
    user_id,
    conversation_id,
    role,
    content
):

    if role not in ("user", "assistant"):
        raise ValueError("Invalid message role")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Message cannot be empty")

    if len(content) > 8000:
        raise ValueError("Message is too long")

    key = get_conversation_key(
        user_id,
        conversation_id
    )

    message = {
        "role": role,
        "content": content,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }

    try:

        with redis_client.pipeline() as pipe:

            pipe.rpush(
                key,
                json.dumps(message)
            )

            pipe.ltrim(
                key,
                -settings.CHAT_MAX_MESSAGES,
                -1
            )

            pipe.expire(
                key,
                settings.CHAT_HISTORY_TTL
            )

            pipe.execute()

        return True

    except RedisError:

        logger.warning(
            "Failed to save conversation message"
        )

        return False


# Retrieve conversation history
def get_conversation_history(
    user_id,
    conversation_id
):

    key = get_conversation_key(
        user_id,
        conversation_id
    )

    try:

        messages = redis_client.lrange(
            key,
            0,
            -1
        )

        return [
            json.loads(message)
            for message in messages
        ]

    except (RedisError, ValueError):

        logger.warning(
            "Failed to retrieve conversation"
        )

        return []


# Clear conversation history
def clear_conversation(
    user_id,
    conversation_id
):

    key = get_conversation_key(
        user_id,
        conversation_id
    )

    try:

        return redis_client.delete(key) > 0

    except RedisError:

        logger.warning(
            "Failed to clear conversation"
        )

        return False


# Check conversation expiration time
def get_conversation_ttl(
    user_id,
    conversation_id
):

    key = get_conversation_key(
        user_id,
        conversation_id
    )

    try:

        return redis_client.ttl(key)

    except RedisError:

        return None


# ============================================================
# app/services/workflow_memory_service.py
# ============================================================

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



# ==================================================
# MULTI-AGENT WORKFLOW MEMORY
# ==================================================


# --------------------------------------------------
# Generate Multi-Agent Redis Key
# --------------------------------------------------

def get_multi_agent_key(
    user_id: int,
    session_id: str
):

    if user_id <= 0:
        raise ValueError("Invalid user ID")

    session_id = str(UUID(str(session_id)))

    return (
        f"travelmate:multi_agent:"
        f"{user_id}:{session_id}"
    )


# --------------------------------------------------
# Load Multi-Agent Memory
# --------------------------------------------------

def load_multi_agent_memory(
    user_id: int,
    session_id: str
):

    key = get_multi_agent_key(
        user_id,
        session_id
    )

    memory = get_cache(key)

    if not isinstance(memory, dict):
        return None

    if memory.get("user_id") != user_id:
        return None

    if memory.get("session_id") != str(
        UUID(str(session_id))
    ):
        return None

    return memory


# --------------------------------------------------
# Prepare Conversation History
# --------------------------------------------------

def prepare_multi_agent_history(state: dict):

    history = []

    for message in state.get("messages", []):

        if isinstance(message, HumanMessage):

            role = "user"

        elif isinstance(message, AIMessage):

            if message.tool_calls:
                continue

            role = "assistant"

        else:
            continue

        if isinstance(message.content, str):

            content = message.content.strip()

            if content:

                history.append({
                    "role": role,
                    "content": content
                })

    # Add the final workflow response

    final_response = state.get("final_response")

    if isinstance(final_response, str):

        final_response = final_response.strip()

        if final_response:

            history.append({
                "role": "assistant",
                "content": final_response
            })

    # Limit stored conversation history

    return history[-settings.CHAT_MAX_MESSAGES:]


# --------------------------------------------------
# Save Multi-Agent Memory
# --------------------------------------------------

def save_multi_agent_memory(state: dict):

    user_id = state["user_id"]

    session_id = str(
        UUID(str(state["session_id"]))
    )

    key = get_multi_agent_key(
        user_id,
        session_id
    )

    memory = {
        "user_id": user_id,

        "session_id": session_id,

        "requirements": state.get(
            "requirements", {}
        ),

        "intent": state.get(
            "intent", "unknown"
        ),

        "history": prepare_multi_agent_history(
            state
        ),

        "completed_agents": state.get(
            "completed_agents", []
        ),

        "failed_agents": state.get(
            "failed_agents", []
        ),

        "agent_execution_count": state.get(
            "agent_execution_count", 0
        ),

        "status": state.get(
            "status", "pending"
        ),

        "updated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return set_cache(
        key,
        memory,
        ttl=settings.AGENT_STATE_TTL
    )


# --------------------------------------------------
# Delete Multi-Agent Memory
# --------------------------------------------------

def clear_multi_agent_memory(
    user_id: int,
    session_id: str
):

    key = get_multi_agent_key(
        user_id,
        session_id
    )

    return delete_cache(key)


# --------------------------------------------------
# Check Multi-Agent Session TTL
# --------------------------------------------------

def get_multi_agent_memory_ttl(
    user_id: int,
    session_id: str
):

    key = get_multi_agent_key(
        user_id,
        session_id
    )

    try:

        return redis_client.ttl(key)

    except RedisError:

        logger.exception(
            "Unable to retrieve multi-agent memory TTL"
        )

        return None