"""
API routes — JSON endpoints consumed by the frontend JavaScript.
"""
import traceback
from flask import Blueprint, request, jsonify, session
from modules.watsonx_client import chat
from modules.agent_instructions import build_system_prompt, AGENT_NAME
from modules.library_data import (
    search_books, get_book_by_id, reserve_book,
    get_book_catalogue_summary,
)
from modules.student_profile import (
    get_profile, save_profile,
    get_conversation, add_message, clear_conversation,
    get_reading_history, get_reservations, add_reservation, remove_reservation,
)

api_bp = Blueprint("api", __name__)


# ── Chat ──────────────────────────────────────────────────────────

@api_bp.route("/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    # Persist user message
    add_message("user", user_message)

    # Build context-aware system prompt
    library_ctx = get_book_catalogue_summary()
    profile = get_profile()
    profile_ctx = ""
    if profile.get("name"):
        profile_ctx = (
            f"\nStudent context: Name={profile['name']}, "
            f"Course={profile.get('course', 'N/A')}, "
            f"Semester={profile.get('semester', 'N/A')}, "
            f"Branch={profile.get('branch', 'N/A')}, "
            f"Interests={', '.join(profile.get('interests', []))}."
        )
    system_prompt = build_system_prompt(library_ctx + profile_ctx)

    # Get conversation history for context
    conversation = get_conversation()
    # exclude the last user message (already included via get_conversation)
    messages = conversation

    try:
        reply = chat(messages, system_prompt)
        add_message("assistant", reply)
        return jsonify({"reply": reply, "agent": AGENT_NAME})
    except Exception as exc:
        traceback.print_exc()
        return jsonify({"error": f"AI service error: {str(exc)}"}), 500


@api_bp.route("/chat/clear", methods=["POST"])
def clear_chat():
    clear_conversation()
    return jsonify({"status": "cleared"})


@api_bp.route("/chat/history", methods=["GET"])
def chat_history():
    return jsonify({"history": get_conversation()})


# ── Book Search ────────────────────────────────────────────────────

@api_bp.route("/books/search", methods=["GET"])
def api_search():
    query = request.args.get("q", "")
    subject = request.args.get("subject", "")
    course = request.args.get("course", "")
    semester = request.args.get("semester", 0, type=int)
    difficulty = request.args.get("difficulty", "")
    available_only = request.args.get("available_only", "false").lower() == "true"

    results = search_books(
        query=query, subject=subject, course=course,
        semester=semester, difficulty=difficulty,
        available_only=available_only,
    )
    return jsonify({"results": results, "count": len(results)})


# ── Book Reservation ──────────────────────────────────────────────

@api_bp.route("/books/<book_id>/reserve", methods=["POST"])
def api_reserve(book_id: str):
    profile = get_profile()
    student_name = profile.get("name") or "Anonymous Student"
    result = reserve_book(book_id, student_name)
    if result["success"]:
        book = get_book_by_id(book_id)
        if book:
            add_reservation(book)
    return jsonify(result)


@api_bp.route("/books/<book_id>/cancel", methods=["POST"])
def api_cancel_reservation(book_id: str):
    remove_reservation(book_id)
    return jsonify({"status": "cancelled"})


# ── Student Profile ───────────────────────────────────────────────

@api_bp.route("/profile", methods=["GET"])
def api_get_profile():
    return jsonify(get_profile())


@api_bp.route("/profile", methods=["POST"])
def api_save_profile():
    data = request.get_json(silent=True) or {}
    # Sanitize
    allowed = {"name", "roll_number", "course", "semester", "branch", "interests", "study_goals"}
    clean = {k: v for k, v in data.items() if k in allowed}
    if "interests" in clean and isinstance(clean["interests"], str):
        clean["interests"] = [i.strip() for i in clean["interests"].split(",") if i.strip()]
    save_profile(clean)
    return jsonify({"status": "saved", "profile": get_profile()})


# ── Reading History ───────────────────────────────────────────────

@api_bp.route("/history", methods=["GET"])
def api_history():
    return jsonify({"history": get_reading_history()})


# ── Reservations List ─────────────────────────────────────────────

@api_bp.route("/reservations", methods=["GET"])
def api_reservations():
    return jsonify({"reservations": get_reservations()})


# ── AI Book Summary ───────────────────────────────────────────────

@api_bp.route("/books/<book_id>/summary", methods=["POST"])
def api_book_summary(book_id: str):
    book = get_book_by_id(book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404

    prompt_message = (
        f"Please generate a concise academic summary (150-200 words) of the book "
        f'"{book["title"]}" by {", ".join(book["authors"][:2])}. '
        f"Cover: main topics, who should read it, key takeaways, and why it is valuable "
        f"for students studying {', '.join(book.get('subjects', [])[:2])}."
    )

    library_ctx = get_book_catalogue_summary()
    system_prompt = build_system_prompt(library_ctx)

    try:
        summary = chat([{"role": "user", "content": prompt_message}], system_prompt)
        return jsonify({"summary": summary})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# ── AI Study Roadmap ──────────────────────────────────────────────

@api_bp.route("/roadmap", methods=["POST"])
def api_roadmap():
    data = request.get_json(silent=True) or {}
    subject = data.get("subject", "")
    goal = data.get("goal", "")
    weeks = data.get("weeks", 8)

    if not subject:
        return jsonify({"error": "Subject is required"}), 400

    profile = get_profile()
    profile_ctx = f" The student is in {profile.get('course', 'B.Tech')} semester {profile.get('semester', 'N/A')}." if profile.get("course") else ""

    prompt = (
        f"Create a detailed {weeks}-week study roadmap for mastering '{subject}'."
        f"{profile_ctx}"
        + (f" Goal: {goal}." if goal else "")
        + " Include: weekly topics, recommended books from the library, online resources (NPTEL, YouTube), "
          "practice exercises, and milestone checkpoints. Format as a clear numbered list."
    )

    library_ctx = get_book_catalogue_summary()
    system_prompt = build_system_prompt(library_ctx)

    try:
        roadmap = chat([{"role": "user", "content": prompt}], system_prompt)
        return jsonify({"roadmap": roadmap})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500
