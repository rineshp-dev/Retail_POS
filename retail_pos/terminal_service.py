"""Local service foundation for a browser POS terminal.

Run this service on every cashier PC. The browser UI on that PC talks to
localhost, allowing the terminal to use its own SQLite database even when
the central server is unreachable. Production deployment must use Waitress,
an origin allow-list, CSRF protection and a provisioned device credential.
"""
from __future__ import annotations

from flask import Flask, jsonify
from retail_pos.local_database import database_path, initialise_local_database

app = Flask(__name__)
TERMINAL_ID: str | None = None


@app.before_request
def ensure_terminal_database() -> None:
    global TERMINAL_ID
    if TERMINAL_ID is None:
        TERMINAL_ID = initialise_local_database()


@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "Retail POS local terminal",
        "terminal_id": TERMINAL_ID,
        "database": str(database_path()),
        "sync": "not_connected",
    })


if __name__ == "__main__":
    # Localhost only: this service is for the browser on this same computer.
    app.run(host="127.0.0.1", port=8765, debug=False)
