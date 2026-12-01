"""Create the first admin account from environment variables."""

import logging

from sqlalchemy import select

from app.config import settings
from app.database import SessionLocal
from app.models import User
from app.security import hash_password

logger = logging.getLogger("uvicorn.error")


def seed_admin() -> None:
    """Create the admin user if ADMIN_EMAIL and ADMIN_PASSWORD are set.

    Safe to run on every startup: it never creates duplicates, never
    overwrites an existing password, and never promotes an existing user.
    """
    email = settings.ADMIN_EMAIL.strip().lower()
    password = settings.ADMIN_PASSWORD

    if not email or not password:
        logger.warning("ADMIN_EMAIL or ADMIN_PASSWORD not set. Skipping admin seeding.")
        return
    if len(password) < 8:
        logger.warning("ADMIN_PASSWORD is shorter than 8 characters. Skipping admin seeding.")
        return

    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == email))
        if existing is not None:
            if existing.role != "admin":
                # Never auto-promote: someone could have registered this email
                # through public signup before the admin was created.
                logger.warning(
                    "A non-admin account already uses ADMIN_EMAIL. Not promoting it."
                )
            return

        try:
            password_hash = hash_password(password)
        except ValueError:
            logger.warning("ADMIN_PASSWORD is too long for bcrypt. Skipping admin seeding.")
            return

        db.add(User(name="Admin", email=email, password_hash=password_hash, role="admin"))
        db.commit()
        logger.info("Admin account created.")