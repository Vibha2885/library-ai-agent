"""
Main page routes — index, dashboard, profile, reading history.
"""
from flask import Blueprint, render_template
from modules.student_profile import get_profile, get_reading_history, get_reservations
from modules.library_data import get_dashboard_stats

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/chat")
def chat():
    profile = get_profile()
    return render_template("chat.html", profile=profile)


@main_bp.route("/dashboard")
def dashboard():
    stats = get_dashboard_stats()
    profile = get_profile()
    reservations = get_reservations()
    history = get_reading_history()
    return render_template(
        "dashboard.html",
        stats=stats,
        profile=profile,
        reservations=reservations,
        history=history,
    )


@main_bp.route("/profile")
def profile():
    profile_data = get_profile()
    history = get_reading_history()
    reservations = get_reservations()
    return render_template(
        "profile.html",
        profile=profile_data,
        history=history,
        reservations=reservations,
    )


@main_bp.route("/search")
def search():
    profile = get_profile()
    return render_template("search.html", profile=profile)
