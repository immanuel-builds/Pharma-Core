# Pharmacore

Pharmacore is an educational pharmacology intelligence prototype with a controlled commerce layer. It is designed to communicate risk, uncertainty, and source quality instead of pretending that missing data means safety.

## System Behavior Philosophy

- Safety and transparency come before feature breadth.
- Absence of data does not mean absence of risk.
- Curated data outranks inferred or external data.
- Partial data is always low confidence.
- Internal errors are handled privately and shown to users as safe fallback states.

## Architecture

```text
app/
  core/       shared infrastructure, response contract, risk rules, validation, cache/session helpers
  science/    drug profiles, interactions, toxicity interpretation, search suggestions
  commerce/   products and science-enriched product detail responses
  interface/  routes, templates, CSS, and browser-facing behavior
scripts/      seed data and optional external fetch-normalize tools
tests/        response contract, fallback, cache, search, session, and smoke tests
```

Routes stay thin. Services own logic. Models only describe database structure.

## Mandatory Service Contract

Route-facing services must return this shape through `make_response`:

```json
{
  "status": "ok | not_found | partial | error",
  "data": {},
  "meta": {
    "source": "curated | pubchem | openfda | mixed | unavailable",
    "confidence": "high | medium | low | unknown",
    "data_note": "optional explanation"
  }
}
```

Rules:

- Services do not return raw response dictionaries.
- `partial` always becomes `confidence: low`.
- Unknown interaction text comes from `unknown_interaction()`.
- Risk logic lives only in `app/core/risk.py`.
- Templates guard on `res.status` before reading `res.data`.

## Risk Rules

- `high`: severe/high interaction or high toxicity.
- `moderate`: moderate interaction or half-life above 24 hours.
- `low`: no major flags in the curated dataset.
- `unknown`: insufficient data.

Unknown does not mean safe. The UI uses: `No known interaction. Data may be limited.`

## Cache And Session Rules

- Cache type: `SimpleCache`.
- TTL: 300 seconds.
- Cache only responses where `status == "ok"` and confidence is `high` or `medium`.
- Seed/data update scripts clear the cache.
- Session stores only `{ "recent_drugs": [str] }`, newest first, max 5.
- Store availability uses `{ "delivery_location": { "city": str, "pincode": str, "scope": "manual_approximate" } }`.
- Delivery location is manual, approximate, session-only, and used only to estimate availability/delivery.
- The app does not request browser GPS, latitude/longitude, or live location in v1.
- Do not store medical history, interaction results, precise location, or other sensitive user data in session/cookies.

## Location And Availability

Pharmacore v1 does not track live location. Store and product pages ask for an optional city or 6-digit pincode so the app can show an availability estimate.

Rules:

- Manual city/pincode only.
- No browser geolocation permission requests.
- No latitude/longitude fields.
- No database persistence for location.
- Privacy text is shown in the UI: `Location is used only to estimate availability/delivery.`

## Data Source Strategy

The default source of truth is curated seed data in `scripts/seed_data.py`.

Optional enrichment scripts are available:

- `scripts/fetch_pubchem.py`: PubChem chemical identity/properties.
- `scripts/fetch_openfda.py`: openFDA label-derived safety snippets.
- `scripts/normalize_data.py`: normalization layer for optional external payloads.

External data must be normalized before use. Raw API payloads must not reach services or templates.

## Setup

From `C:\Users\imman\OneDrive\Documents\New project`:

```powershell
py -m pip install -r .\pharmacore\requirements.txt
py -m pharmacore.scripts.seed_data
py -m pharmacore.run
```

Open `http://127.0.0.1:5000`.

You can also double-click:

```text
start_pharmacore.bat
```

## Tests

```powershell
py -m pytest .\pharmacore\tests
```

Smoke targets:

- `/`
- `/drug/ibuprofen`
- `/interactions/`
- `/store/`
- `/store/product/1`
- `/search/suggest?q=ibu`

## Current Non-Goals

- No ML interaction prediction.
- No heavy AI layer.
- No microservices.
- No real payments.
- No auth/admin dashboard in this pass.
- No live GPS tracking.
- No large dataset expansion before the contract and fallback layer stay stable.

## Disclaimer

Pharmacore is for educational use only. It is not medical advice and must not be used for clinical decisions.
