# Vendored from tinycron 0.3 — do not edit.
from datetime import datetime


def next_tick(interval):
    return datetime.now() + interval
