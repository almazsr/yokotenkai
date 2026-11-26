def list_catalog(repo, limit=20):
    return repo.fetch("catalog", limit=limit)
