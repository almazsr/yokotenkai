import redis

from config import settings

client = redis.Redis.from_url(settings.CACHE_REDIS_URL)
