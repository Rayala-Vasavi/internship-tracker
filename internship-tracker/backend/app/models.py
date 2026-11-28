"""SQLAlchemy ORM models for users, internships, and reminders."""

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    """Registered application user (standard user or admin)."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('user', 'admin')", name="ck_users_role"),
    )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="user")
    login_count = Column(Integer, nullable=False, default=0)
    last_login = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # Deleting a user cascades to their internships and reminders.
    internships = relationship(
        "Internship", back_populates="user", cascade="all, delete-orphan"
    )
    reminders = relationship(
        "Reminder", back_populates="user", cascade="all, delete-orphan"
    )


class Internship(Base):
    """Internship application tracked by a user."""

    __tablename__ = "internships"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    company = Column(String(150), nullable=False)
    role = Column(String(150), nullable=False)
    status = Column(String(50), nullable=False, default="Applied")
    date_applied = Column(Date, nullable=False)
    interview_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=False, default="")
    created_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    user = relationship("User", back_populates="internships")
    # `passive_deletes=True` lets the database execute ON DELETE CASCADE directly.
    reminders = relationship(
        "Reminder",
        back_populates="internship",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class Reminder(Base):
    """Follow-up reminder belonging to a user and optionally linked to an internship."""

    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    internship_id = Column(
        Integer,
        ForeignKey("internships.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    title = Column(String(200), nullable=False)
    due_date = Column(Date, nullable=False)
    done = Column(Boolean, nullable=False, default=False)
    created_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user = relationship("User", back_populates="reminders")
    internship = relationship("Internship", back_populates="reminders")
