"""Shared test setup: a fresh in-memory database for every test."""

import os

# These must be set BEFORE any app import, because the app reads its
# settings when it is imported. Fake values only: nothing real is used.
os.environ["SECRET_KEY"] = "test-only-secret-key-not-used-anywhere-else-0123456789"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["ADMIN_EMAIL"] = ""
os.environ["ADMIN_PASSWORD"] = ""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import User
from app.security import hash_password


@pytest.fixture()
def session_factory():
    """A brand-new in-memory database, created before and dropped after each test."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # keep one shared connection so the memory DB persists
    )
    Base.metadata.create_all(bind=engine)
    yield sessionmaker(bind=engine)
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def override_get_db(session_factory):
    """A replacement for get_db that hands out sessions on the test database."""

    def _override():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    return _override


@pytest.fixture()
def client(override_get_db):
    """A test client for the real app, wired to the test database.

    Used without 'with', so startup (and the real admin seeding) never runs.
    """
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture()
def create_user(session_factory):
    """Insert a user straight into the test database and return its id."""

    def _create(email, password="Test@1234", role="user", name="Test User"):
        with session_factory() as db:
            user = User(
                name=name,
                email=email,
                password_hash=hash_password(password),
                role=role,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return user.id

    return _create