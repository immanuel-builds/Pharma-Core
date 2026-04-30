"""Wallet model for user balance and credits."""

from ...core.extensions import db


class Wallet(db.Model):
    """User digital wallet for the Pharmacore system."""

    __tablename__ = "wallets"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    balance = db.Column(db.Float, default=0.0)
    currency = db.Column(db.String(3), default="INR")
    
    user = db.relationship("User", backref=db.backref("wallet", uselist=False))
