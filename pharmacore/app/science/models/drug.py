"""Drug data model for the science district."""

from ...core.extensions import db


class Drug(db.Model):
    """Structured pharmacology record used by profiles and products."""

    __tablename__ = "drugs"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    drug_class = db.Column(db.String(100), nullable=True)
    mechanism_of_action = db.Column(db.Text, nullable=True)
    indications = db.Column(db.Text, nullable=True)
    bioavailability = db.Column(db.Float, nullable=True)
    half_life_hours = db.Column(db.Float, nullable=True)
    metabolism = db.Column(db.String(100), nullable=True)
    excretion = db.Column(db.String(100), nullable=True)
    common_side_effects = db.Column(db.Text, nullable=True)
    serious_adverse_effects = db.Column(db.Text, nullable=True)
    toxicity_level = db.Column(db.String(50), nullable=True)
    toxicity_notes = db.Column(db.Text, nullable=True)
    source = db.Column(db.String(50), nullable=False, default="curated")
    data_version = db.Column(db.String(50), nullable=False, default="v1_seed")
    source_url = db.Column(db.Text, nullable=True)
