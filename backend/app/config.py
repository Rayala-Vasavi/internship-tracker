"""Application configuration loaded from environment variables."""

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings backed by environment variables and `.env`."""

    # Default to a local SQLite database so the app runs without Postgres.
    DATABASE_URL: str = "sqlite:///./internship_tracker.db"

    # REQUIRED: no default, so the app refuses to start without it.
    SECRET_KEY: str

    # JWT settings
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Optional: used to create the first admin on startup (see Step 2D).
    ADMIN_EMAIL: str = ""
    ADMIN_PASSWORD: str = ""

    # Comma-separated list of frontend origins allowed to make CORS requests.
    ALLOWED_ORIGINS: str = (
        "http://localhost:5500,http://127.0.0.1:5500,http://localhost:3000"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("SECRET_KEY")
    @classmethod
    def secret_key_must_be_strong(cls, value: str) -> str:
        """Reject short keys, because they are easy to brute-force."""
        if len(value) < 32:
            raise ValueError(
                "SECRET_KEY must be at least 32 characters. Generate one with: "
                'python -c "import secrets; print(secrets.token_hex(32))"'
            )
        return value

    @property
    def allowed_origins_list(self) -> list[str]:
        """Parse ALLOWED_ORIGINS into a clean list of origin URLs."""
        return [
            origin.strip()
            for origin in self.ALLOWED_ORIGINS.split(",")
            if origin.strip()
        ]


# Module-level singleton imported by the rest of the application.
settings = Settings()