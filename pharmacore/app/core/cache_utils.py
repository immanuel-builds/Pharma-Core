"""Cache safety rules for standardized service responses."""


def cacheable(response: dict) -> bool:
    """Return true only for complete, sufficiently confident responses."""
    return (
        response.get("status") == "ok"
        and response.get("meta", {}).get("confidence") in {"high", "medium"}
    )

