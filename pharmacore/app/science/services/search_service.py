"""Search suggestion service for drug discovery UI."""

from ...core.cache_utils import cacheable
from ...core.extensions import cache
from ...core.response import make_response
from ...core.validation import is_valid_query, normalize_query
from ..models.drug import Drug


def suggest_drugs(query: str) -> dict:
    """Return structured drug suggestions for a normalized query."""
    normalized = normalize_query(query)
    cache_key = f"search-suggest:{normalized}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    try:
        if not is_valid_query(normalized):
            return make_response(
                "ok",
                data={"suggestions": []},
                source="curated",
                confidence="high",
            )

        results = Drug.query.filter(Drug.name.ilike(f"%{normalized}%")).all()
        ordered = sorted(
            results,
            key=lambda drug: (
                not drug.name.lower().startswith(normalized),
                drug.name.lower(),
            ),
        )[:8]
        suggestions = [
            {"name": drug.name, "type": "drug", "label": drug.drug_class or "Unclassified"}
            for drug in ordered
        ]
        response = make_response(
            "ok",
            data={"suggestions": suggestions},
            source="curated",
            confidence="high",
        )
        if cacheable(response):
            cache.set(cache_key, response, timeout=300)
        return response
    except Exception:
        return make_response("error", note="Unexpected internal error")
