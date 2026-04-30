"""Contract, fallback, and smoke tests for Pharmacore."""

from types import SimpleNamespace

from pharmacore.app.commerce.models.product import Product
from pharmacore.app.commerce.services.location_service import get_location_status, save_location
from pharmacore.app.commerce.services.product_service import get_product_detail, list_products
from pharmacore.app.core.cache_utils import cacheable
from pharmacore.app.core.extensions import cache, db
from pharmacore.app.core.response import make_response
from pharmacore.app.core.risk import build_risk_summary, compute_risk_level, unknown_interaction
from pharmacore.app.science.models.drug import Drug
from pharmacore.app.science.services.drug_service import get_drug_profile
from pharmacore.app.science.services.interaction_service import check_interaction_by_names
from pharmacore.app.science.services.search_service import suggest_drugs
from pharmacore.scripts.seed_data import seed
from pharmacore.tests.conftest import assert_contract


def test_route_facing_services_follow_contract(app):
    """Every route-facing service returns the required response structure."""
    with app.app_context():
        responses = [
            get_drug_profile("ibuprofen"),
            check_interaction_by_names("ibuprofen", "warfarin"),
            list_products(),
            get_product_detail(1),
            suggest_drugs("ibu"),
        ]

    for response in responses:
        assert_contract(response)


def test_make_response_forces_partial_low_confidence():
    """Partial responses cannot claim high confidence."""
    response = make_response("partial", confidence="high")

    assert response["meta"]["confidence"] == "low"


def test_unknown_interaction_payload_is_canonical():
    """Unknown interaction wording stays centralized."""
    payload = unknown_interaction()

    assert payload["severity"] == "unknown"
    assert payload["confidence"] == "unknown"
    assert payload["data_note"] == "No known interaction. Data may be limited."


def test_risk_levels_are_deterministic():
    """Risk computation follows the central rules."""
    low_drug = SimpleNamespace(toxicity_level="low", half_life_hours=2)
    high_toxicity = SimpleNamespace(toxicity_level="high", half_life_hours=2)
    long_half_life = SimpleNamespace(toxicity_level="low", half_life_hours=30)

    assert compute_risk_level(None, []) == "unknown"
    assert compute_risk_level(low_drug, [{"severity": "high"}]) == "high"
    assert compute_risk_level(high_toxicity, []) == "high"
    assert compute_risk_level(long_half_life, []) == "moderate"
    assert compute_risk_level(low_drug, [{"severity": "moderate"}]) == "moderate"
    assert compute_risk_level(low_drug, []) == "low"
    assert build_risk_summary(None, []) == ["Insufficient data to assess risk."]


def test_interaction_fallback_is_honest(app):
    """No known interaction must not be framed as no risk."""
    with app.app_context():
        response = check_interaction_by_names("ibuprofen", "paracetamol")

    assert_contract(response)
    assert response["status"] == "ok"
    assert response["data"]["interaction"]["severity"] == "unknown"
    assert response["meta"]["confidence"] == "unknown"
    assert "Data may be limited" in response["meta"]["data_note"]


def test_missing_product_drug_link_returns_partial(app):
    """Products with broken science links render as partial, not crashes."""
    with app.app_context():
        product = Product(drug_id=999, brand_name="Broken Link", price_inr=1, stock=1)
        db.session.add(product)
        db.session.commit()

        response = get_product_detail(product.id)

    assert_contract(response)
    assert response["status"] == "partial"
    assert response["meta"]["confidence"] == "low"


def test_cache_safety_and_seed_clear(app):
    """Only complete confident responses are cacheable, and seed clears cache."""
    assert cacheable(make_response("ok", confidence="high"))
    assert cacheable(make_response("ok", confidence="medium"))
    assert not cacheable(make_response("ok", confidence="low"))
    assert not cacheable(make_response("partial", confidence="high"))
    assert not cacheable(make_response("error"))
    assert not cacheable(make_response("not_found"))

    with app.app_context():
        cache.set("manual-test-key", {"value": True}, timeout=300)
        seed()
        assert cache.get("manual-test-key") is None


def test_search_normalization_limit_and_order(app):
    """Search suggestions normalize input and prefer startswith matches."""
    with app.app_context():
        db.session.add(
            Drug(
                name="alphafoo",
                drug_class="Test",
                mechanism_of_action="Test mechanism",
                half_life_hours=1,
                metabolism="Test",
                toxicity_level="low",
            )
        )
        db.session.add(
            Drug(
                name="fooalpha",
                drug_class="Test",
                mechanism_of_action="Test mechanism",
                half_life_hours=1,
                metabolism="Test",
                toxicity_level="low",
            )
        )
        db.session.commit()
        cache.clear()

        short_response = suggest_drugs("i")
        ordered_response = suggest_drugs(" FOO ")

    assert short_response["data"]["suggestions"] == []
    names = [item["name"] for item in ordered_response["data"]["suggestions"]]
    assert names.index("fooalpha") < names.index("alphafoo")
    assert len(names) <= 8
    assert {"name", "type", "label"} <= set(ordered_response["data"]["suggestions"][0])


def test_recent_drugs_session_is_bounded(client):
    """Recent drug session storage is non-sensitive, bounded, and de-duplicated."""
    for name in ["ibuprofen", "warfarin", "metformin", "amoxicillin", "paracetamol", "ibuprofen"]:
        client.get(f"/drug/{name}")

    with client.session_transaction() as session:
        assert set(session.keys()) == {"recent_drugs"}
        assert session["recent_drugs"][0] == "ibuprofen"
        assert len(session["recent_drugs"]) == 5
        assert len(session["recent_drugs"]) == len(set(session["recent_drugs"]))


def test_manual_location_is_approximate_and_session_only(client):
    """Manual availability location is bounded to session and avoids GPS state."""
    response = client.post(
        "/store/location",
        data={"city": "Pune", "pincode": "411001", "next": "/store/"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Location is used only to estimate availability/delivery" in response.data

    with client.session_transaction() as session:
        assert "delivery_location" in session
        assert session["delivery_location"] == {
            "city": "Pune",
            "pincode": "411001",
            "scope": "manual_approximate",
        }
        assert "gps" not in session
        assert "latitude" not in session
        assert "longitude" not in session


def test_invalid_manual_location_does_not_store(client):
    """Invalid pincode input is rejected without storing location."""
    response = client.post(
        "/store/location",
        data={"city": "Pune", "pincode": "abc", "next": "/store/"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Pincode must be 6 digits" in response.data

    with client.session_transaction() as session:
        assert "delivery_location" not in session


def test_location_service_contract(app):
    """Location service responses follow the standard contract."""
    with app.test_request_context("/store/"):
        empty_response = get_location_status()
        saved_response = save_location("Delhi", "")

    assert_contract(empty_response)
    assert_contract(saved_response)
    assert empty_response["status"] == "partial"
    assert empty_response["meta"]["confidence"] == "low"
    assert saved_response["status"] == "ok"
    assert saved_response["meta"]["source"] == "manual"
    assert saved_response["meta"]["confidence"] == "medium"


def test_smoke_routes(client):
    """Core routes render or respond without crashing."""
    assert client.get("/").status_code == 200
    assert client.get("/drug/ibuprofen").status_code == 200
    assert client.get("/interactions/").status_code == 200
    assert client.get("/store/").status_code == 200
    assert client.get("/store/product/1").status_code == 200

    response = client.get("/search/suggest?q=ibu")
    assert response.status_code == 200
    assert_contract(response.get_json())
