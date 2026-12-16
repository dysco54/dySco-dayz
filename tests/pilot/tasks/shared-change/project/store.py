import csv


def load(path):
    """Rows of the stock file as dicts with an int qty."""
    with open(path, newline="") as f:
        return [dict(r, qty=int(r["qty"])) for r in csv.DictReader(f)]
