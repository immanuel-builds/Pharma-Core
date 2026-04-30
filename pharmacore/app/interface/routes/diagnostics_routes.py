"""Diagnostic and lab test routes."""

from flask import Blueprint, render_template
from ...core.response import make_response
from ...diagnostics.models import LabTest

diag_bp = Blueprint("diagnostics", __name__, url_prefix="/diagnostics")

@diag_bp.route("/tests")
def tests():
    """Display available lab tests."""
    tests = LabTest.query.all()
    return render_template("diagnostics/tests.html", res=make_response("ok", data={"tests": tests}))
