"""Tests for creating the first admin from environment settings."""

import pytest
from sqlalchemy import select

from app import seed
from app.config import settings
from app.models import User
from app.security import verify_password


@pytest.fixture()
def seeded_env(monkeypatch, session_factory):
    """Point the seed at the test database and give it admin settings."""
    monkeypatch.setattr(seed, "SessionLocal", session_factory)
    monkeypatch.setattr(settings, "ADMIN_EMAIL", "Boss@Example.com")
    monkeypatch.setattr(settings, "ADMIN_PASSWORD", "a-long-admin-password")
    return session_factory


def all_users(factory):
    with factory() as db:
        return db.scalars(select(User)).all()


def test_seed_creates_admin_with_hashed_password(seeded_env):
    seed.seed_admin()
    users = all_users(seeded_env)
    assert len(users) == 1
    assert users[0].email == "boss@example.com"  # lowercased
    assert users[0].role == "admin"
    assert users[0].password_hash != "a-long-admin-password"
    assert verify_password("a-long-admin-password", users[0].password_hash)


def test_seed_twice_does_not_create_a_duplicate(seeded_env):
    seed.seed_admin()
    seed.seed_admin()
    assert len(all_users(seeded_env)) == 1


def test_seed_skips_when_settings_are_empty(seeded_env, monkeypatch):
    monkeypatch.setattr(settings, "ADMIN_EMAIL", "")
    seed.seed_admin()
    assert all_users(seeded_env) == []


def test_seed_skips_short_password(seeded_env, monkeypatch):
    monkeypatch.setattr(settings, "ADMIN_PASSWORD", "short")
    seed.seed_admin()
    assert all_users(seeded_env) == []


def test_seed_never_promotes_an_existing_user(seeded_env, create_user):
    create_user("boss@example.com", role="user")
    seed.seed_admin()
    users = all_users(seeded_env)
    assert len(users) == 1
    assert users[0].role == "user"


def test_changing_admin_email_leaves_the_old_admin_behind(seeded_env, monkeypatch):
    # Documents a known limitation: the seed identifies the admin by email.
    seed.seed_admin()
    monkeypatch.setattr(settings, "ADMIN_EMAIL", "new-boss@example.com")
    seed.seed_admin()
    assert len(all_users(seeded_env)) == 2