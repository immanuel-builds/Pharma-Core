"""Interaction checker interface routes."""

from flask import Blueprint, jsonify, render_template, request

from ...science.services.interaction_service import check_interaction_by_names

interaction_bp = Blueprint("interactions", __name__, url_prefix="/interactions")


@interaction_bp.route("/")
def page():
    """Render the interaction checker page."""
    return render_template("interaction_checker.html")


@interaction_bp.route("/check", methods=["POST"])
def check():
    """Return a standardized interaction analysis response."""
    data = request.get_json(silent=True) or {}
    response = check_interaction_by_names(data.get("drug_a"), data.get("drug_b"))
    status_code = 400 if response["status"] in {"error", "not_found"} else 200
    return jsonify(response), status_code
