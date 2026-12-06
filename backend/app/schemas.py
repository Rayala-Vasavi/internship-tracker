"""Pydantic schemas for request validation and API responses."""

from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

UserRole = Literal["user", "admin"]
InternshipStatus = Literal["Applied", "Interview", "Offer", "Rejected"]


# ─── Users ───────────────────────────────────────────────────────────────────


class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=72)


class UserOut(UserBase):
    id: int
    role: UserRole
    login_count: int
    last_login: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=72)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
    
class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=72)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ─── Internships ─────────────────────────────────────────────────────────────


class InternshipBase(BaseModel):
    company: str = Field(..., min_length=1, max_length=150)
    role: str = Field(..., min_length=1, max_length=150)
    status: InternshipStatus = "Applied"
    date_applied: date
    interview_date: Optional[date] = None
    notes: str = ""


class InternshipCreate(InternshipBase):
    pass


class InternshipUpdate(BaseModel):
    company: Optional[str] = Field(default=None, min_length=1, max_length=150)
    role: Optional[str] = Field(default=None, min_length=1, max_length=150)
    status: Optional[InternshipStatus] = None
    date_applied: Optional[date] = None
    interview_date: Optional[date] = None
    notes: Optional[str] = None


class InternshipOut(InternshipBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
    
class InternshipStats(BaseModel):
    total: int
    applied: int
    interview: int
    offer: int
    rejected: int


# ─── Reminders ───────────────────────────────────────────────────────────────


class ReminderBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    due_date: date
    internship_id: Optional[int] = None


class ReminderCreate(ReminderBase):
    pass


class ReminderUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    due_date: Optional[date] = None
    done: Optional[bool] = None
    internship_id: Optional[int] = None


class ReminderOut(ReminderBase):
    id: int
    user_id: int
    done: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ─── Health ──────────────────────────────────────────────────────────────────


class HealthResponse(BaseModel):
    status: str
    database: str

# ─── Admin ───


class AdminUserOut(BaseModel):
    id: int
    name: str
    email: str
    role: UserRole
    created_at: datetime
    last_login: Optional[datetime] = None
    login_count: int
    internship_count: int


class AdminStats(BaseModel):
    total_users: int
    active_today: int
    total_logins: int
    total_internships: int