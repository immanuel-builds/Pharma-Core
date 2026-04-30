"""Centralized pharmacology risk interpretation helpers."""


UNKNOWN_INTERACTION_NOTE = "No known interaction. Data may be limited."


def _severity_value(interaction) -> str:
    """Return normalized severity from a dict or model-like object."""
    if isinstance(interaction, dict):
        return (interaction.get("severity") or "").lower()
    return (getattr(interaction, "severity", "") or "").lower()


def unknown_interaction() -> dict:
    """Return the canonical unknown-interaction payload."""
    return {
        "severity": "unknown",
        "confidence": "unknown",
        "mechanism": None,
        "clinical_effect": None,
        "recommendation": None,
        "data_note": UNKNOWN_INTERACTION_NOTE,
    }


def compute_risk_level(drug, interactions: list) -> str:
    """Compute a deterministic risk level from drug fields and interactions."""
    if not drug:
        return "unknown"

    severities = {_severity_value(interaction) for interaction in interactions}
    toxicity = (getattr(drug, "toxicity_level", "") or "").lower()
    half_life_hours = getattr(drug, "half_life_hours", None)

    if {"high", "severe"} & severities:
        return "high"

    if toxicity in {"high", "severe"}:
        return "high"

    if "moderate" in severities:
        return "moderate"

    if half_life_hours and half_life_hours > 24:
        return "moderate"

    return "low"


def build_risk_summary(drug, interactions: list) -> list[dict]:
    """Build structured risk findings with 'What', 'Why', and 'Do' components."""
    if not drug:
        return [{
            "what": "Insufficient data to assess risk.",
            "why": "The drug is not present in our curated dataset.",
            "do": "Exercise extreme caution and consult professional clinical sources."
        }]

    risks: list[dict] = []
    severities = {_severity_value(interaction) for interaction in interactions}
    toxicity = (getattr(drug, "toxicity_level", "") or "").lower()
    half_life_hours = getattr(drug, "half_life_hours", None)

    if {"high", "severe"} & severities:
        risks.append({
            "what": "Significant interaction risk detected.",
            "why": "High-severity interactions are recorded in the current regimen.",
            "do": "Immediate clinical review of the medication combination is advised."
        })

    if toxicity in {"high", "severe"}:
        risks.append({
            "what": "High intrinsic toxicity profile.",
            "why": f"Recorded toxicity level is {toxicity.upper()}, indicating narrow therapeutic index.",
            "do": "Monitor blood levels or clinical markers of toxicity closely."
        })

    if "moderate" in severities:
        risks.append({
            "what": "Moderate interaction potential.",
            "why": "Intermediate-severity interactions may affect efficacy or side-effect profile.",
            "do": "Observe for changes in drug response when starting or stopping co-medications."
        })

    if half_life_hours and half_life_hours > 24:
        risks.append({
            "what": "Drug accumulation risk.",
            "why": f"Long half-life ({half_life_hours}h) means the drug remains in the system for extended periods.",
            "do": "Be aware that side effects may persist or worsen over multiple doses."
        })

    if not risks:
        risks.append({
            "what": "No major risk flags identified.",
            "why": "The curated dataset does not contain high-severity interactions or toxicity markers for this substance.",
            "do": "Continue standard clinical monitoring as per prescribing guidelines."
        })

    return risks

