"""Product model for the commerce district."""

from ...core.extensions import db


class Product(db.Model):
    """Sellable product, optionally linked to a scientific drug record."""

    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    drug_id = db.Column(db.Integer, db.ForeignKey("drugs.id"), nullable=True, index=True)
    brand_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price_inr = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    
    # E-commerce fields
    category = db.Column(db.String(50), nullable=False, default="General")
    sub_category = db.Column(db.String(50))
    status = db.Column(db.String(20), default="in_stock") # in_stock, out_of_stock, coming_soon, pre_order
    image_url = db.Column(db.String(255))
    
    # Relationships
    drug = db.relationship("Drug", backref="products")
