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