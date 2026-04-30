"""Product service for commerce data and science enrichment."""

from ...core.extensions import db
from ...core.response import make_response
from ..models.product import Product
from ...science.services.drug_service import get_drug_profile_by_id


def _product_to_payload(product: Product) -> dict:
    """Convert a product model into template/API-safe data."""
    return {
        "id": product.id,
        "drug_id": product.drug_id,
        "brand_name": product.brand_name,
        "description": product.description,
        "price_inr": product.price_inr,
        "stock": product.stock,
        "category": product.category,
        "sub_category": product.sub_category,
        "status": product.status,
        "image_url": product.image_url,
    }


def get_product(product_id: int) -> Product | None:
    """Return a product model for internal service use."""
    return db.session.get(Product, product_id)


def list_products(category: str = None, sort_by: str = None) -> dict:
    """Return products with optional filtering and sorting."""
    try:
        query = Product.query
        
        if category and category != "All":
            query = query.filter(Product.category == category)
            
        if sort_by == "price_low":
            query = query.order_by(Product.price_inr.asc())
        elif sort_by == "price_high":
            query = query.order_by(Product.price_inr.desc())
        else:
            query = query.order_by(Product.id.asc())
            
        products = query.all()
        return make_response(
            "ok",
            data={"products": [_product_to_payload(product) for product in products]},
            source="curated",
            confidence="high",
        )
    except Exception:
        return make_response("error", note="Unexpected internal error")


def get_product_detail(product_id: int) -> dict:
    """Return a product and its linked drug profile when available."""
    try:
        product = get_product(product_id)
        if not product:
            return make_response("not_found", note="Product not found.")

        drug_profile = None
        if product.drug_id:
            drug_profile = get_drug_profile_by_id(product.drug_id)
            
        data = {
            "product": _product_to_payload(product),
            "drug_profile": drug_profile,
        }

        if not drug_profile or drug_profile["status"] != "ok":
            return make_response(
                "partial",
                data=data,
                source="curated",
                note="Scientific data unavailable for this product." if drug_profile else "Not a drug product.",
            )

        return make_response(
            "ok",
            data=data,
            source="curated",
            confidence="high",
        )
    except Exception:
        return make_response("error", note="Unexpected internal error")
