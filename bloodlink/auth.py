"""
auth.py — Login / Logout
Python version of AuthController.java + LoginInterceptor.java

The Java version showed an "I'm not a robot" CAPTCHA page after the password
check. That step has been removed: a correct username and password signs the
user in directly.
"""
from flask import Blueprint, redirect, render_template, request, session, url_for

from .database import get_db, log_action

bp = Blueprint("auth", __name__)

# Paths that can be opened without signing in
PUBLIC_PREFIXES = ("/login", "/css/", "/js/", "/brand/", "/favicon.ico")


def login_required_hook():
    """Runs before every request (same job as LoginInterceptor.preHandle)."""
    if request.path.startswith(PUBLIC_PREFIXES):
        return None
    if not session.get("user"):
        return redirect(url_for("auth.login"))
    return None


@bp.get("/login")
def login():
    if session.get("user"):
        return redirect(url_for("main.dashboard"))
    return render_template("login.html")


@bp.post("/login")
def do_login():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    db = get_db()
    user = db.execute("SELECT * FROM app_users WHERE username = ? COLLATE NOCASE", (username,)).fetchone()

    if user is None or user["password"] != password:
        return render_template(
            "login.html",
            error="Please correctly type your username and password.",
            username=username,
        )

    session.clear()
    session["user"] = user["username"]
    session["role"] = user["role"]
    session["full_name"] = user["full_name"] or user["username"]
    log_action(db, user["username"], "Signed in")
    db.commit()
    return redirect(url_for("main.dashboard"))


@bp.get("/logout")
def logout():
    if session.get("user"):
        db = get_db()
        log_action(db, session["user"], "Signed out")
        db.commit()
    session.clear()
    return redirect(url_for("auth.login"))
