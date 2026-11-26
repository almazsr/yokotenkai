from app.cache import client


def cached_profile(user_id, loader):
    key = f"profile:{user_id}"
    hit = client.get(key)
    return hit if hit is not None else loader(user_id)
