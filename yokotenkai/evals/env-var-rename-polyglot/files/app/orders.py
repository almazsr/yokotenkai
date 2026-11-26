def list_orders(repo, limit=20):
    return repo.fetch("orders", limit=limit)
