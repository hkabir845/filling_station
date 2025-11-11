# Filling Station ERP - Backend

FastAPI-based backend for Filling Station ERP system.

## Quick Start

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file (copy from `.env.example`)

4. Run migrations:
```bash
alembic upgrade head
```

5. Run server:
```bash
uvicorn app.main:app --reload
```

## API Documentation

Visit `http://localhost:8000/api/docs` for interactive API documentation.

## Project Structure

```
backend/
├── app/
│   ├── models/          # SQLAlchemy models
│   ├── schemas/         # Pydantic schemas
│   ├── api/             # API routes
│   ├── utils/           # Utilities (auth, etc.)
│   ├── config.py        # Configuration
│   ├── database.py      # Database setup
│   └── main.py          # FastAPI app
├── alembic/             # Database migrations
├── requirements.txt     # Dependencies
└── README.md
```

## Database Migrations

Create new migration:
```bash
alembic revision --autogenerate -m "description"
```

Apply migrations:
```bash
alembic upgrade head
```

Rollback:
```bash
alembic downgrade -1
```

















