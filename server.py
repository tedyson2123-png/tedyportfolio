"""
server.py – Portfolio Flask admin backend
Routes:
  Auth    POST /api/auth/login | POST /api/auth/logout | GET /api/auth/me
  Profile GET  /api/profile    | PUT  /api/profile      (login_required)
  Projects GET /api/projects   | POST /api/projects     (login_required)
           PUT /api/projects/<id> | DELETE /api/projects/<id> (login_required)
  Messages GET /api/messages   (login_required)
           POST /api/messages  (public, replaces /api/contact)
           PUT /api/messages/<id>/read (login_required)
           DELETE /api/messages/<id>  (login_required)
  Stats   GET  /api/stats       (login_required)
  Files   GET  /api/files       | GET /files/<path>
  Health  GET  /health
"""

import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, g, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from werkzeug.security import check_password_hash, generate_password_hash

# ── Paths & constants ──────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"
DB_PATH    = BASE_DIR / "portfolio.db"
ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
PORT = 5000

# ── App setup ──────────────────────────────────────────────────────────────
app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")
app.config["SECRET_KEY"] = "92a8a18dc207ce0310e00bbb2c5f4dacc75c11694024cff3edfcf70e6791a623"
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

CORS(
    app,
    supports_credentials=True,
    origins=["http://localhost:5000", "*"],
    methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
)

# ── Flask-Login ────────────────────────────────────────────────────────────
login_manager = LoginManager(app)
login_manager.login_view = None  # API; no redirect


class User(UserMixin):
    def __init__(self, user_id: int, username: str):
        self.id = user_id
        self.username = username


@login_manager.user_loader
def load_user(user_id: str):
    row = db_query("SELECT id, username FROM users WHERE id = ?", (int(user_id),), one=True)
    if row:
        return User(row["id"], row["username"])
    return None


@login_manager.unauthorized_handler
def unauthorized():
    return jsonify(error="Authentication required"), 401


# ── SQLite helpers ─────────────────────────────────────────────────────────

def get_db():
    if "db" not in g:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


@app.teardown_appcontext
def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def db_query(sql: str, params=(), one=False):
    cur = get_db().execute(sql, params)
    rows = cur.fetchall()
    return (rows[0] if rows else None) if one else rows


def db_execute(sql: str, params=()):
    conn = get_db()
    cur = conn.execute(sql, params)
    conn.commit()
    return cur


# ── Database init & seed ───────────────────────────────────────────────────

def init_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            stack TEXT,
            live_url TEXT,
            github_url TEXT,
            category TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            subject TEXT,
            message TEXT,
            read INTEGER DEFAULT 0,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS profile (
            id INTEGER PRIMARY KEY,
            name TEXT,
            title TEXT,
            bio TEXT,
            location TEXT,
            email TEXT,
            github TEXT,
            telegram TEXT,
            instagram TEXT,
            portfolio_url TEXT,
            updated_at TEXT
        );
    """)
    conn.commit()

    # Seed only if tables are empty
    now = datetime.now(timezone.utc).isoformat()

    if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            ("admin", generate_password_hash("teddy2024"), now),
        )

    if cur.execute("SELECT COUNT(*) FROM profile").fetchone()[0] == 0:
        cur.execute(
            """INSERT INTO profile
               (id, name, title, bio, location, email, github, telegram, instagram, portfolio_url, updated_at)
               VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "Tewodros Ayalew",
                "Full-Stack Developer & Computer Engineering Student",
                "Computer Engineering student at Bahir Dar University, Ethiopia. "
                "Building full-stack web apps with Python, Flask, PHP, and JavaScript.",
                "Bahir Dar, Ethiopia",
                "tedyson2123@gmail.com",
                "https://github.com/tedyson2123-png",
                "https://t.me/tedyson21",
                "https://www.instagram.com/teddio21",
                "https://tedyson2123-png.github.io/teddy/",
                now,
            ),
        )

    if cur.execute("SELECT COUNT(*) FROM projects").fetchone()[0] == 0:
        projects = [
            (
                "Hotel Management System",
                "Full-featured web application for managing hotel bookings, room availability, "
                "guest check-ins, and billing with an admin dashboard.",
                "PHP,MySQL,HTML/CSS", "", "https://github.com/tedyson2123-png",
                "fullstack", "completed", now,
            ),
            (
                "Library Management System",
                "Catalogue and circulation management system for book discovery, member lending, "
                "and return tracking.",
                "PHP,MySQL,JavaScript", "", "https://github.com/tedyson2123-png",
                "fullstack", "completed", now,
            ),
            (
                "Real-Time Inventory Prototype",
                "24-hour hackathon winner (1st place) tracking stock thresholds, triggering "
                "low-inventory alerts, and logging live transactions.",
                "Node.js,REST API,JavaScript", "", "https://github.com/tedyson2123-png",
                "backend", "completed", now,
            ),
            (
                "Full-Stack Portfolio & API",
                "Responsive portfolio with Python Flask REST backend featuring contact "
                "persistence, secure asset serving, and printable resume.",
                "Python,Flask,HTML/CSS/JS",
                "https://tedyson2123-png.github.io/teddy/",
                "https://github.com/tedyson2123-png",
                "fullstack", "active", now,
            ),
        ]
        cur.executemany(
            """INSERT INTO projects
               (title, description, stack, live_url, github_url, category, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            projects,
        )

    conn.commit()
    conn.close()


# Run once at startup
init_db()


# ── Helpers ────────────────────────────────────────────────────────────────

def is_allowed_file(filename: str) -> bool:
    return os.path.splitext(filename)[1].lower() in ALLOWED_EXTENSIONS


def is_valid_email(value: str) -> bool:
    return bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value))


def sanitize(value) -> str:
    if not isinstance(value, str):
        return ""
    return re.sub(r"<[^>]*>", "", value).strip()


def row_to_dict(row) -> dict:
    return dict(row) if row else None


# ── Security hooks ─────────────────────────────────────────────────────────
BLOCKED_EXTENSIONS = {".py", ".pyc", ".db", ".json", ".md", ".cfg", ".ini", ".env"}
BLOCKED_PATHS      = {"data", "__pycache__"}


@app.before_request
def block_source_access():
    raw = request.path.lstrip("/")
    # Let /files/ and /api/ and /health routes through
    if raw.startswith(("files/", "api/", "health")):
        return None
    # Block dotfiles
    if any(part.startswith(".") for part in raw.split("/")):
        return jsonify(error="Not found"), 404
    # Block portfolio.db specifically
    if raw.lower() == "portfolio.db":
        return jsonify(error="Not found"), 404
    ext = os.path.splitext(raw)[1].lower()
    if ext in BLOCKED_EXTENSIONS:
        return jsonify(error="Not found"), 404
    top = raw.split("/")[0].lower()
    if top in BLOCKED_PATHS:
        return jsonify(error="Not found"), 404


@app.after_request
def set_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"]         = "DENY"
    response.headers["Referrer-Policy"]          = "strict-origin-when-cross-origin"
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


# ══════════════════════════════════════════════════════════════════════════
# Auth routes
# ══════════════════════════════════════════════════════════════════════════

@app.post("/api/auth/login")
def auth_login():
    body = request.get_json(silent=True) or {}
    username = sanitize(body.get("username", ""))
    password = body.get("password", "")

    row = db_query("SELECT id, username, password_hash FROM users WHERE username = ?",
                   (username,), one=True)
    if not row or not check_password_hash(row["password_hash"], password):
        return jsonify(success=False, error="Invalid credentials"), 401

    login_user(User(row["id"], row["username"]))
    return jsonify(success=True, username=row["username"])


@app.post("/api/auth/logout")
def auth_logout():
    logout_user()
    return jsonify(success=True)


@app.get("/api/auth/me")
def auth_me():
    if current_user.is_authenticated:
        return jsonify(authenticated=True, username=current_user.username)
    return jsonify(authenticated=False)


# ══════════════════════════════════════════════════════════════════════════
# Profile routes
# ══════════════════════════════════════════════════════════════════════════

@app.get("/api/profile")
def get_profile():
    row = db_query("SELECT * FROM profile WHERE id = 1", one=True)
    return jsonify(row_to_dict(row))


@app.put("/api/profile")
@login_required
def update_profile():
    body = request.get_json(silent=True) or {}
    allowed = {"name", "title", "bio", "location", "email",
               "github", "telegram", "instagram", "portfolio_url"}
    fields = {k: sanitize(v) for k, v in body.items() if k in allowed}
    if not fields:
        return jsonify(error="No valid fields provided"), 400

    fields["updated_at"] = datetime.now(timezone.utc).isoformat()
    set_clause = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values())
    db_execute(f"UPDATE profile SET {set_clause} WHERE id = 1", values)

    row = db_query("SELECT * FROM profile WHERE id = 1", one=True)
    return jsonify(row_to_dict(row))


# ══════════════════════════════════════════════════════════════════════════
# Projects routes
# ══════════════════════════════════════════════════════════════════════════

@app.get("/api/projects")
def get_projects():
    rows = db_query("SELECT * FROM projects ORDER BY created_at DESC")
    return jsonify([row_to_dict(r) for r in rows])


@app.post("/api/projects")
@login_required
def create_project():
    body = request.get_json(silent=True) or {}
    title = sanitize(body.get("title", ""))
    if not title:
        return jsonify(error="title is required"), 400

    now = datetime.now(timezone.utc).isoformat()
    cur = db_execute(
        """INSERT INTO projects (title, description, stack, live_url, github_url, category, status, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            title,
            sanitize(body.get("description", "")),
            sanitize(body.get("stack", "")),
            sanitize(body.get("live_url", "")),
            sanitize(body.get("github_url", "")),
            sanitize(body.get("category", "")),
            sanitize(body.get("status", "active")),
            now,
        ),
    )
    row = db_query("SELECT * FROM projects WHERE id = ?", (cur.lastrowid,), one=True)
    return jsonify(row_to_dict(row)), 201


@app.put("/api/projects/<int:project_id>")
@login_required
def update_project(project_id: int):
    body = request.get_json(silent=True) or {}
    allowed = {"title", "description", "stack", "live_url", "github_url", "category", "status"}
    fields = {k: sanitize(v) for k, v in body.items() if k in allowed}
    if not fields:
        return jsonify(error="No valid fields provided"), 400

    set_clause = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [project_id]
    db_execute(f"UPDATE projects SET {set_clause} WHERE id = ?", values)

    row = db_query("SELECT * FROM projects WHERE id = ?", (project_id,), one=True)
    if not row:
        return jsonify(error="Not found"), 404
    return jsonify(row_to_dict(row))


@app.delete("/api/projects/<int:project_id>")
@login_required
def delete_project(project_id: int):
    db_execute("DELETE FROM projects WHERE id = ?", (project_id,))
    return jsonify(success=True)


# ══════════════════════════════════════════════════════════════════════════
# Messages routes
# ══════════════════════════════════════════════════════════════════════════

@app.get("/api/messages")
@login_required
def get_messages():
    rows = db_query("SELECT * FROM messages ORDER BY created_at DESC")
    return jsonify([row_to_dict(r) for r in rows])


@app.post("/api/messages")
@app.post("/api/contact")
def post_message():
    """Public contact endpoint – accessible as /api/messages or /api/contact."""
    body = request.get_json(silent=True) or {}
    clean_name    = sanitize(body.get("name", ""))
    clean_email   = sanitize(body.get("email", ""))
    clean_subject = sanitize(body.get("subject", ""))
    clean_message = sanitize(body.get("message", ""))

    errors = []
    if len(clean_name) < 2:
        errors.append("Name must be at least 2 characters.")
    if not clean_email or not is_valid_email(clean_email):
        errors.append("Please provide a valid email address.")
    if len(clean_message) < 10:
        errors.append("Message must be at least 10 characters.")
    if errors:
        return jsonify(success=False, errors=errors), 400

    now = datetime.now(timezone.utc).isoformat()
    db_execute(
        "INSERT INTO messages (name, email, subject, message, read, created_at) VALUES (?, ?, ?, ?, 0, ?)",
        (clean_name, clean_email, clean_subject, clean_message, now),
    )
    print(f"📩  New message from {clean_name} <{clean_email}>")
    return jsonify(success=True, message="Message received! I will get back to you soon."), 201


@app.put("/api/messages/<int:msg_id>/read")
@login_required
def mark_message_read(msg_id: int):
    db_execute("UPDATE messages SET read = 1 WHERE id = ?", (msg_id,))
    return jsonify(success=True)


@app.delete("/api/messages/<int:msg_id>")
@login_required
def delete_message(msg_id: int):
    db_execute("DELETE FROM messages WHERE id = ?", (msg_id,))
    return jsonify(success=True)


# ══════════════════════════════════════════════════════════════════════════
# Stats route
# ══════════════════════════════════════════════════════════════════════════

@app.get("/api/stats")
@login_required
def get_stats():
    total_projects  = db_query("SELECT COUNT(*) AS c FROM projects", one=True)["c"]
    unread_messages = db_query("SELECT COUNT(*) AS c FROM messages WHERE read = 0", one=True)["c"]
    profile_row     = db_query("SELECT updated_at FROM profile WHERE id = 1", one=True)
    last_updated    = profile_row["updated_at"] if profile_row else None
    return jsonify(
        total_projects=total_projects,
        unread_messages=unread_messages,
        last_updated=last_updated,
    )


# ══════════════════════════════════════════════════════════════════════════
# File routes (unchanged from original)
# ══════════════════════════════════════════════════════════════════════════

@app.get("/api/files")
def list_files():
    result = []
    if ASSETS_DIR.exists():
        for file_path in ASSETS_DIR.rglob("*"):
            if file_path.is_file() and is_allowed_file(file_path.name):
                rel = file_path.relative_to(BASE_DIR).as_posix()
                ext = os.path.splitext(file_path.name)[1].lower().lstrip(".")
                size_kb = round(file_path.stat().st_size / 1024, 1)
                result.append({
                    "name": file_path.name,
                    "path": rel,
                    "size_kb": size_kb,
                    "type": ext,
                })
    return jsonify(success=True, files=result)


@app.get("/files/<path:filepath>")
def serve_file(filepath: str):
    try:
        requested = (ASSETS_DIR / filepath).resolve()
    except Exception:
        return jsonify(error="Not found"), 404

    try:
        requested.relative_to(ASSETS_DIR.resolve())
    except ValueError:
        return jsonify(error="Not found"), 404

    if not requested.is_file():
        return jsonify(error="Not found"), 404

    ext = os.path.splitext(requested.name)[1].lower()

    # Only serve PDFs — block images and everything else
    if ext != ".pdf":
        return jsonify(error="Not found"), 404

    # Serve inline so the browser views it, never as a download
    return send_from_directory(
        str(requested.parent),
        requested.name,
        as_attachment=False,
    )


# ══════════════════════════════════════════════════════════════════════════
# Health & SPA fallback
# ══════════════════════════════════════════════════════════════════════════

@app.get("/health")
def health():
    return jsonify(status="ok", timestamp=datetime.now(timezone.utc).isoformat())


@app.route("/")
def index():
    return send_from_directory(str(BASE_DIR), "index.html")


@app.route("/admin")
@app.route("/admin.html")
def admin_panel():
    return send_from_directory(str(BASE_DIR), "admin.html")


# ══════════════════════════════════════════════════════════════════════════
# Change-password route
# ══════════════════════════════════════════════════════════════════════════

@app.post("/api/auth/change-password")
@login_required
def change_password():
    body = request.get_json(silent=True) or {}
    current_pw = body.get("current_password", "")
    new_pw     = body.get("new_password", "")

    if not current_pw or not new_pw:
        return jsonify(error="Both current and new password are required."), 400
    if len(new_pw) < 8:
        return jsonify(error="New password must be at least 8 characters."), 400

    row = db_query("SELECT password_hash FROM users WHERE id = ?", (current_user.id,), one=True)
    if not row or not check_password_hash(row["password_hash"], current_pw):
        return jsonify(error="Current password is incorrect."), 401

    new_hash = generate_password_hash(new_pw)
    db_execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, current_user.id))
    return jsonify(success=True)


@app.errorhandler(404)
def not_found(_e):
    if request.path.startswith(("/api/", "/files/", "/assets/")):
        return jsonify(error="Not found"), 404
    return send_from_directory(str(BASE_DIR), "index.html")


# ── Entry point ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print()
    print("  ┌─────────────────────────────────────────┐")
    print("  │   🚀  Portfolio server running           │")
    print(f"  │   http://localhost:{PORT}                   │")
    print("  └─────────────────────────────────────────┘")
    print()
    app.run(host="0.0.0.0", port=PORT, debug=False)
