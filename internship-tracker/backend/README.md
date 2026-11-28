# Internship Tracker Backend

FastAPI + SQLAlchemy backend for the Internship Tracker application.

## Structure

```text
backend/
├── app/
│   ├── __init__.py
│   ├── config.py     # Environment settings via pydantic-settings
│   ├── database.py   # SQLAlchemy engine, session factory, and get_db()
│   ├── main.py       # FastAPI app, startup table creation, CORS, /health
│   ├── models.py     # User, Internship, and Reminder ORM models
│   └── schemas.py    # Pydantic request/response schemas
├── .env.example      # Environment variable template
├── requirements.txt  # Python dependencies
└── README.md
```

## Setup (Virtual Environment)

From the `backend` directory:

### Windows (PowerShell)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

### macOS / Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

> Edit `.env` to set your own `SECRET_KEY`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD`. By default `DATABASE_URL` uses a local SQLite file (`internship_tracker.db`), so no Postgres installation is required.

## Run the Server

With the virtual environment activated inside `backend/`:

```bash
uvicorn app.main:app --reload --port 8000
```

Interactive API docs will be available at `http://127.0.0.1:8000/docs`.

## Test `/health`

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok","database":"connected"}
```
