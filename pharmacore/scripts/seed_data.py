"""Seed the local Pharmacore SQLite database with curated v1 data."""

from pharmacore.app import create_app
from pharmacore.app.commerce.models.product import Product
from pharmacore.app.core.extensions import cache, db
from pharmacore.app.science.models.drug import Drug
from pharmacore.app.science.models.interaction import Interaction
from pharmacore.app.diagnostics.models import LabTest


def upsert_drug(**kwargs) -> Drug:
    """Create or update a curated drug row by name."""
    kwargs.setdefault("source", "curated")
    kwargs.setdefault("data_version", "v1_seed")

    drug = Drug.query.filter_by(name=kwargs["name"]).first()
    if drug:
        for key, value in kwargs.items():
            setattr(drug, key, value)
        return drug

    drug = Drug(**kwargs)
    db.session.add(drug)
    return drug


def seed() -> None:
    """Load the curated baseline dataset and clear stale cached responses."""
    db.create_all()

    # --- 1. CORE SUBSTANCES ---
    ibu = upsert_drug(name="ibuprofen", drug_class="NSAID", mechanism_of_action="COX inhibition", toxicity_level="moderate")
    par = upsert_drug(name="paracetamol", drug_class="Analgesic", mechanism_of_action="Central COX inhibition", toxicity_level="high")
    met = upsert_drug(name="metformin", drug_class="Biguanide", mechanism_of_action="AMPK activation", toxicity_level="moderate")
    amo = upsert_drug(name="amoxicillin", drug_class="Antibiotic", mechanism_of_action="Cell wall inhibition", toxicity_level="low")
    ate = upsert_drug(name="atenolol", drug_class="Beta-blocker", mechanism_of_action="Beta-1 antagonism", toxicity_level="high")

    db.session.flush()

    # --- 2. THE 7 PHARMACY ZONES ---
    Product.query.delete()
    
    products = [
        Product(drug_id=amo.id, brand_name="Amox-Clav 625", description="Broad-spectrum antibiotic. Requires doctor's prescription.", price_inr=210, stock=20, category="Prescription", status="in_stock"),
        Product(drug_id=ate.id, brand_name="Tenormin 50mg", description="Beta-blocker for hypertension management.", price_inr=155, stock=15, category="Prescription", status="in_stock"),
        Product(drug_id=ibu.id, brand_name="Advil Rapid", description="Fast pain and fever relief.", price_inr=99, stock=100, category="OTC", status="in_stock"),
        Product(drug_id=par.id, brand_name="Crocin 650", description="Relief from fever and body pain.", price_inr=45, stock=250, category="OTC", status="in_stock"),
        Product(brand_name="DermaClean Face Wash", description="Gentle foaming cleanser for sensitive skin.", price_inr=350, stock=40, category="Personal Care", status="in_stock"),
        Product(brand_name="Mega-C 1000mg", description="High-potency Vitamin C for immunity.", price_inr=550, stock=60, category="Supplements", status="in_stock"),
        Product(brand_name="Omron BP Monitor", description="Clinically validated blood pressure monitor.", price_inr=2850, stock=8, category="Devices", status="in_stock"),
        Product(brand_name="GentleTouch Diapers", description="Ultra-soft diapers for newborn skin.", price_inr=850, stock=45, category="Baby Care", status="in_stock"),
        Product(brand_name="Himalaya Ashvagandha", description="Stress relief and energy booster.", price_inr=220, stock=70, category="Ayurvedic", status="in_stock"),
    ]
    
    db.session.add_all(products)

    # --- 3. LAB TESTS (New) ---
    LabTest.query.delete()
    tests = [
        LabTest(name="Complete Blood Count (CBC)", description="Measures red/white blood cells and platelets.", price=499, category="Hematology", is_new=True),
        LabTest(name="Thyroid Profile", description="T3, T4, and TSH test for thyroid function.", price=850, category="Hormones"),
        LabTest(name="Diabetes Screen", description="HbA1c and Fasting Blood Sugar test.", price=599, category="General", is_new=True),
        LabTest(name="Full Body Health Check", description="Comprehensive screening covering 60+ parameters.", price=2999, category="Wellness"),
    ]
    db.session.add_all(tests)

    db.session.commit()
    cache.clear()


def main() -> None:
    """Run the seed process inside the Flask app context."""
    app = create_app()
    with app.app_context():
        seed()
    print("Seed complete. Dashboard Districts Functional.")


if __name__ == "__main__":
    main()
