"""REST API. Every response is JSON and every date is YYYY-MM-DD."""

import hmac
from datetime import date

from flask import Blueprint, abort, current_app, jsonify, request, session

from afterglow import db, plan

api = Blueprint("api", __name__, url_prefix="/api")

MAX_NUMBER = 1_000_000  # keeps every amount well inside a PostgreSQL integer

WITH_PROGRESS = """
    SELECT r.*, COALESCE(SUM(c.amount), 0) AS progress
    FROM resolutions r LEFT JOIN checkins c ON c.resolution_id = r.id
"""


# --- helpers ---------------------------------------------------------------

def connect():
    return db.connect(current_app.config["DATABASE_URL"])


def today() -> date:
    return current_app.config["TODAY"]()


def body() -> dict:
    data = request.get_json()
    if not isinstance(data, dict):
        abort(400, "Send a JSON object.")
    return data


def one_line(value) -> str:
    """User text as a single clean line. PostgreSQL cannot store NUL characters."""
    return " ".join(value.replace("\x00", "").split()) if isinstance(value, str) else ""


def whole_number(value, lowest: int) -> int | None:
    # type() rather than isinstance(), because True is an int in Python.
    return value if type(value) is int and lowest <= value <= MAX_NUMBER else None


def parse_date(value) -> date | None:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def nice(day: date) -> str:
    return f"{day:%B} {day.day}, {day.year}"


def singular(unit: str) -> str:
    """'books' to 'book', for sentences like "finish book 7".

    ponytail: spelling rules, so odd plurals come out wrong. If that starts to
    grate, ask for the singular in the form instead of adding rules.
    """
    rest, space, word = unit.rpartition(" ")
    low = word.lower()
    if low in {"series", "species"} or len(word) < 3 or low.endswith("ss") or not low.endswith("s"):
        return unit
    if low in {"movies", "cookies", "brownies", "smoothies", "selfies", "calories", "pies", "ties"}:
        word = word[:-1]
    elif low.endswith("ies"):
        word = word[:-3] + "y"
    elif low.endswith(("sses", "shes", "ches", "xes")):
        word = word[:-2]
    else:
        word = word[:-1]
    return rest + space + word


# --- validation ------------------------------------------------------------

def check_resolution(data: dict, now: date) -> tuple[dict, dict]:
    """Return (clean values, errors by field)."""
    clean = {
        "title": one_line(data.get("title")),
        "unit": one_line(data.get("unit")),
        "target": whole_number(data.get("target"), 1),
        "start_date": parse_date(data.get("start_date")),
        "deadline": parse_date(data.get("deadline")),
    }
    start, deadline = clean["start_date"], clean["deadline"]
    errors = {}

    if not clean["title"]:
        errors["title"] = "Write what you will do, such as “read 40 books”."
    elif len(clean["title"]) > 200:
        errors["title"] = "Shorten this to 200 characters or fewer."
    if not clean["unit"]:
        errors["unit"] = "Say what you are counting, such as “books”."
    elif len(clean["unit"]) > 40:
        errors["unit"] = "Shorten this to 40 characters or fewer."
    if clean["target"] is None:
        errors["target"] = f"Enter a whole number from 1 to {MAX_NUMBER:,}."

    if deadline is None:
        errors["deadline"] = "Choose a deadline."
    elif deadline < now:
        errors["deadline"] = f"Choose today ({nice(now)}) or a later date."

    first_day = date(now.year, 1, 1)
    if start is None:
        errors["start_date"] = "Choose a start date."
    elif start > now:
        errors["start_date"] = f"Choose today ({nice(now)}) or an earlier date."
    elif start < first_day:
        errors["start_date"] = f"Choose {nice(first_day)} or a later date."
    elif deadline and start > deadline and "deadline" not in errors:
        errors["start_date"] = "Choose a start date on or before the deadline."
    return clean, errors


def check_checkin(data: dict, start: date, now: date) -> tuple[dict, dict]:
    clean = {
        "date": parse_date(data["date"]) if "date" in data else now,
        "amount": whole_number(data.get("amount"), 0),
        "note": one_line(data.get("note")),
    }
    errors = {}
    if clean["amount"] is None:
        errors["amount"] = f"Enter a whole number from 0 to {MAX_NUMBER:,}."
    if clean["date"] is None or not start <= clean["date"] <= now:
        errors["date"] = (
            f"Choose {nice(now)}, the day this plan starts." if start == now
            else f"Choose a date from {nice(start)} to {nice(now)}."
        )
    if len(clean["note"]) > 500:
        errors["note"] = "Shorten the note to 500 characters or fewer."
    return clean, errors


# --- JSON shapes -----------------------------------------------------------

def resolution_json(row: dict, now: date) -> dict:
    target, start, deadline = row["target"], row["start_date"], row["deadline"]
    progress = int(row["progress"])
    n = plan.next_unit(target, progress)
    return {
        "id": row["id"],
        "title": row["title"],
        "target": target,
        "unit": row["unit"],
        "unit_one": singular(row["unit"]),
        "start_date": start.isoformat(),
        "deadline": deadline.isoformat(),
        "progress": progress,
        "next_unit": n,
        "next_due": plan.due_date(n, target, start, deadline).isoformat() if n else None,
        "days_overdue": plan.days_overdue(progress, target, start, deadline, now),
    }


def checkin_json(row: dict) -> dict:
    return {"id": row["id"], "date": row["date"].isoformat(), "amount": row["amount"], "note": row["note"]}


# --- login -----------------------------------------------------------------

@api.post("/login")
def login():
    given = body().get("password")
    if not isinstance(given, str) or not hmac.compare_digest(
        given.encode("utf-8", "replace"), current_app.config["PASSWORD"].encode()
    ):
        return jsonify(errors={"password": "That password does not match. Check it and try again."}), 401
    session.permanent = True
    session["logged_in"] = True
    return "", 204


# --- resolutions -----------------------------------------------------------

@api.get("/resolutions")
def list_resolutions():
    now = today()
    with connect() as conn:
        rows = conn.execute(WITH_PROGRESS + "WHERE r.status = 'active' GROUP BY r.id ORDER BY r.id").fetchall()
    return jsonify(today=now.isoformat(), resolutions=[resolution_json(r, now) for r in rows])


@api.post("/resolutions")
def create_resolution():
    now = today()
    clean, errors = check_resolution(body(), now)
    if errors:
        return jsonify(errors=errors), 400
    with connect() as conn:
        row = conn.execute(
            """INSERT INTO resolutions (title, target, unit, start_date, deadline, created_on)
               VALUES (%(title)s, %(target)s, %(unit)s, %(start_date)s, %(deadline)s, %(created_on)s)
               RETURNING *, 0 AS progress""",
            {**clean, "created_on": now},
        ).fetchone()
    return jsonify(resolution_json(row, now)), 201


# --- check-ins -------------------------------------------------------------

def find(conn, sql: str, row_id: int) -> dict:
    row = conn.execute(sql, (row_id,)).fetchone()
    if row is None:
        abort(404, "That no longer exists. Reload the page.")
    return row


@api.get("/resolutions/<int:resolution_id>/checkins")
def list_checkins(resolution_id: int):
    with connect() as conn:
        find(conn, "SELECT id FROM resolutions WHERE id = %s", resolution_id)
        rows = conn.execute(
            "SELECT * FROM checkins WHERE resolution_id = %s ORDER BY date DESC, id DESC", (resolution_id,)
        ).fetchall()
    return jsonify(checkins=[checkin_json(r) for r in rows])


@api.post("/resolutions/<int:resolution_id>/checkins")
def create_checkin(resolution_id: int):
    data = body()
    with connect() as conn:
        goal = find(conn, "SELECT start_date FROM resolutions WHERE id = %s", resolution_id)
        clean, errors = check_checkin(data, goal["start_date"], today())
        if errors:
            return jsonify(errors=errors), 400
        row = conn.execute(
            """INSERT INTO checkins (resolution_id, date, amount, note)
               VALUES (%(resolution_id)s, %(date)s, %(amount)s, %(note)s) RETURNING *""",
            {**clean, "resolution_id": resolution_id},
        ).fetchone()
    return jsonify(checkin_json(row)), 201


@api.put("/checkins/<int:checkin_id>")
def edit_checkin(checkin_id: int):
    data = body()
    with connect() as conn:
        old = find(
            conn,
            """SELECT c.date, r.start_date FROM checkins c
               JOIN resolutions r ON r.id = c.resolution_id WHERE c.id = %s""",
            checkin_id,
        )
        # An edit that leaves the date out keeps it, rather than moving it to today.
        clean, errors = check_checkin({"date": old["date"].isoformat(), **data}, old["start_date"], today())
        if errors:
            return jsonify(errors=errors), 400
        row = conn.execute(
            "UPDATE checkins SET date = %(date)s, amount = %(amount)s, note = %(note)s WHERE id = %(id)s RETURNING *",
            {**clean, "id": checkin_id},
        ).fetchone()
    return jsonify(checkin_json(row))


@api.delete("/checkins/<int:checkin_id>")
def delete_checkin(checkin_id: int):
    with connect() as conn:
        find(conn, "DELETE FROM checkins WHERE id = %s RETURNING id", checkin_id)
    return "", 204
