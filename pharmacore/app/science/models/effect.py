"""Effect data model for therapeutic and adverse drug effects."""

from ...core.extensions import db


class Effect(db.Model):
    """Single therapeutic or adverse effect linked to a drug."""

    __tablename__ = "effects"

    id = db.Column(db.Integer, primary_key=True)
    drug_id = db.Column(db.Integer, db.ForeignKey("drugs.id"), nullable=False, index=True)
    effect_type = db.Column(db.String(20), nullable=False)  # therapeutic | adverse
    description = db.Column(db.Text, nullable=False)
