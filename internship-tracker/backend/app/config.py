"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings backed by environment variables and `.env`."""

    # Default to a local SQLite database so the app runs without Postgres.
    DATABASE_URL: str = "sqlite:///./internship_tracker.db"

    # Security and bootstrap settings must be supplied via environment / .env
    # rather than hard-coded in source code.
    SECRET_KEY: str = ""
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
