import store


def low_stock(path, limit=5):
    return [r["name"] for r in store.load(path) if r["qty"] < limit]
