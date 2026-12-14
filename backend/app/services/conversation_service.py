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