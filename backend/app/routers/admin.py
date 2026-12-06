"""Admin routes. The whole router is locked to admins."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.models import Internship, User
from app.schemas import AdminStats, AdminUserOut

# dependencies=[...] runs require_admin before EVERY route in this router,
# so a new route added here is protected without remembering to add a check.
router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_admin)],
)


@router.get("/users", response_model=list[AdminUserOut])
def list_users(db: Session = Depends(get_db)):
    """Regular users with activity numbers. Admin accounts are not listed.

    Only counts are returned, never the contents of anyone's applications.
    """
    rows = db.execute(
        select(User, func.count(Internship.id))
        # outerjoin keeps users who have zero internships (count 0).
        .outerjoin(Internship, Internship.user_id == User.id)
        .where(User.role == "user")
        .group_by(User.id)
        .order_by(User.created_at, User.id)
    ).all()
    return [
        AdminUserOut(
            id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
            created_at=user.created_at,
            last_login=user.last_login,
            login_count=user.login_count,
            internship_count=count,
        )
        for user, count in rows
    ]


@router.get("/stats", response_model=AdminStats)
def admin_stats(db: Session = Depends(get_db)):
    """Numbers for the admin summary cards."""
    # 'Today' is the current UTC day. Timestamps are stored in UTC.
    start_of_today = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    is_user = User.role == "user"

    return AdminStats(
        total_users=db.scalar(select(func.count(User.id)).where(is_user)),
        active_today=db.scalar(
            select(func.count(User.id)).where(is_user, User.last_login >= start_of_today)
        ),
        total_logins=db.scalar(
            select(func.coalesce(func.sum(User.login_count), 0)).where(is_user)
        ),
        total_internships=db.scalar(select(func.count(Internship.id))),
    )
