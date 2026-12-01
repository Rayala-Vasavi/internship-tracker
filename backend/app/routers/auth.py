"""Signup and login endpoints."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import TokenResponse, UserCreate, UserLogin, UserOut
from app.security import create_access_token, hash_password, verify_password 
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])

# A real hash of a throwaway password. When a login email does not exist we
# still check the typed password against this, so the response takes about
# the same time either way and attackers cannot discover which emails exist.
DUMMY_HASH = hash_password("not-a-real-password")


@router.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def signup(payload: UserCreate, db: Session = Depends(get_db)):
    """Create a new user account. The role is always 'user' here."""
    email = payload.email.lower().strip()
    name = payload.name.strip()
    if len(name) < 2:
        raise HTTPException(status_code=422, detail="Name must be at least 2 characters.")

    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    try:
        password_hash = hash_password(payload.password)
    except ValueError:
        # Non-English characters can push a password past bcrypt's 72-byte limit.
        raise HTTPException(status_code=422, detail="Password is too long.")

    user = User(name=name, email=email, password_hash=password_hash, role="user")
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # Two signups with the same email at the same moment.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    """Check the credentials, record the login, and return a signed token."""
    email = payload.email.lower().strip()
    user = db.scalar(select(User).where(User.email == email))

    stored_hash = user.password_hash if user else DUMMY_HASH
    password_ok = verify_password(payload.password, stored_hash)

    # One generic message for every failure.
    if user is None or not password_ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    user.login_count = (user.login_count or 0) + 1
    user.last_login = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.role)
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))
@router.get("/me", response_model=UserOut)
def read_me(current_user: User = Depends(get_current_user)):
    """Return the logged-in user. Protected: needs a valid token."""
    return current_user