"""Tests for the internship routes, including who may see whose data."""

from datetime import date

from app.models import Reminder

PASSWORD = "Test@1234"


def token_for(client, create_user, email):
    """Create a user in the test database, log in, and return the token."""
    create_user(email)
    response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    return response.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def make_internship(client, token, **overrides):
    body = {
        "company": "Acme",
        "role": "Backend Intern",
        "date_applied": "2026-11-20",
        **overrides,
    }
    return client.post("/internships", json=body, headers=auth(token))


# ---------- login required ----------

def test_internship_routes_require_login(client):
    assert client.get("/internships").status_code == 401
    body = {"company": "Acme", "role": "Intern", "date_applied": "2026-11-20"}
    assert client.post("/internships", json=body).status_code == 401


# ---------- create ----------

def test_create_internship(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    response = make_internship(client, token, notes="  Referred by a friend  ")
    assert response.status_code == 201
    data = response.json()
    assert data["company"] == "Acme"
    assert data["status"] == "Applied"  # the default
    assert data["notes"] == "Referred by a friend"  # trimmed
    assert data["interview_date"] is None


def test_create_ignores_user_id_in_body(client, create_user):
    other_id = create_user("b@example.com")
    token = token_for(client, create_user, "a@example.com")
    my_id = client.get("/auth/me", headers=auth(token)).json()["id"]

    response = make_internship(client, token, user_id=other_id)

    assert response.status_code == 201
    assert response.json()["user_id"] == my_id
    assert response.json()["user_id"] != other_id


def test_blank_company_is_rejected(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    assert make_internship(client, token, company="   ").status_code == 422


def test_invalid_status_is_rejected(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    assert make_internship(client, token, status="Banana").status_code == 422


# ---------- read ----------

def test_get_one_internship(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    created = make_internship(client, token).json()
    response = client.get(f"/internships/{created['id']}", headers=auth(token))
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_unknown_id_returns_404(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    assert client.get("/internships/9999", headers=auth(token)).status_code == 404


def test_list_shows_only_own_internships(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    make_internship(client, token_a, company="A1")
    make_internship(client, token_a, company="A2")
    make_internship(client, token_b, company="B1")

    list_a = client.get("/internships", headers=auth(token_a)).json()
    list_b = client.get("/internships", headers=auth(token_b)).json()

    assert sorted(i["company"] for i in list_a) == ["A1", "A2"]
    assert [i["company"] for i in list_b] == ["B1"]


# ---------- ownership: user B must not touch user A's data ----------

def test_cannot_read_another_users_internship(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    created = make_internship(client, token_a).json()

    response = client.get(f"/internships/{created['id']}", headers=auth(token_b))
    assert response.status_code == 404


def test_cannot_update_another_users_internship(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    created = make_internship(client, token_a).json()

    response = client.patch(
        f"/internships/{created['id']}",
        json={"company": "Hacked"},
        headers=auth(token_b),
    )
    assert response.status_code == 404

    unchanged = client.get(f"/internships/{created['id']}", headers=auth(token_a))
    assert unchanged.json()["company"] == "Acme"


def test_cannot_delete_another_users_internship(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    created = make_internship(client, token_a).json()

    assert client.delete(f"/internships/{created['id']}", headers=auth(token_b)).status_code == 404
    assert client.get(f"/internships/{created['id']}", headers=auth(token_a)).status_code == 200


# ---------- update ----------

def test_partial_update_changes_only_sent_fields(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    created = make_internship(client, token).json()

    response = client.patch(
        f"/internships/{created['id']}",
        json={"status": "Interview"},
        headers=auth(token),
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Interview"
    assert data["company"] == "Acme"
    assert data["role"] == "Backend Intern"


def test_null_for_required_field_is_rejected(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    created = make_internship(client, token).json()
    response = client.patch(
        f"/internships/{created['id']}",
        json={"company": None},
        headers=auth(token),
    )
    assert response.status_code == 422


def test_interview_date_can_be_cleared(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    created = make_internship(client, token, interview_date="2026-12-05").json()
    assert created["interview_date"] == "2026-12-05"

    response = client.patch(
        f"/internships/{created['id']}",
        json={"interview_date": None},
        headers=auth(token),
    )
    assert response.status_code == 200
    assert response.json()["interview_date"] is None


# ---------- delete ----------

def test_delete_internship(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    created = make_internship(client, token).json()
    url = f"/internships/{created['id']}"

    assert client.delete(url, headers=auth(token)).status_code == 204
    assert client.get(url, headers=auth(token)).status_code == 404


def test_deleting_internship_deletes_its_reminders(client, create_user, session_factory):
    token = token_for(client, create_user, "a@example.com")
    created = make_internship(client, token).json()

    with session_factory() as db:
        db.add(
            Reminder(
                user_id=created["user_id"],
                internship_id=created["id"],
                title="Follow up",
                due_date=date(2026, 12, 1),
            )
        )
        db.commit()

    assert client.delete(f"/internships/{created['id']}", headers=auth(token)).status_code == 204

    with session_factory() as db:
        assert db.query(Reminder).count() == 0