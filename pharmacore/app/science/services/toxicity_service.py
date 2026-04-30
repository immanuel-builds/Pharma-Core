"""Legacy toxicity helpers retained for simple science-layer interpretation."""

from ..models.drug import Drug


def interpret_toxicity(drug: Drug) -> list[str]:
    """Return toxicity flags for callers that still need raw flag lists."""
    flags: list[str] = []

    if drug.half_life_hours and drug.half_life_hours > 24:
        flags.append("Accumulation risk (long half-life).")

    if (drug.toxicity_level or "").lower() in {"high", "severe"}:
        flags.append("High toxicity: use caution and follow professional guidance.")

    return flags
