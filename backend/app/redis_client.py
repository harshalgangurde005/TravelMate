import redis

from app.config import settings

redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    username=settings.REDIS_USERNAME,
    password=settings.REDIS_PASSWORD,
    ssl=settings.REDIS_SSL,
    decode_responses=True,
    socket_connect_timeout=5,
    socket_timeout=5,
    max_connections=10
)

def check_redis_connection():

    try:
        return redis_client.ping()

    except redis.exceptions.RedisError:
        return False