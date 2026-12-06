"""Tests for the admin routes: who may call them, and what they return."""

PASSWORD = "Test@1234"


def token_for(client, create_user, email, role="user"):
    create_user(email, role=role)
    response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    return response.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def add_internship(client, token, company):
    response = client.post(
        "/internships",
        json={"company": company, "role": "Intern", "date_applied": "2026-11-20"},
        headers=auth(token),
    )
    assert response.status_code == 201


# ---------- who may call them ----------

def test_admin_routes_require_login(client):
    assert client.get("/admin/users").status_code == 401
    assert client.get("/admin/stats").status_code == 401


def test_regular_user_is_forbidden(client, create_user):
    token = token_for(client, create_user, "alice@example.com")
    assert client.get("/admin/users", headers=auth(token)).status_code == 403
    assert client.get("/admin/stats", headers=auth(token)).status_code == 403


def test_admin_can_call_both_routes(client, create_user):
    admin = token_for(client, create_user, "admin@example.com", role="admin")
    assert client.get("/admin/users", headers=auth(admin)).status_code == 200
    assert client.get("/admin/stats", headers=auth(admin)).status_code == 200


# ---------- /admin/users ----------

def test_users_list_has_counts_and_hides_admins(client, create_user):
    admin = token_for(client, create_user, "admin@example.com", role="admin")
    alice = token_for(client, create_user, "alice@example.com")
    create_user("bob@example.com")
    add_internship(client, alice, "A1")
    add_internship(client, alice, "A2")

    response = client.get("/admin/users", headers=auth(admin))
    rows = {u["email"]: u for u in response.json()}

    assert set(rows) == {"alice@example.com", "bob@example.com"}  # no admin
    assert rows["alice@example.com"]["internship_count"] == 2
    assert rows["bob@example.com"]["internship_count"] == 0  # zero still listed
    assert "password" not in rows["alice@example.com"]
    assert "password_hash" not in rows["alice@example.com"]


def test_users_list_shows_login_activity(client, create_user):
    admin = token_for(client, create_user, "admin@example.com", role="admin")
    token_for(client, create_user, "alice@example.com")  # logs in once
    create_user("bob@example.com")  # never logs in

    rows = {u["email"]: u for u in client.get("/admin/users", headers=auth(admin)).json()}

    assert rows["alice@example.com"]["login_count"] == 1
    assert rows["alice@example.com"]["last_login"] is not None
    assert rows["bob@example.com"]["login_count"] == 0
    assert rows["bob@example.com"]["last_login"] is None


# ---------- /admin/stats ----------

def test_stats_numbers(client, create_user):
    admin = token_for(client, create_user, "admin@example.com", role="admin")
    alice = token_for(client, create_user, "alice@example.com")  # login 1
    create_user("bob@example.com")  # never logs in
    add_internship(client, alice, "A1")
    add_internship(client, alice, "A2")
    client.post("/auth/login", json={"email": "alice@example.com", "password": PASSWORD})  # login 2

    stats = client.get("/admin/stats", headers=auth(admin)).json()

    assert stats == {
        "total_users": 2,  # the admin is not counted
        "active_today": 1,  # only alice has logged in
        "total_logins": 2,
        "total_internships": 2,
    }


def test_stats_with_no_regular_users(client, create_user):
    admin = token_for(client, create_user, "admin@example.com", role="admin")
    assert client.get("/admin/stats", headers=auth(admin)).json() == {
        "total_users": 0,
        "active_today": 0,
        "total_logins": 0,
        "total_internships": 0,
    }