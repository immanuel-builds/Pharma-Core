"""Small session helpers for non-sensitive personalization and availability."""

from flask import session


RECENT_DRUGS_KEY = "recent_drugs"
DELIVERY_LOCATION_KEY = "delivery_location"


def add_recent_drug(name: str) -> None:
    """Store a viewed drug name in session, newest first, capped at five."""
    normalized_name = (name or "").strip().lower()
    if not normalized_name:
        return

    recent = list(session.get(RECENT_DRUGS_KEY, []))
    if normalized_name in recent:
        recent.remove(normalized_name)

    recent.insert(0, normalized_name)
    session[RECENT_DRUGS_KEY] = recent[:5]


def set_delivery_location(city: str | None, pincode: str | None) -> dict:
    """Store an approximate manual delivery location in session."""
    location = {
        "city": (city or "").strip(),
        "pincode": (pincode or "").strip(),
        "scope": "manual_approximate",
    }
    session[DELIVERY_LOCATION_KEY] = location
    return location


def get_delivery_location() -> dict | None:
    """Return the approximate delivery location from session, if present."""
    location = session.get(DELIVERY_LOCATION_KEY)
    return dict(location) if location else None


def clear_delivery_location() -> None:
    """Remove the approximate delivery location from session."""
    session.pop(DELIVERY_LOCATION_KEY, None)
