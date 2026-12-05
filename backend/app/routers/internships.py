"""Internship routes. Every query is limited to the logged-in user's own rows."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Internship, Reminder, User
from app.schemas import (
    InternshipCreate,
    InternshipOut,
    InternshipStats,
    InternshipStatus,
    InternshipUpdate,
)

router = APIRouter(prefix="/internships", tags=["internships"])

# These columns cannot be empty in the database. A client may leave them out
# of an update, but may not set them to null.
REQUIRED_FIELDS = ("company", "role", "status", "date_applied", "notes")


def _clean(value: str, label: str) -> str:
    """Trim spaces and reject values that are blank after trimming."""
    value = value.strip()
    if not value:
        raise HTTPException(status_code=422, detail=f"{label} cannot be blank.")
    return value


def get_own_internship(db: Session, user: User, internship_id: int) -> Internship:
    """Fetch an internship only if it belongs to this user.

    The ownership rule is part of the query itself, so there is no way to
    load someone else's row by accident. A missing row and someone else's
    row give the same 404, so nobody can probe which ids exist.
    """
    internship = db.scalar(
        select(Internship).where(
            Internship.id == internship_id,
            Internship.user_id == user.id,
        )
    )
    if internship is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Internship not found.",
        )
    return internship


@router.post("", response_model=InternshipOut, status_code=status.HTTP_201_CREATED)
def create_internship(
    payload: InternshipCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create an internship owned by the logged-in user."""
    internship = Internship(
        # The owner always comes from the verified token, never from the body.
        user_id=current_user.id,
        company=_clean(payload.company, "Company"),
        role=_clean(payload.role, "Role"),
        status=payload.status,
        date_applied=payload.date_applied,
        interview_date=payload.interview_date,
        notes=payload.notes.strip(),
    )
    db.add(internship)
    db.commit()
    db.refresh(internship)
    return internship


@router.get("", response_model=list[InternshipOut])
def list_internships(
    q: str | None = Query(default=None, max_length=100),
    status_filter: InternshipStatus | None = Query(default=None, alias="status"),
    applied_from: date | None = None,
    applied_to: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the logged-in user's internships, newest application first.

    Optional filters: q (searches company and role), status, and an
    applied_from / applied_to date range. Filters can be combined.
    """
    if applied_from and applied_to and applied_from > applied_to:
        raise HTTPException(
            status_code=422,
            detail="applied_from must not be after applied_to.",
        )

    # The ownership rule comes first. Every filter below only narrows it.
    query = select(Internship).where(Internship.user_id == current_user.id)

    if q and q.strip():
        term = q.strip()
        # autoescape=True makes '%' and '_' plain characters, so typing '%'
        # does not match everything.
        query = query.where(
            or_(
                Internship.company.icontains(term, autoescape=True),
                Internship.role.icontains(term, autoescape=True),
            )
        )
    if status_filter:
        query = query.where(Internship.status == status_filter)
    if applied_from:
        query = query.where(Internship.date_applied >= applied_from)
    if applied_to:
        query = query.where(Internship.date_applied <= applied_to)

    return db.scalars(
        query.order_by(Internship.date_applied.desc(), Internship.id.desc())
    ).all()


# This route MUST stay above '/{internship_id}'. FastAPI tries routes in
# order, and '/stats' would otherwise be read as an id and fail.
@router.get("/stats", response_model=InternshipStats)
def internship_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Counts for the dashboard, covering only the logged-in user's data."""
    rows = db.execute(
        select(Internship.status, func.count(Internship.id))
        .where(Internship.user_id == current_user.id)
        .group_by(Internship.status)
    ).all()
    counts = {name: count for name, count in rows}
    return InternshipStats(
        total=sum(counts.values()),
        applied=counts.get("Applied", 0),
        interview=counts.get("Interview", 0),
        offer=counts.get("Offer", 0),
        rejected=counts.get("Rejected", 0),
    )


@router.get("/{internship_id}", response_model=InternshipOut)
def get_internship(
    internship_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get one of the logged-in user's internships."""
    return get_own_internship(db, current_user, internship_id)


@router.patch("/{internship_id}", response_model=InternshipOut)
def update_internship(
    internship_id: int,
    payload: InternshipUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Change only the fields that were sent."""
    internship = get_own_internship(db, current_user, internship_id)

    # exclude_unset=True keeps only the fields the client actually sent.
    data = payload.model_dump(exclude_unset=True)

    for field in REQUIRED_FIELDS:
        if field in data and data[field] is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null.")
    if "company" in data:
        data["company"] = _clean(data["company"], "Company")
    if "role" in data:
        data["role"] = _clean(data["role"], "Role")
    if "notes" in data:
        data["notes"] = data["notes"].strip()

    # InternshipUpdate has no user_id field, so ownership cannot be changed.
    for field, value in data.items():
        setattr(internship, field, value)

    db.commit()
    db.refresh(internship)
    return internship


@router.delete("/{internship_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_internship(
    internship_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an internship and its reminders."""
    internship = get_own_internship(db, current_user, internship_id)
    # Delete the reminders explicitly so this works even if the database's
    # own cascade rule is switched off.
    db.execute(delete(Reminder).where(Reminder.internship_id == internship.id))
    db.delete(internship)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)