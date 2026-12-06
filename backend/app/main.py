"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

# Import models before calling create_all so SQLAlchemy registers every table.
from app import models  # noqa: F401
from app.config import settings
from app.database import Base, engine, get_db
from app.routers import admin, auth, internships, reminders  # CHANGED: added admin
from app.schemas import HealthResponse
from app.seed import seed_admin


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Create database tables, then seed the admin, on application startup."""
    Base.metadata.create_all(bind=engine)
    seed_admin()
    yield


app = FastAPI(
    title="Internship Tracker API",
    version="0.1.0",
    lifespan=lifespan,
)

# Allow the static frontend origin(s) configured in ALLOWED_ORIGINS to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(internships.router)
app.include_router(reminders.router)
app.include_router(admin.router)  # NEW


@app.get("/health", response_model=HealthResponse, tags=["health"])
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    """Verify the API is running and can execute a simple database query."""
    db.execute(text("SELECT 1"))
    return HealthResponse(status="ok", database="connected")