"""
Library data manager — loads, searches, and manages the book catalogue.
"""
import json
import os
from typing import Optional

_BOOKS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "library_books.json")
_books_cache: Optional[list] = None


def _load_books() -> list:
    global _books_cache
    if _books_cache is None:
        with open(_BOOKS_PATH, "r", encoding="utf-8") as f:
            _books_cache = json.load(f)
    return _books_cache


def get_all_books() -> list:
    return _load_books()


def get_book_by_id(book_id: str) -> Optional[dict]:
    return next((b for b in _load_books() if b["id"] == book_id), None)


def search_books(query: str = "", subject: str = "", course: str = "",
                 semester: int = 0, difficulty: str = "",
                 available_only: bool = False) -> list:
    books = _load_books()
    q = query.lower()
    results = []

    for book in books:
        # Text search across title, authors, tags, description, subjects
        if q:
            haystack = " ".join([
                book["title"],
                " ".join(book["authors"]),
                " ".join(book.get("tags", [])),
                book.get("description", ""),
                " ".join(book.get("subjects", [])),
            ]).lower()
            if q not in haystack:
                continue

        if subject and subject.lower() not in " ".join(book.get("subjects", [])).lower():
            continue

        if course and course.lower() not in " ".join(book.get("courses", [])).lower():
            continue

        if semester and semester not in book.get("semesters", []):
            continue

        if difficulty and difficulty.lower() != book.get("difficulty", "").lower():
            continue

        if available_only and book.get("available_copies", 0) == 0:
            continue

        results.append(book)

    return results


def get_dashboard_stats() -> dict:
    books = _load_books()
    total = len(books)
    available = sum(1 for b in books if b.get("available_copies", 0) > 0)
    total_copies = sum(b.get("total_copies", 0) for b in books)
    borrowed = total_copies - sum(b.get("available_copies", 0) for b in books)

    categories = {}
    for b in books:
        cat = b.get("category", "Other")
        categories[cat] = categories.get(cat, 0) + 1

    subjects = {}
    for b in books:
        for s in b.get("subjects", [])[:1]:  # primary subject
            subjects[s] = subjects.get(s, 0) + 1

    return {
        "total_titles": total,
        "available_titles": available,
        "total_copies": total_copies,
        "borrowed_copies": borrowed,
        "categories": categories,
        "top_subjects": dict(sorted(subjects.items(), key=lambda x: -x[1])[:6]),
    }


def reserve_book(book_id: str, student_name: str) -> dict:
    """Simulate a book reservation (in-memory only)."""
    books = _load_books()
    for book in books:
        if book["id"] == book_id:
            if book.get("available_copies", 0) > 0:
                book["available_copies"] -= 1
                if student_name not in book.get("reserved_by", []):
                    book.setdefault("reserved_by", []).append(student_name)
                return {"success": True, "message": f"'{book['title']}' reserved successfully!"}
            else:
                # Add to waitlist
                waitlist = book.setdefault("reserved_by", [])
                if student_name not in waitlist:
                    waitlist.append(student_name)
                    return {"success": False, "message": f"No copies available. Added '{student_name}' to waitlist (position {len(waitlist)})."}
                else:
                    return {"success": False, "message": "You are already on the waitlist for this book."}
    return {"success": False, "message": "Book not found."}


def get_book_catalogue_summary() -> str:
    """Returns a compact text summary of the catalogue for the AI context."""
    books = _load_books()
    lines = ["Available books in the library catalogue:"]
    for b in books:
        avail = f"{b.get('available_copies', 0)}/{b.get('total_copies', 0)} copies"
        lines.append(
            f"- [{b['id']}] \"{b['title']}\" by {', '.join(b['authors'][:2])} "
            f"({b.get('year', 'N/A')}) | {', '.join(b.get('subjects', [])[:2])} | "
            f"Semester: {b.get('semesters', [])} | {b.get('difficulty', '')} | {avail}"
        )
    return "\n".join(lines)
