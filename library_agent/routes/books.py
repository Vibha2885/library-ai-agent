"""
Books routes — browse and book detail pages.
"""
from flask import Blueprint, render_template, abort
from modules.library_data import get_all_books, get_book_by_id, search_books
from modules.student_profile import add_to_history

books_bp = Blueprint("books", __name__)


@books_bp.route("/")
def browse():
    books = get_all_books()
    return render_template("books.html", books=books)


@books_bp.route("/<book_id>")
def detail(book_id: str):
    book = get_book_by_id(book_id)
    if not book:
        abort(404)
    add_to_history(book)
    related = search_books(subject=book["subjects"][0] if book.get("subjects") else "")
    related = [b for b in related if b["id"] != book_id][:4]
    return render_template("book_detail.html", book=book, related=related)
