"""Diagnostics models for Lab Tests."""

from ..core.extensions import db


class LabTest(db.Model):
    """Available diagnostic tests."""

    __tablename__ = "lab_tests"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50)) # Hematology, Radiology, etc.
    is_new = db.Column(db.Boolean, default=False)
