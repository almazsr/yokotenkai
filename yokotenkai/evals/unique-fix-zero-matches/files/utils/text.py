def truncate(s, limit):
    return s if len(s) <= limit else s[: limit - 1] + "…"


def slugify(s):
    return "-".join(s.lower().split())
