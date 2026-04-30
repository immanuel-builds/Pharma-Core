"""Normalize optional external API payloads into Pharmacore seed fields."""


def normalize_pubchem_record(name: str, payload: dict) -> dict:
    """Extract safe chemical identity fields from a PubChem response."""
    properties = (
        payload.get("PropertyTable", {})
        .get("Properties", [{}])
    )
    first = properties[0] if properties else {}
    return {
        "name": name.lower().strip(),
        "source": "pubchem",
        "data_version": "pubchem_optional",
        "source_url": f"https://pubchem.ncbi.nlm.nih.gov/compound/{first.get('CID')}",
        "compound": {
            "cid": first.get("CID"),
            "molecular_formula": first.get("MolecularFormula"),
            "molecular_weight": first.get("MolecularWeight"),
            "iupac_name": first.get("IUPACName"),
        },
    }


def normalize_openfda_label(name: str, payload: dict) -> dict:
    """Extract safety-oriented label snippets from an openFDA response."""
    result = (payload.get("results") or [{}])[0]
    return {
        "name": name.lower().strip(),
        "source": "openfda",
        "data_version": "openfda_optional",
        "source_url": "https://open.fda.gov/apis/drug/label/",
        "indications": " ".join(result.get("indications_and_usage", [])[:1]) or None,
        "serious_adverse_effects": " ".join(result.get("warnings", [])[:1]) or None,
        "common_side_effects": " ".join(result.get("adverse_reactions", [])[:1]) or None,
    }

