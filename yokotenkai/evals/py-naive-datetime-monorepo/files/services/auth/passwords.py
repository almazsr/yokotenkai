import hashlib


def hash_password(raw, salt):
    return hashlib.sha256((salt + raw).encode()).hexdigest()


def check_password(raw, salt, digest):
    return hash_password(raw, salt) == digest
