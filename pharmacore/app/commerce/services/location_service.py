"""Manual availability-location service for the commerce district."""

import re

from ...core.response import make_response
from ...core.session import clear_delivery_location, get_delivery_location, set_delivery_location


PINCODE_PATTERN = re.compile(r"^\d{6}$")


def _clean_city(city: str | None) -> str:
    """Normalize a manually entered city without inferring location."""
    return " ".join((city or "").strip().split())


def _clean_pincode(pincode: str | None) -> str:
    """Normalize a manually entered pincode."""
    return (pincode or "").strip()


def _availability_for(location: dict | None) -> dict:
    """Build a conservative availability estimate from approximate location."""
    if not location:
        return {
            "status": "unknown",
            "message": "Enter a city or pincode to estimate availability.",
        }

    if location.get("pincode"):
        return {
            "status": "estimated",
            "message": f"Availability estimate is based on pincode {location['pincode']}.",
        }

    return {
        "status": "estimated",
        "message": f"Availability estimate is based on city {location['city']}.",
    }


def get_location_status() -> dict:
    """Return current approximate location and availability status."""
    location = get_delivery_location()
    if not location:
        return make_response(
            "partial",
            data={"location": None, "availability": _availability_for(None)},
            source="manual",
            note="Manual city/pincode not set. Availability estimate unavailable.",
        )

    return make_response(
        "ok",
        data={"location": location, "availability": _availability_for(location)},
        source="manual",
        confidence="medium",
    )


def save_location(city: str | None, pincode: str | None) -> dict:
    """Validate and store a manual city or pincode for availability only."""
    cleaned_city = _clean_city(city)
    cleaned_pincode = _clean_pincode(pincode)

    if not cleaned_city and not cleaned_pincode:
        return make_response("error", source="manual", note="Enter a city or pincode.")

    if cleaned_pincode and not PINCODE_PATTERN.match(cleaned_pincode):
        return make_response("error", source="manual", note="Pincode must be 6 digits.")

    if cleaned_city and len(cleaned_city) < 2:
        return make_response("error", source="manual", note="City must be at least 2 characters.")

    location = set_delivery_location(cleaned_city, cleaned_pincode)
    return make_response(
        "ok",
        data={"location": location, "availability": _availability_for(location)},
        source="manual",
        confidence="medium",
    )


def remove_location() -> dict:
    """Clear the manual availability location from session."""
    clear_delivery_location()
    return get_location_status()
