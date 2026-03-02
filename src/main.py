"""FastAPI application entry-point.

This module creates the ``app`` instance that ``uvicorn`` serves and
registers all routers.

Database setup is intentionally **not** done here.  Run the reset/seed
script once before starting the server for the first time::

    uv run python -m reset_db

All database concerns (engine, session, schema helpers) live in ``db.py``.
"""

from fastapi import FastAPI

from routes.account import router as account_router
from routes.activity import router as activity_router

app = FastAPI(
    title="Bank Demo API",
    description="A small demo API for learning SQLModel and FastAPI.",
)
app.include_router(account_router)
app.include_router(activity_router)
