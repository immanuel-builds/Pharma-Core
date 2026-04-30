"""Drug profile service for science-layer intelligence."""

from ...core.cache_utils import cacheable
from ...core.extensions import cache, db
from ...core.logging import log_cache, log_event
from ...core.response import make_response
from ...core.risk import build_risk_summary, compute_risk_level
from ...core.validation import is_valid_query, normalize_query
from ..models.drug import Drug
from .interaction_service import get_interaction_payloads_for_drug


def get_drug_by_name(name: str) -> Drug | None:
    """Return a drug model for internal service use."""
    normalized = normalize_query(name)
    if not normalized:
        return None
    return Drug.query.filter(Drug.name.ilike(normalized)).first()


def get_drug_by_id(drug_id: int) -> Drug | None:
    """Return a drug model by ID for internal service use."""
    return db.session.get(Drug, drug_id)


def _drug_to_payload(drug: Drug) -> dict:
    """Convert a drug model into template/API-safe data."""
    return {
        "id": drug.id,
        "name": drug.name,
        "drug_class": drug.drug_class,
        "mechanism_of_action": drug.mechanism_of_action,
        "indications": drug.indications,
        "bioavailability": drug.bioavailability,
        "half_life_hours": drug.half_life_hours,
        "metabolism": drug.metabolism,
        "excretion": drug.excretion,
        "common_side_effects": drug.common_side_effects,
        "serious_adverse_effects": drug.serious_adverse_effects,
        "toxicity_level": drug.toxicity_level,
        "toxicity_notes": drug.toxicity_notes,
        "source": drug.source or "curated",
        "data_version": drug.data_version or "v1_seed",
        "source_url": drug.source_url,
    }


def _missing_core_fields(drug: Drug) -> list[str]:
    """Identify missing fields that make a profile partial."""
    required_fields = {
        "mechanism_of_action": drug.mechanism_of_action,
        "half_life_hours": drug.half_life_hours,
        "metabolism": drug.metabolism,
        "toxicity_level": drug.toxicity_level,
    }
    return [field for field, value in required_fields.items() if value in (None, "")]


def _build_insights(drug: Drug, risk_summary: list[dict]) -> list[str]:
    """Create concise interpreted insights from structured drug data."""
    insights = [r["what"] for r in risk_summary]
    if drug.half_life_hours and drug.half_life_hours <= 6:
        insights.append(f"Short half-life ({drug.half_life_hours}h) suggests faster clearance; accumulation risk is low.")
    if drug.metabolism:
        insights.append(f"Primary metabolism: {drug.metabolism}. Consider hepatic/renal function.")
    return insights


def _profile_response_for_drug(drug: Drug) -> dict:
    """Build the standard profile response for an existing drug."""
    interactions = get_interaction_payloads_for_drug(drug.id)
    risk_level = compute_risk_level(drug, interactions)
    risk_summary = build_risk_summary(drug, interactions)
    missing_fields = _missing_core_fields(drug)
    status = "partial" if missing_fields else "ok"
    note = (
        f"Partial data - missing {', '.join(missing_fields)}."
        if missing_fields
        else None
    )

    data = {
        "drug": _drug_to_payload(drug),
        "risk_level": risk_level,
        "risk_summary": risk_summary,
        "insights": _build_insights(drug, risk_summary),
        "interactions": interactions,
        "source_status": "partial" if missing_fields else "complete",
    }

    return make_response(
        status,
        data=data,
        source=drug.source or "curated",
        confidence="high",
        note=note,
    )


def get_drug_profile(name: str) -> dict:
    """Return a standardized drug profile response for routes/templates."""
    normalized = normalize_query(name)
    cache_key = f"drug-profile:{normalized}"
    cached = cache.get(cache_key)
    if cached:
        log_cache(True, cache_key)
        return cached

    try:
        if not is_valid_query(normalized):
            return make_response("not_found", note="Drug name must be at least 2 characters.")

        drug = get_drug_by_name(normalized)
        if not drug:
            log_event("drug_not_found", {"query": normalized})
            return make_response("not_found", note="Drug not found in the curated dataset.")

        response = _profile_response_for_drug(drug)
        if cacheable(response):
            cache.set(cache_key, response, timeout=300)
        
        log_cache(False, cache_key)
        return response
    except Exception as e:
        log_event("error", {"context": "get_drug_profile", "msg": str(e)})
        return make_response("error", note="Unexpected internal error")


def get_drug_profile_by_id(drug_id: int) -> dict:
    """Return a standardized drug profile response by database ID."""
    cache_key = f"drug-profile-id:{drug_id}"
    cached = cache.get(cache_key)
    if cached:
        log_cache(True, cache_key)
        return cached

    try:
        drug = get_drug_by_id(drug_id)
        if not drug:
            return make_response("not_found", note="Linked drug not found in the curated dataset.")

        response = _profile_response_for_drug(drug)
        if cacheable(response):
            cache.set(cache_key, response, timeout=300)
        
        log_cache(False, cache_key)
        return response
    except Exception as e:
        log_event("error", {"context": "get_drug_profile_by_id", "msg": str(e)})
        return make_response("error", note="Unexpected internal error")


def compare_drugs(name1: str, name2: str) -> dict:
    """Compare two drugs side-by-side using existing profile service."""
    p1 = get_drug_profile(name1)
    p2 = get_drug_profile(name2)
    
    return {
        "drug1": p1["data"] if p1["status"] in ("ok", "partial") else None,
        "drug2": p2["data"] if p2["status"] in ("ok", "partial") else None,
        "status1": p1["status"],
        "status2": p2["status"]
    }
