"""Interaction data model for known drug-pair risks."""

from ...core.extensions import db


class Interaction(db.Model):
    """Curated interaction between two drugs."""

    __tablename__ = "interactions"

    id = db.Column(db.Integer, primary_key=True)
    drug_a_id = db.Column(db.Integer, db.ForeignKey("drugs.id"), nullable=False, index=True)
    drug_b_id = db.Column(db.Integer, db.ForeignKey("drugs.id"), nullable=False, index=True)
    severity = db.Column(db.String(50), nullable=False, default="none")
    mechanism = db.Column(db.Text, nullable=True)
    clinical_effect = db.Column(db.Text, nullable=True)
    source = db.Column(db.String(50), nullable=False, default="curated")
    data_version = db.Column(db.String(50), nullable=False, default="v1_seed")
    source_url = db.Column(db.Text, nullable=True)
