"""Reminder routes. Every query is limited to the logged-in user's own rows."""

from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Internship, Reminder, User
from app.schemas import ReminderCreate, ReminderOut, ReminderUpdate

router = APIRouter(prefix="/reminders", tags=["reminders"])

# These columns cannot be empty. A client may leave them out of an update,
# but may not set them to null. (internship_id MAY be null: it means 'unlink'.)
REQUIRED_FIELDS = ("title", "due_date", "done")


def _clean_title(value: str) -> str:
    """Trim spaces and reject a title that is blank after trimming."""
    value = value.strip()
    if not value:
        raise HTTPException(status_code=422, detail="Title cannot be blank.")
    return value


def _require_own_internship(db: Session, user: User, internship_id: int) -> None:
    """Raise 404 unless the internship exists AND belongs to this user.

    Missing and someone-else's give the same answer, so nobody can probe
    which internship ids exist.
    """
    owned = db.scalar(
        select(Internship.id).where(
            Internship.id == internship_id,
            Internship.user_id == user.id,
        )
    )
    if owned is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Internship not found.",
        )


def get_own_reminder(db: Session, user: User, reminder_id: int) -> Reminder:
    """Fetch a reminder only if it belongs to this user."""
    reminder = db.scalar(
        select(Reminder).where(
            Reminder.id == reminder_id,
            Reminder.user_id == user.id,
        )
    )
    if reminder is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found.",
        )
    return reminder


@router.post("", response_model=ReminderOut, status_code=status.HTTP_201_CREATED)
def create_reminder(
    payload: ReminderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a reminder owned by the logged-in user."""
    if payload.internship_id is not None:
        _require_own_internship(db, current_user, payload.internship_id)

    reminder = Reminder(
        # The owner always comes from the verified token, never from the body.
        user_id=current_user.id,
        internship_id=payload.internship_id,
        title=_clean_title(payload.title),
        due_date=payload.due_date,
    )
    db.add(reminder)
    db.commit()
    db.refresh(reminder)
    return reminder


@router.get("", response_model=list[ReminderOut])
def list_reminders(
    done: bool | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the logged-in user's reminders, soonest due date first.

    Optional filter: done=true or done=false.
    """
    query = select(Reminder).where(Reminder.user_id == current_user.id)
    if done is not None:
        query = query.where(Reminder.done == done)
    return db.scalars(query.order_by(Reminder.due_date, Reminder.id)).all()


# This route MUST stay above '/{reminder_id}', or 'upcoming' would be read
# as an id and fail.
@router.get("/upcoming", response_model=list[ReminderOut])
def upcoming_reminders(
    days: int = Query(default=7, ge=0, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Reminders that are not done and are due within the next N days.

    Overdue reminders are included, as in the original frontend.
    """
    limit = date.today() + timedelta(days=days)
    return db.scalars(
        select(Reminder)
        .where(
            Reminder.user_id == current_user.id,
            Reminder.done.is_(False),
            Reminder.due_date <= limit,
        )
        .order_by(Reminder.due_date, Reminder.id)
    ).all()


@router.get("/{reminder_id}", response_model=ReminderOut)
def get_reminder(
    reminder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get one of the logged-in user's reminders."""
    return get_own_reminder(db, current_user, reminder_id)


@router.patch("/{reminder_id}", response_model=ReminderOut)
def update_reminder(
    reminder_id: int,
    payload: ReminderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Change only the fields that were sent."""
    reminder = get_own_reminder(db, current_user, reminder_id)

    # exclude_unset=True keeps only the fields the client actually sent.
    data = payload.model_dump(exclude_unset=True)

    for field in REQUIRED_FIELDS:
        if field in data and data[field] is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null.")
    if "title" in data:
        data["title"] = _clean_title(data["title"])
    # Moving a reminder to another internship is checked too. Sending null
    # is allowed and simply removes the link.
    if data.get("internship_id") is not None:
        _require_own_internship(db, current_user, data["internship_id"])

    # ReminderUpdate has no user_id field, so ownership cannot be changed.
    for field, value in data.items():
        setattr(reminder, field, value)

    db.commit()
    db.refresh(reminder)
    return reminder


@router.delete("/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reminder(
    reminder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete one of the logged-in user's reminders."""
    reminder = get_own_reminder(db, current_user, reminder_id)
    db.delete(reminder)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)