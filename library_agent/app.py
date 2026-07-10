"""
Library AI Agent — Flask Application Entry Point
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# ── Load .env ────────────────────────────────────────────────────
# Search for .env starting from this file's directory, then walk up.
# This ensures it works whether you run `python app.py` from inside
# library_agent/ or from the parent directory.
_here = Path(__file__).resolve().parent
for _candidate in [_here / ".env", _here.parent / ".env"]:
    if _candidate.exists():
        load_dotenv(_candidate)
        break

from flask import Flask
from routes.main import main_bp
from routes.api import api_bp
from routes.books import books_bp


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # ── Security ──────────────────────────────────────────────────
    app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-in-production")

    # ── Register Blueprints ───────────────────────────────────────
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(books_bp, url_prefix="/books")

    # ── Context Processor: inject agent name into all templates ──
    @app.context_processor
    def inject_globals():
        from modules.agent_instructions import AGENT_NAME
        return {"agent_name": AGENT_NAME}

    return app


if __name__ == "__main__":
    app = create_app()
    debug = os.environ.get("FLASK_DEBUG", "True").lower() in ("true", "1")
    app.run(debug=debug, host="0.0.0.0", port=5000)
