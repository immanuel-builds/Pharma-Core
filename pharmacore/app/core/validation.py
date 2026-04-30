"""Validation and normalization helpers shared across routes and services."""


def normalize_query(q: str | None) -> str:
    """Normalize user-provided search or drug-name input."""
    return (q or "").strip().lower()


def is_valid_query(q: str | None) -> bool:
    """Check whether a normalized query is long enough to search."""
    return len(normalize_query(q)) >= 2

