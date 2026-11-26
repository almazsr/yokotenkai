import os

DATABASE_URL = os.environ["DATABASE_URL"]
CACHE_REDIS_URL = os.environ["CACHE_REDIS_URL"]
SESSION_REDIS_URL = os.environ.get("SESSION_REDIS_URL", "redis://localhost:6379/1")
DEBUG = os.environ.get("DEBUG", "0") == "1"
