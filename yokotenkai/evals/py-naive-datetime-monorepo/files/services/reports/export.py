import csv
from datetime import datetime


def export_filename(prefix):
    # Local date is intended here: ops want files named by their own calendar day.
    return f"{prefix}-{datetime.now():%Y%m%d}.csv"


def write_rows(path, rows):
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows(rows)
