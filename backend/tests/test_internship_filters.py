"""Tests for searching, filtering and the stats route."""

PASSWORD = "Test@1234"


def token_for(client, create_user, email):
    create_user(email)
    response = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    return response.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def add(client, token, company, role="Intern", status="Applied", date_applied="2026-11-20"):
    response = client.post(
        "/internships",
        json={
            "company": company,
            "role": role,
            "status": status,
            "date_applied": date_applied,
        },
        headers=auth(token),
    )
    assert response.status_code == 201
    return response.json()


def names(response):
    assert response.status_code == 200
    return sorted(item["company"] for item in response.json())


# ---------- search ----------

def test_search_company_is_case_insensitive(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    add(client, token, "Acme Corp")
    add(client, token, "Beta Labs")
    response = client.get("/internships", params={"q": "acme"}, headers=auth(token))
    assert names(response) == ["Acme Corp"]


def test_search_matches_role(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    add(client, token, "Acme", role="Data Analyst")
    add(client, token, "Beta", role="Backend Intern")
    response = client.get("/internships", params={"q": "analyst"}, headers=auth(token))
    assert names(response) == ["Acme"]


def test_search_treats_percent_as_plain_text(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    add(client, token, "Acme")
    add(client, token, "100% Remote Co")
    response = client.get("/internships", params={"q": "%"}, headers=auth(token))
    assert names(response) == ["100% Remote Co"]


def test_blank_search_returns_everything(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    add(client, token, "Acme")
    add(client, token, "Beta")
    response = client.get("/internships", params={"q": "   "}, headers=auth(token))
    assert names(response) == ["Acme", "Beta"]


# ---------- status filter ----------

def test_filter_by_status(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    add(client, token, "Acme", status="Applied")
    add(client, token, "Beta", status="Offer")
    response = client.get("/internships", params={"status": "Offer"}, headers=auth(token))
    assert names(response) == ["Beta"]


def test_invalid_status_filter_is_rejected(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    response = client.get("/internships", params={"status": "Banana"}, headers=auth(token))
    assert response.status_code == 422


# ---------- date range ----------

def test_filter_by_date_range(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    add(client, token, "October", date_applied="2026-10-01")
    add(client, token, "November", date_applied="2026-11-01")
    add(client, token, "December", date_applied="2026-12-01")
    response = client.get(
        "/internships",
        params={"applied_from": "2026-10-15", "applied_to": "2026-11-15"},
        headers=auth(token),
    )
    assert names(response) == ["November"]


def test_reversed_date_range_is_rejected(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    response = client.get(
        "/internships",
        params={"applied_from": "2026-12-01", "applied_to": "2026-11-01"},
        headers=auth(token),
    )
    assert response.status_code == 422


def test_filters_combine(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    add(client, token, "A", status="Applied", date_applied="2026-11-10")
    add(client, token, "B", status="Offer", date_applied="2026-11-10")
    add(client, token, "C", status="Offer", date_applied="2026-10-10")
    response = client.get(
        "/internships",
        params={"status": "Offer", "applied_from": "2026-11-01"},
        headers=auth(token),
    )
    assert names(response) == ["B"]


# ---------- filters never leak other users' data ----------

def test_filters_never_show_other_users_data(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    add(client, token_a, "Secret Co", status="Offer")

    by_search = client.get("/internships", params={"q": "Secret"}, headers=auth(token_b))
    by_status = client.get("/internships", params={"status": "Offer"}, headers=auth(token_b))
    assert names(by_search) == []
    assert names(by_status) == []


# ---------- stats ----------

def test_stats_count_each_status(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    add(client, token, "A1", status="Applied")
    add(client, token, "A2", status="Applied")
    add(client, token, "I1", status="Interview")
    add(client, token, "O1", status="Offer")
    response = client.get("/internships/stats", headers=auth(token))
    assert response.status_code == 200
    assert response.json() == {
        "total": 4,
        "applied": 2,
        "interview": 1,
        "offer": 1,
        "rejected": 0,
    }


def test_stats_for_a_new_user_are_all_zero(client, create_user):
    token = token_for(client, create_user, "a@example.com")
    response = client.get("/internships/stats", headers=auth(token))
    assert response.status_code == 200
    assert response.json() == {
        "total": 0,
        "applied": 0,
        "interview": 0,
        "offer": 0,
        "rejected": 0,
    }


def test_stats_only_count_own_internships(client, create_user):
    token_a = token_for(client, create_user, "a@example.com")
    token_b = token_for(client, create_user, "b@example.com")
    add(client, token_a, "A1")
    add(client, token_a, "A2")
    add(client, token_b, "B1")
    assert client.get("/internships/stats", headers=auth(token_a)).json()["total"] == 2
    assert client.get("/internships/stats", headers=auth(token_b)).json()["total"] == 1


def test_stats_require_login(client):
    assert client.get("/internships/stats").status_code == 401