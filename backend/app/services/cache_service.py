import json
import logging

from redis.exceptions import RedisError

from app.redis_client import redis_client
from app.config import settings


logger = logging.getLogger(__name__)


# Store data in Redis
def set_cache(key, value, ttl=None):

    if ttl is None:
        ttl = settings.REDIS_CACHE_TTL

    try:
        redis_client.setex(
            key,
            ttl,
            json.dumps(value)
        )

        return True

    except (RedisError, TypeError, ValueError):
        logger.warning("Redis cache write failed")
        return False


# Retrieve cached data
def get_cache(key):

    try:
        data = redis_client.get(key)

        if data is not None:
            return json.loads(data)

        return None

    except (RedisError, ValueError):
        logger.warning("Redis cache read failed")
        return None


# Delete a single cache key
def delete_cache(key):

    try:
        return redis_client.delete(key) > 0

    except RedisError:
        logger.warning("Redis cache deletion failed")
        return False


# Check whether a cache key exists
def cache_exists(key):

    try:
        return bool(redis_client.exists(key))

    except RedisError:
        return False


# Delete cache keys matching a pattern
def delete_cache_pattern(pattern):

    deleted_count = 0

    try:
        for key in redis_client.scan_iter(match=pattern):

            deleted_count += redis_client.delete(key)

        return deleted_count

    except RedisError:
        logger.warning("Cache invalidation failed")
        return None


# Invalidate all destination cache keys
def invalidate_destination_cache():

    return delete_cache_pattern(
        "travelmate:destinations:*"
    )