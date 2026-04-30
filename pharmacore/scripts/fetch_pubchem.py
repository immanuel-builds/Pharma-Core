"""Optional PubChem fetcher for normalized chemical identity data."""

import json
import sys
from urllib.parse import quote
from urllib.request import urlopen

from .normalize_data import normalize_pubchem_record


def fetch_pubchem(name: str) -> dict:
    """Fetch a PubChem property payload and normalize it."""
    encoded = quote(name.strip())
    fields = "MolecularFormula,MolecularWeight,IUPACName"
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{encoded}/property/{fields}/JSON"
    with urlopen(url, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return normalize_pubchem_record(name, payload)


def main() -> None:
    """Print normalized PubChem data for manual inspection."""
    name = sys.argv[1] if len(sys.argv) > 1 else "ibuprofen"
    print(json.dumps(fetch_pubchem(name), indent=2))


if __name__ == "__main__":
    main()

