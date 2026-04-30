"""Optional openFDA label fetcher for normalized safety snippets."""

import json
import sys
from urllib.parse import quote
from urllib.request import urlopen

from .normalize_data import normalize_openfda_label


def fetch_openfda_label(name: str) -> dict:
    """Fetch an openFDA drug label payload and normalize it."""
    encoded = quote(name.strip())
    url = f"https://api.fda.gov/drug/label.json?search=openfda.generic_name:%22{encoded}%22&limit=1"
    with urlopen(url, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return normalize_openfda_label(name, payload)


def main() -> None:
    """Print normalized openFDA data for manual inspection."""
    name = sys.argv[1] if len(sys.argv) > 1 else "ibuprofen"
    print(json.dumps(fetch_openfda_label(name), indent=2))


if __name__ == "__main__":
    main()

