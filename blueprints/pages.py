"""Pages blueprint for CineMatch v2 UI views (dashboard, lists, history, collections, analytics, api-docs)."""

from flask import Blueprint, abort, render_template
from flask_login import current_user, login_required


pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/dashboard")
@login_required
def dashboard_page():
    return render_template("dashboard.html", page_title="Cinema Dashboard")


@pages_bp.get("/lists")
@login_required
def lists_page():
    return render_template("lists.html", page_title="Favorites & Lists")


@pages_bp.get("/history")
@login_required
def history_page():
    return render_template("history.html", page_title="Viewing & Recommendation History")


@pages_bp.get("/collections")
def collections_page():
    return render_template("collections.html", page_title="Curated Collections")


@pages_bp.get("/admin/analytics")
@login_required
def admin_analytics_page():
    if not current_user.is_admin:
        abort(403)
    return render_template("analytics.html", page_title="Admin Analytics")


@pages_bp.get("/api-docs")
def api_docs_page():
    return render_template("api_docs.html", page_title="API Reference")
