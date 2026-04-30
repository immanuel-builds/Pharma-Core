"""Main interface routes for home, search, and suggestions."""

from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for

from ...core.validation import normalize_query
from ...science.services.search_service import suggest_drugs

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Render the product-first landing page."""
    return render_template("landing.html")


@main_bp.route("/dashboard")
def home():
    """Render the starting search surface."""
    return render_template("home.html", recent_drugs=session.get("recent_drugs", []))


@main_bp.route("/search")
def search():
    """Redirect a search query to the matching drug profile route."""
    q = normalize_query(request.args.get("q"))
    if not q:
        return redirect(url_for("main.home"))
    return redirect(url_for("drug.detail", name=q))


@main_bp.route("/search/suggest")
def suggest():
    """Return structured typeahead suggestions."""
    response = suggest_drugs(request.args.get("q"))
    return jsonify(response)


@main_bp.route("/compare")
def compare():
    """Render the drug comparison view."""
    drug1_name = request.args.get("d1")
    drug2_name = request.args.get("d2")
    
    if not drug1_name or not drug2_name:
        return render_template("compare.html", data=None)

    from ...science.services.drug_service import compare_drugs
    comparison = compare_drugs(drug1_name, drug2_name)
    return render_template("compare.html", data=comparison)
