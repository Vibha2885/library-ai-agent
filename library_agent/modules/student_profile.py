"""
Session-based student profile and reading history manager.
All data is stored in the Flask session (no database required).
"""
from flask import session
from datetime import datetime


# ── Profile ──────────────────────────────────────────────────────

def get_profile() -> dict:
    return session.get("student_profile", {
        "name": "",
        "roll_number": "",
        "course": "",
        "semester": 0,
        "branch": "",
        "interests": [],
        "study_goals": "",
    })


def save_profile(data: dict) -> None:
    profile = get_profile()
    profile.update(data)
    session["student_profile"] = profile
    session.modified = True


# ── Reading History ───────────────────────────────────────────────

def get_reading_history() -> list:
    return session.get("reading_history", [])


def add_to_history(book: dict) -> None:
    history = get_reading_history()
    # avoid duplicates
    if not any(h["id"] == book["id"] for h in history):
        history.insert(0, {
            "id": book["id"],
            "title": book["title"],
            "authors": book["authors"],
            "viewed_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        })
    session["reading_history"] = history[:20]  # keep last 20
    session.modified = True


# ── Conversation History ──────────────────────────────────────────

def get_conversation() -> list:
    return session.get("conversation", [])


def add_message(role: str, content: str) -> None:
    conv = get_conversation()
    conv.append({"role": role, "content": content})
    session["conversation"] = conv[-30:]  # keep last 30 turns
    session.modified = True


def clear_conversation() -> None:
    session["conversation"] = []
    session.modified = True


# ── Reservations ──────────────────────────────────────────────────

def get_reservations() -> list:
    return session.get("reservations", [])


def add_reservation(book: dict) -> None:
    reservations = get_reservations()
    if not any(r["id"] == book["id"] for r in reservations):
        reservations.append({
            "id": book["id"],
            "title": book["title"],
            "authors": book["authors"],
            "reserved_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "due_date": "",
        })
    session["reservations"] = reservations
    session.modified = True


def remove_reservation(book_id: str) -> None:
    reservations = [r for r in get_reservations() if r["id"] != book_id]
    session["reservations"] = reservations
    session.modified = True
