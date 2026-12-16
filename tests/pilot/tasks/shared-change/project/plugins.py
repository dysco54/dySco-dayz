import store


# Called by name from the nightly job config: {"loader": "load"}
def run_loader(name, path):
    return getattr(store, name)(path)
