"""The clock fixture starts on March 1, 2027."""

from datetime import date

import pytest

from afterglow import create_app
from afterglow.routes import singular
from tests.conftest import PASSWORD

GOAL = {"title": "read 40 books", "target": 40, "unit": "books", "start_date": "2027-01-01", "deadline": "2027-12-31"}


@pytest.fixture
def goal(client):
    return client.post("/api/resolutions", json=GOAL).get_json()


def checkin(client, goal, **data):
    return client.post(f"/api/resolutions/{goal['id']}/checkins", json=data)


def only_goal(client):
    return client.get("/api/resolutions").get_json()["resolutions"][0]


# --- network protections ---

@pytest.mark.parametrize("path", ["/", "/api/resolutions", "/app.js"])
def test_unknown_host_is_refused(client, path):
    assert client.get(path, headers={"Host": "evil.example"}).status_code == 400
    assert client.get(path, headers={"Host": "localhost:5000"}).status_code == 200


@pytest.mark.parametrize("content_type", ["text/plain", "application/x-www-form-urlencoded", None])
def test_changes_must_be_json(client, goal, content_type):
    made = checkin(client, goal, amount=1).get_json()
    for method, path in [("POST", "/api/resolutions"), ("PUT", f"/api/checkins/{made['id']}"),
                         ("DELETE", f"/api/checkins/{made['id']}")]:
        assert client.open(path, method=method, data="{}", content_type=content_type).status_code == 415
    assert only_goal(client)["progress"] == 1


def test_no_cors_permission_is_given(client):
    response = client.options("/api/resolutions", headers={"Origin": "http://evil.example"})
    assert not [h for h in response.headers.keys() if h.lower().startswith("access-control")]


@pytest.mark.parametrize("raw", ["[]", "null", "{bad"])
def test_malformed_json_is_a_400(client, raw):
    response = client.post("/api/resolutions", data=raw, content_type="application/json")
    assert response.status_code == 400 and response.get_json()["error"]


# --- login ---

def test_every_api_route_needs_the_password(app, stranger):
    checked = 0
    for rule in app.url_map.iter_rules():
        if not rule.rule.startswith("/api/") or rule.endpoint == "api.login":
            continue
        path = rule.rule.replace("<int:resolution_id>", "1").replace("<int:checkin_id>", "1")
        for method in rule.methods - {"HEAD", "OPTIONS"}:
            assert stranger.open(path, method=method, json={}).status_code == 401, (method, path)
            checked += 1
    assert checked >= 6
    assert stranger.get("/").status_code == 200


@pytest.mark.parametrize("given", ["", "wrong", PASSWORD + " ", None, 5, "\ud800"])
def test_wrong_password_is_refused(stranger, given):
    response = stranger.post("/api/login", json={"password": given})
    assert response.status_code == 401 and "password" in response.get_json()["errors"]
    assert "Set-Cookie" not in response.headers
    assert stranger.get("/api/resolutions").status_code == 401


def test_login_cookie_is_protected_and_cannot_be_forged(stranger):
    cookie = stranger.post("/api/login", json={"password": PASSWORD}).headers["Set-Cookie"]
    for part in ("Secure", "HttpOnly", "SameSite=Strict", "Expires="):
        assert part in cookie
    response = stranger.get("/api/resolutions")
    assert response.status_code == 200 and response.headers["Cache-Control"] == "no-store"
    value = cookie.split(";")[0].split("=", 1)[1]
    stranger.set_cookie("session", value[:-4] + "AAAA")
    assert stranger.get("/api/resolutions").status_code == 401


def test_short_password_stops_the_app_from_starting():
    with pytest.raises(ValueError, match="16"):
        create_app("unused", ["localhost"], "short")


# --- resolutions ---

def test_create_and_list(client, goal):
    listed = client.get("/api/resolutions").get_json()
    assert listed["today"] == "2027-03-01"
    assert listed["resolutions"] == [goal]
    assert (goal["progress"], goal["next_unit"], goal["next_due"]) == (0, 1, "2027-01-10")


@pytest.mark.parametrize("change, field", [
    ({"title": "   "}, "title"), ({"title": None}, "title"), ({"title": "x" * 201}, "title"),
    ({"unit": ""}, "unit"), ({"unit": "x" * 41}, "unit"),
    ({"target": 0}, "target"), ({"target": -3}, "target"), ({"target": 1.5}, "target"),
    ({"target": "40"}, "target"), ({"target": True}, "target"), ({"target": None}, "target"),
    ({"target": 10**12}, "target"),
    ({"deadline": "2027-02-28"}, "deadline"), ({"deadline": "soon"}, "deadline"), ({"deadline": None}, "deadline"),
    ({"start_date": "2027-03-02"}, "start_date"), ({"start_date": "2026-12-31"}, "start_date"),
    ({"start_date": ""}, "start_date"),
])
def test_bad_input_names_the_field(client, change, field):
    response = client.post("/api/resolutions", json={**GOAL, **change})
    assert response.status_code == 400
    assert list(response.get_json()["errors"]) == [field]
    assert client.get("/api/resolutions").get_json()["resolutions"] == []


def test_every_problem_is_reported_at_once(client):
    errors = client.post("/api/resolutions", json={}).get_json()["errors"]
    assert set(errors) == {"title", "unit", "target", "start_date", "deadline"}


def test_one_day_plan_is_allowed(client):
    response = client.post("/api/resolutions", json={**GOAL, "start_date": "2027-03-01", "deadline": "2027-03-01"})
    assert response.status_code == 201


# --- check-ins ---

def test_checkins_in_one_week_add_up(client, goal):
    first = checkin(client, goal, amount=1)
    assert first.status_code == 201 and first.get_json()["date"] == "2027-03-01"
    checkin(client, goal, amount=2, note="  two\nshort ones ")
    checkin(client, goal, amount=0)
    checkin(client, goal, amount=3, date="2027-01-01")
    now = only_goal(client)
    assert (now["progress"], now["next_unit"], now["next_due"]) == (6, 7, "2027-03-05")
    rows = client.get(f"/api/resolutions/{goal['id']}/checkins").get_json()["checkins"]
    assert [(r["date"], r["amount"], r["note"]) for r in rows] == [
        ("2027-03-01", 0, ""), ("2027-03-01", 2, "two short ones"), ("2027-03-01", 1, ""), ("2027-01-01", 3, ""),
    ]


def test_edit_and_delete(client, goal):
    made = checkin(client, goal, amount=5, date="2027-02-01").get_json()
    edited = client.put(f"/api/checkins/{made['id']}", json={"amount": 2, "note": "recount"})
    assert edited.get_json() == {"id": made["id"], "date": "2027-02-01", "amount": 2, "note": "recount"}
    assert only_goal(client)["progress"] == 2
    url = f"/api/checkins/{made['id']}"
    assert client.delete(url, content_type="application/json").status_code == 204
    assert only_goal(client)["progress"] == 0
    assert client.delete(url, content_type="application/json").status_code == 404


@pytest.mark.parametrize("data, field", [
    ({"amount": -1}, "amount"), ({"amount": 0.5}, "amount"), ({}, "amount"), ({"amount": 10**12}, "amount"),
    ({"amount": 1, "date": "2027-03-02"}, "date"), ({"amount": 1, "date": "2026-12-31"}, "date"),
    ({"amount": 1, "date": ""}, "date"), ({"amount": 1, "note": "x" * 501}, "note"),
])
def test_bad_checkins_are_refused_on_create_and_edit(client, goal, data, field):
    made = checkin(client, goal, amount=1).get_json()
    for response in (checkin(client, goal, **data), client.put(f"/api/checkins/{made['id']}", json=data)):
        assert response.status_code == 400
        assert list(response.get_json()["errors"]) == [field]
    assert only_goal(client)["progress"] == 1


def test_reached_and_late_goals(client, goal, clock):
    clock.today = date(2028, 1, 5)
    assert only_goal(client)["days_overdue"] > 0
    checkin(client, goal, amount=41)
    done = only_goal(client)
    assert (done["progress"], done["next_unit"], done["next_due"], done["days_overdue"]) == (41, None, None, None)


def test_checkin_for_a_missing_goal(client):
    assert client.post("/api/resolutions/999/checkins", json={"amount": 1}).status_code == 404
    assert client.get("/api/resolutions/999/checkins").status_code == 404


def test_html_and_nul_in_text_are_stored_as_plain_text(client):
    title = "<img src=x onerror=alert(1)>"
    made = client.post("/api/resolutions", json={**GOAL, "title": title + "\x00"}).get_json()
    assert made["title"] == title


@pytest.mark.parametrize("many, one", [
    ("books", "book"), ("blog posts", "blog post"), ("movies", "movie"), ("stories", "story"), ("dishes", "dish"),
    ("classes", "class"), ("km", "km"), ("series", "series"), ("chess", "chess"),
])
def test_singular(many, one):
    assert singular(many) == one
