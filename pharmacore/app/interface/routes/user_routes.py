"""User-centric routes for orders, wallet, and records."""

from flask import Blueprint, render_template
from flask_login import login_required, current_user
from ...core.response import make_response

user_bp = Blueprint("user", __name__, url_prefix="/account")

@user_bp.route("/orders")
@login_required
def orders():
    """Display user order history."""
    return render_template("user/orders.html", res=make_response("ok", data={"orders": current_user.orders}))

@user_bp.route("/wallet")
@login_required
def wallet():
    """Display user wallet and balance."""
    return render_template("user/wallet.html", res=make_response("ok", data={"wallet": current_user.wallet}))

@user_bp.route("/records")
@login_required
def records():
    """Display digital health records."""
    return render_template("user/records.html", res=make_response("ok"))

@user_bp.route("/settings")
@login_required
def settings():
    """User account settings."""
    return render_template("user/settings.html", res=make_response("ok"))
