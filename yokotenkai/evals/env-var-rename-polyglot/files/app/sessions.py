import redis

from config import settings

store = redis.Redis.from_url(settings.SESSION_REDIS_URL)
