def list_search(repo, limit=20):
    return repo.fetch("search", limit=limit)
