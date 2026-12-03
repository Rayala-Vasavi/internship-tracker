"""Tests for the require_admin dependency, using a tiny throwaway app."""

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.database import get_db
from app.dependencies import require_admin
from app.models import User
from app.security import create_access_token


@pytest.fixture()
def admin_client(override_get_db):
    mini = FastAPI()

    @mini.get("/admin-only")
    def admin_only(user: User = Depends(require_admin)):
        return {"email": user.email, "role": user.role}

    mini.dependency_overrides[get_db] = override_get_db
    return TestClient(mini)


def header(token):
    return {"Authorization": f"Bearer {token}"}


def test_admin_can_access(admin_client, create_user):
    admin_id = create_user("admin@example.com", role="admin")
    token = create_access_token(admin_id, "admin")
    response = admin_client.get("/admin-only", headers=header(token))
    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_regular_user_is_forbidden(admin_client, create_user):
    user_id = create_user("user@example.com", role="user")
    token = create_access_token(user_id, "user")
    assert admin_client.get("/admin-only", headers=header(token)).status_code == 403


def test_no_token_is_unauthorized(admin_client):
    assert admin_client.get("/admin-only").status_code == 401


def test_token_claiming_admin_does_not_make_a_user_admin(admin_client, create_user):
    # The token says 'admin', but the database says 'user'. The database wins.
    user_id = create_user("user@example.com", role="user")
    token = create_access_token(user_id, "admin")
    assert admin_client.get("/admin-only", headers=header(token)).status_code == 403


def test_demoted_admin_loses_access_immediately(admin_client, create_user, session_factory):
    admin_id = create_user("admin@example.com", role="admin")
    token = create_access_token(admin_id, "admin")
    assert admin_client.get("/admin-only", headers=header(token)).status_code == 200

    with session_factory() as db:
        db.get(User, admin_id).role = "user"
        db.commit()

    assert admin_client.get("/admin-only", headers=header(token)).status_code == 403