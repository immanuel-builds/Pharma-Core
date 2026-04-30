"""Store interface routes."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ...commerce.services.location_service import (
    get_location_status,
    remove_location,
    save_location,
)
from ...commerce.services.product_service import get_product_detail, list_products

store_bp = Blueprint("store", __name__, url_prefix="/store")


@store_bp.route("/")
def index():
    """Render the product list with filtering and sorting."""
    category = request.args.get("category", "All")
    sort_by = request.args.get("sort", "default")
    
    response = list_products(category=category, sort_by=sort_by)
    location_res = get_location_status()
    
    return render_template("store.html", 
                         res=response, 
                         location_res=location_res, 
                         active_category=category,
                         active_sort=sort_by)


@store_bp.route("/product/<int:product_id>")
def product(product_id: int):
    """Render a product with linked science data when available."""
    response = get_product_detail(product_id)
    location_res = get_location_status()
    status_code = 404 if response["status"] == "not_found" else 200
    return render_template("product_detail.html", res=response, location_res=location_res), status_code


@store_bp.route("/location", methods=["POST"])
def location():
    """Save a manual city/pincode for availability estimates only."""
    response = save_location(request.form.get("city"), request.form.get("pincode"))
    if response["status"] == "error":
        flash(response["meta"]["data_note"] or "Unable to update availability location.")
    else:
        flash("Availability location updated.")
    next_url = request.form.get("next") or url_for("store.index")
    return redirect(next_url)


@store_bp.route("/location/clear", methods=["POST"])
def clear_location():
    """Clear the manual availability location from session."""
    remove_location()
    flash("Availability location cleared.")
    next_url = request.form.get("next") or url_for("store.index")
    return redirect(next_url)
