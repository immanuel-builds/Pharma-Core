"""Standard response contract helpers for route-facing services."""


def make_response(
    status: str,
    data: dict | None = None,
    source: str = "unavailable",
    confidence: str = "unknown",
    note: str | None = None,
) -> dict:
    """Create the single response shape used by services.

    Partial data is always low confidence so templates and caches cannot treat
    incomplete information as verified.
    """
    if status == "partial":
        confidence = "low"

    return {
        "status": status,
        "data": data or {},
        "meta": {
            "source": source,
            "confidence": confidence,
            "data_note": note,
        },
    }

