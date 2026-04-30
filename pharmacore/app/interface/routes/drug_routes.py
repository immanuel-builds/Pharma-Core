"""Drug interface routes."""

from flask import Blueprint, render_template

from ...core.session import add_recent_drug
from ...science.services.drug_service import get_drug_profile

drug_bp = Blueprint("drug", __name__, url_prefix="/drug")


@drug_bp.route("/<name>")
def detail(name: str):
    """Render a guarded drug profile response."""
    response = get_drug_profile(name)
    if response["status"] in ("ok", "partial"):
        add_recent_drug(response["data"]["drug"]["name"])

    status_code = 404 if response["status"] == "not_found" else 200
    return render_template("drug_detail.html", res=response), status_code
