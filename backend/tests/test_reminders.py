"""Tests for the reminder routes, including who may see whose data."""

from datetime import date, timedelta

PASSWORD = "Test@1234"


def token_for(client, create_user, email):
    create_user(email)
    response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    return response.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def day(offset=0):
    """An ISO date string, offset days from today."""
    return (date.today() + timedelta(days=offset)).isoformat()


def make_internship(client, token, company="Acme"):
    response = client.post(
        "/internships",
        json={"company": company, "role": "Intern", "date_applied": "2026-11-20"},
        headers=auth(token),
    )
    assert response.status_code == 201
    return response.json()


def make_reminder(client, token, title="Follow up", due=None, **extra):
    body = {"title": title, "due_date": due or day(1), **extra}
    return client.post("/reminders", json=body, headers=auth(token))


def titles(response):
    assert response.status_code == 200
    return [item["title"] for item in response.json()]


# ---------- login required ----------

def test_reminder_routes_require_login(client):
    assert client.get("/reminders").status_code == 401
    assert client.get("/reminders/upcoming").status_code == 401
    body = {"title": "Follow up", "due_date": day(1)}
    assert client.post("/reminders", json=body).status_code == 401


# ---------- create ----------

def test_create_reminder_without_internship(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    response = make_reminder(client, token)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Follow up"
    assert data["done"] is False
    assert data["internship_id"] is None


def test_create_reminder_linked_to_own_internship(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    internship = make_internship(client, token)
    response = make_reminder(client, token, internship_id=internship["id"])
    assert response.status_code == 201
    assert response.json()["internship_id"] == internship["id"]


def test_cannot_link_reminder_to_another_users_internship(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    internship = make_internship(client, token_a)

    response = make_reminder(client, token_b, internship_id=internship["id"])

    assert response.status_code == 404
    # Nothing was created as a side effect.
    assert titles(client.get("/reminders", headers=auth(token_b))) == []


def test_cannot_link_reminder_to_unknown_internship(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    assert make_reminder(client, token, internship_id=9999).status_code == 404


def test_create_ignores_user_id_in_body(client, create_user):
    other_id = create_user("b@example.com")
    token = token_for(client, create_user, "a@example.com")
    my_id = client.get("/auth/me", headers=auth(token)).json()["id"]

    response = make_reminder(client, token, user_id=other_id)

    assert response.status_code == 201
    assert response.json()["user_id"] == my_id
    assert response.json()["user_id"] != other_id


def test_blank_title_is_rejected(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    assert make_reminder(client, token, title="   ").status_code == 422


# ---------- read ----------

def test_list_shows_only_own_reminders(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    make_reminder(client, token_a, title="A1")
    make_reminder(client, token_a, title="A2")
    make_reminder(client, token_b, title="B1")

    assert sorted(titles(client.get("/reminders", headers=auth(token_a)))) == ["A1", "A2"]
    assert titles(client.get("/reminders", headers=auth(token_b))) == ["B1"]


def test_list_filter_by_done(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    first = make_reminder(client, token, title="Open").json()
    second = make_reminder(client, token, title="Finished").json()
    client.patch(f"/reminders/{second['id']}", json={"done": True}, headers=auth(token))

    done = client.get("/reminders", params={"done": "true"}, headers=auth(token))
    not_done = client.get("/reminders", params={"done": "false"}, headers=auth(token))

    assert titles(done) == ["Finished"]
    assert titles(not_done) == ["Open"]
    assert first["id"] != second["id"]


def test_get_one_reminder_and_unknown_id(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    created = make_reminder(client, token).json()
    assert client.get(f"/reminders/{created['id']}", headers=auth(token)).status_code == 200
    assert client.get("/reminders/9999", headers=auth(token)).status_code == 404


# ---------- ownership: user B must not touch user A's reminders ----------

def test_cannot_read_another_users_reminder(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    created = make_reminder(client, token_a).json()
    assert client.get(f"/reminders/{created['id']}", headers=auth(token_b)).status_code == 404


def test_cannot_update_another_users_reminder(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    created = make_reminder(client, token_a).json()

    response = client.patch(
        f"/reminders/{created['id']}", json={"title": "Hacked"}, headers=auth(token_b)
    )
    assert response.status_code == 404

    unchanged = client.get(f"/reminders/{created['id']}", headers=auth(token_a))
    assert unchanged.json()["title"] == "Follow up"


def test_cannot_delete_another_users_reminder(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    created = make_reminder(client, token_a).json()

    assert client.delete(f"/reminders/{created['id']}", headers=auth(token_b)).status_code == 404
    assert client.get(f"/reminders/{created['id']}", headers=auth(token_a)).status_code == 200


# ---------- update ----------

def test_mark_reminder_done(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    created = make_reminder(client, token).json()
    response = client.patch(
        f"/reminders/{created['id']}", json={"done": True}, headers=auth(token)
    )
    assert response.status_code == 200
    assert response.json()["done"] is True
    assert response.json()["title"] == "Follow up"


def test_cannot_move_reminder_to_another_users_internship(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    others_internship = make_internship(client, token_b)
    mine = make_reminder(client, token_a).json()

    response = client.patch(
        f"/reminders/{mine['id']}",
        json={"internship_id": others_internship["id"]},
        headers=auth(token_a),
    )
    assert response.status_code == 404

    unchanged = client.get(f"/reminders/{mine['id']}", headers=auth(token_a))
    assert unchanged.json()["internship_id"] is None


def test_internship_link_can_be_removed(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    internship = make_internship(client, token)
    created = make_reminder(client, token, internship_id=internship["id"]).json()

    response = client.patch(
        f"/reminders/{created['id']}", json={"internship_id": None}, headers=auth(token)
    )
    assert response.status_code == 200
    assert response.json()["internship_id"] is None


def test_null_for_required_fields_is_rejected(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    created = make_reminder(client, token).json()
    url = f"/reminders/{created['id']}"
    for field in ("title", "done", "due_date"):
        response = client.patch(url, json={field: None}, headers=auth(token))
        assert response.status_code == 422, field


# ---------- upcoming ----------

def test_upcoming_includes_due_soon_and_overdue_only(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    make_reminder(client, token, title="Overdue", due=day(-3))
    make_reminder(client, token, title="Soon", due=day(2))
    make_reminder(client, token, title="Far", due=day(30))
    finished = make_reminder(client, token, title="Done", due=day(1)).json()
    client.patch(f"/reminders/{finished['id']}", json={"done": True}, headers=auth(token))

    response = client.get("/reminders/upcoming", headers=auth(token))
    assert titles(response) == ["Overdue", "Soon"]  # soonest first


def test_upcoming_days_parameter(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    make_reminder(client, token, title="Overdue", due=day(-3))
    make_reminder(client, token, title="Soon", due=day(2))
    make_reminder(client, token, title="Far", due=day(30))

    wide = client.get("/reminders/upcoming", params={"days": 60}, headers=auth(token))
    today_only = client.get("/reminders/upcoming", params={"days": 0}, headers=auth(token))

    assert titles(wide) == ["Overdue", "Soon", "Far"]
    assert titles(today_only) == ["Overdue"]
    assert client.get("/reminders/upcoming", params={"days": -1}, headers=auth(token)).status_code == 422
    assert client.get("/reminders/upcoming", params={"days": 1000}, headers=auth(token)).status_code == 422


def test_upcoming_shows_only_own_reminders(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    make_reminder(client, token_a, title="Mine", due=day(1))
    make_reminder(client, token_b, title="Theirs", due=day(1))

    assert titles(client.get("/reminders/upcoming", headers=auth(token_a))) == ["Mine"]


# ---------- delete ----------

def test_delete_reminder(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    created = make_reminder(client, token).json()
    url = f"/reminders/{created['id']}"
    assert client.delete(url, headers=auth(token)).status_code == 204
    assert client.get(url, headers=auth(token)).status_code == 404