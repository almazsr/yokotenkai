from utils.text import truncate, slugify


def test_truncate():
    assert truncate("hello", 10) == "hello"
    assert truncate("hello world", 6) == "hello…"


def test_slugify():
    assert slugify("Hello World") == "hello-world"
