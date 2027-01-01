"""Creates the Flask app and applies the network protections (PRD section 9).

The app is on the public internet with one user, so one long password guards
everything except the empty page shell.
"""

import hashlib
from datetime import date, timedelta
from pathlib import Path
from typing import Callable

import psycopg
from flask import Flask, jsonify, request, session
from werkzeug.exceptions import HTTPException, Unauthorized, UnsupportedMediaType

from afterglow import db
from afterglow.routes import api

PUBLIC = Path(__file__).resolve().parents[1] / "public"
OPEN_ENDPOINTS = {"index", "static", "api.login"}  # everything else needs the password
MIN_PASSWORD = 16


def create_app(
    database_url: str, allowed_hosts: list[str], password: str, today: Callable[[], date] = date.today
) -> Flask:
    # ponytail: login attempts are not counted, so the password must be too long
    # to guess. Add a counter in the database if short passwords are ever allowed.
    if len(password) < MIN_PASSWORD:
        raise ValueError(f"APP_PASSWORD must have at least {MIN_PASSWORD} characters. README step 2 shows how to make one.")

    # On Vercel the CDN serves public/ and Flask never sees those requests.
    app = Flask(__name__, static_folder=PUBLIC, static_url_path="")
    app.config.update(
        DATABASE_URL=database_url,
        TRUSTED_HOSTS=allowed_hosts,
        MAX_CONTENT_LENGTH=64 * 1024,
        TODAY=today,
        PASSWORD=password,
        # Derived from the password, so changing the password logs out every device.
        SECRET_KEY=hashlib.sha256(b"afterglow session " + password.encode()).digest(),
        PERMANENT_SESSION_LIFETIME=timedelta(days=365),
        SESSION_COOKIE_SECURE=True,  # browsers treat http://localhost as secure
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
    )
    db.create_tables(database_url)
    app.register_blueprint(api)

    @app.before_request
    def guard():
        # Flask finds an unknown host or path before this runs, but reports it after.
        if request.routing_exception:
            raise request.routing_exception
        # Browsers let any site send a form or plain text here, but ask
        # permission first for JSON. That permission (CORS) is never given.
        if request.method not in ("GET", "HEAD", "OPTIONS") and not request.is_json:
            raise UnsupportedMediaType("Send changes as JSON.")
        if request.endpoint not in OPEN_ENDPOINTS and not session.get("logged_in"):
            raise Unauthorized("Log in to continue.")

    @app.after_request
    def response_headers(response):
        # vercel.json repeats the first two for the files the CDN serves.
        response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(error=error.description), error.code

    @app.errorhandler(psycopg.OperationalError)
    def database_down(error):
        app.logger.error("Database unavailable: %s", error)
        return jsonify(error="The database is not answering. Try again in a minute."), 503

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    return app
