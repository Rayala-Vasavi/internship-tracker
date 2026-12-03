"""Tests for signup, login and /auth/me."""

from datetime import datetime, timedelta, timezone

import jwt

from app.config import settings
from app.models import User

GOOD_PASSWORD = "Test@1234"


def signup(client, email="test1@example.com", password=GOOD_PASSWORD, **extra):
    body = {"name": "Test User", "email": email, "password": password, **extra}
    return client.post("/auth/signup", json=body)


def login(client, email="test1@example.com", password=GOOD_PASSWORD):
    return client.post("/auth/login", json={"email": email, "password": password})


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


# ---------- signup ----------

def test_signup_creates_user_without_exposing_password(client):
    response = signup(client)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test1@example.com"
    assert data["role"] == "user"
    assert data["login_count"] == 0
    assert "password" not in data
    assert "password_hash" not in data


def test_signup_lowercases_email(client):
    response = signup(client, email="MixedCase@Example.com")
    assert response.status_code == 201
    assert response.json()["email"] == "mixedcase@example.com"


def test_signup_duplicate_email_is_rejected(client):
    assert signup(client).status_code == 201
    assert signup(client).status_code == 409
    # Same email in different capitals counts as a duplicate too.
    assert signup(client, email="TEST1@EXAMPLE.COM").status_code == 409


def test_signup_short_password_is_rejected(client):
    assert signup(client, password="abc12").status_code == 422


def test_signup_cannot_choose_admin_role(client):
    response = signup(client, role="admin")
    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_password_is_stored_as_bcrypt_hash(client, session_factory):
    signup(client)
    with session_factory() as db:
        user = db.query(User).first()
        assert user.password_hash != GOOD_PASSWORD
        assert user.password_hash.startswith("$2b$")


# ---------- login ----------

def test_login_success_returns_token_and_counts_login(client):
    signup(client)
    response = login(client)
    assert response.status_code == 200
    data = response.json()
    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["user"]["login_count"] == 1


def test_wrong_password_and_unknown_email_look_identical(client):
    signup(client)
    wrong_password = login(client, password="WrongPass1")
    unknown_email = login(client, email="nobody@example.com")
    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


# ---------- /auth/me ----------

def test_me_with_valid_token(client):
    signup(client)
    token = login(client).json()["access_token"]
    response = client.get("/auth/me", headers=auth_header(token))
    assert response.status_code == 200
    assert response.json()["email"] == "test1@example.com"


def test_me_without_token_is_rejected(client):
    assert client.get("/auth/me").status_code == 401


def test_me_with_tampered_token_is_rejected(client):
    signup(client)
    token = login(client).json()["access_token"]
    response = client.get("/auth/me", headers=auth_header(token + "x"))
    assert response.status_code == 401


def test_me_with_expired_token_is_rejected(client):
    user_id = signup(client).json()["id"]
    payload = {
        "sub": str(user_id),
        "role": "user",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    assert client.get("/auth/me", headers=auth_header(token)).status_code == 401


def test_me_for_deleted_user_is_rejected(client, session_factory):
    user_id = signup(client).json()["id"]
    token = login(client).json()["access_token"]
    with session_factory() as db:
        db.delete(db.get(User, user_id))
        db.commit()
    assert client.get("/auth/me", headers=auth_header(token)).status_code == 401