"""Admin-lite internal routes for basic drug management."""

from flask import Blueprint, request, jsonify
from ...core.extensions import db
from ...core.response import make_response
from ...science.models.drug import Drug
from ...core.logging import log_event

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

@admin_bp.route("/add_drug", methods=["POST"])
def add_drug():
    """Internal endpoint to add a new drug record."""
    data = request.get_json()
    if not data or "name" not in data:
        return jsonify({"error": "Missing drug name"}), 400
    
    try:
        new_drug = Drug(
            name=data["name"],
            drug_class=data.get("drug_class"),
            mechanism_of_action=data.get("mechanism_of_action"),
            half_life_hours=data.get("half_life_hours"),
            toxicity_level=data.get("toxicity_level")
        )
        db.session.add(new_drug)
        db.session.commit()
        log_event("admin_add_drug", {"name": data["name"]})
        return make_response("ok", data={"id": new_drug.id})
    except Exception as e:
        db.session.rollback()
        return make_response("error", note=str(e))

@admin_bp.route("/edit_drug/<int:drug_id>", methods=["POST"])
def edit_drug(drug_id):
    """Internal endpoint to update an existing drug record."""
    data = request.get_json()
    drug = db.session.get(Drug, drug_id)
    if not drug:
        return make_response("not_found")
    
    try:
        if "drug_class" in data: drug.drug_class = data["drug_class"]
        if "mechanism_of_action" in data: drug.mechanism_of_action = data["mechanism_of_action"]
        if "half_life_hours" in data: drug.half_life_hours = data["half_life_hours"]
        if "toxicity_level" in data: drug.toxicity_level = data["toxicity_level"]
        
        db.session.commit()
        log_event("admin_edit_drug", {"id": drug_id})
        return make_response("ok")
    except Exception as e:
        db.session.rollback()
        return make_response("error", note=str(e))
