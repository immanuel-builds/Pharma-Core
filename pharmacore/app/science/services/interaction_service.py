"""Interaction service for deterministic drug-pair analysis."""

from ...core.response import make_response
from ...core.risk import UNKNOWN_INTERACTION_NOTE, unknown_interaction
from ...core.validation import is_valid_query, normalize_query
from ..models.drug import Drug
from ..models.interaction import Interaction


def _confidence_for_source(source: str | None) -> str:
    """Map a normalized source into the service confidence vocabulary."""
    if (source or "curated") == "curated":
        return "high"
    return "medium"


def _recommendation_for_severity(severity: str) -> str:
    """Return cautious, non-prescriptive guidance for a severity level."""
    normalized = (severity or "").lower()
    if normalized in {"high", "severe"}:
        return "Avoid unsupervised combination; consult a qualified clinician."
    if normalized == "moderate":
        return "Use caution and seek professional guidance if combined."
    if normalized == "low":
        return "Review with a professional if symptoms or concerns appear."
    return UNKNOWN_INTERACTION_NOTE


def _interaction_to_payload(interaction: Interaction) -> dict:
    """Convert an interaction model into template/API-safe data."""
    confidence = _confidence_for_source(interaction.source)
    return {
        "severity": (interaction.severity or "unknown").lower(),
        "confidence": confidence,
        "mechanism": interaction.mechanism,
        "clinical_effect": interaction.clinical_effect,
        "recommendation": _recommendation_for_severity(interaction.severity),
        "source": interaction.source or "curated",
        "data_version": interaction.data_version or "v1_seed",
        "source_url": interaction.source_url,
        "data_note": None,
    }


def get_interaction_payloads_for_drug(drug_id: int) -> list[dict]:
    """Return known interaction payloads for a drug without response wrapping."""
    rows = (
        Interaction.query.filter(
            (Interaction.drug_a_id == drug_id) | (Interaction.drug_b_id == drug_id)
        )
        .order_by(Interaction.severity.desc())
        .all()
    )
    return [_interaction_to_payload(row) for row in rows]


def check_interaction(drug_a_id: int, drug_b_id: int) -> dict:
    """Check a pair of drug IDs and return the standard service contract."""
    try:
        interaction = (
            Interaction.query.filter(
                ((Interaction.drug_a_id == drug_a_id) & (Interaction.drug_b_id == drug_b_id))
                | ((Interaction.drug_a_id == drug_b_id) & (Interaction.drug_b_id == drug_a_id))
            )
            .limit(1)
            .one_or_none()
        )

        if not interaction:
            payload = unknown_interaction()
            return make_response(
                "ok",
                data={"interaction": payload},
                source="unavailable",
                confidence="unknown",
                note=payload["data_note"],
            )

        payload = _interaction_to_payload(interaction)
        return make_response(
            "ok",
            data={"interaction": payload},
            source=payload["source"],
            confidence=payload["confidence"],
            note=payload["data_note"],
        )
    except Exception:
        return make_response("error", note="Unexpected internal error")


def check_interaction_by_names(drug_a_name: str, drug_b_name: str) -> dict:
    """Resolve two drug names, then check their interaction contract."""
    try:
        normalized_a = normalize_query(drug_a_name)
        normalized_b = normalize_query(drug_b_name)

        if not is_valid_query(normalized_a) or not is_valid_query(normalized_b):
            return make_response(
                "error",
                data={"interaction": unknown_interaction()},
                note="Enter two valid drug names.",
            )

        drug_a = Drug.query.filter(Drug.name.ilike(normalized_a)).first()
        drug_b = Drug.query.filter(Drug.name.ilike(normalized_b)).first()

        if not drug_a or not drug_b:
            return make_response(
                "not_found",
                data={"interaction": unknown_interaction()},
                note="One or both drugs were not found in the curated dataset.",
            )

        return check_interaction(drug_a.id, drug_b.id)
    except Exception:
        return make_response("error", note="Unexpected internal error")
