"""SQLite persistence for ClearCut.

A single-file database that survives restarts. Swap DB_URL for a Postgres
DSN (and drop the sqlite-only connect_args) to move to a real server later —
the models and queries stay identical.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlmodel import Field, Session, SQLModel, create_engine

DB_URL = "sqlite:///clearcut.db"

engine = create_engine(DB_URL, connect_args={"check_same_thread": False})


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Unlock(SQLModel, table=True):
    """A paid, single-use token that unlocks one full-resolution export."""

    id: int | None = Field(default=None, primary_key=True)
    token: str = Field(index=True, unique=True)
    amount: str = "2.00"
    currency: str = "USD"
    created_at: datetime = Field(default_factory=_utcnow)
    used_at: datetime | None = None


class UsageEvent(SQLModel, table=True):
    """Lightweight audit trail — one row per removal, for quota/analytics."""

    id: int | None = Field(default=None, primary_key=True)
    kind: str  # "preview" | "full"
    created_at: datetime = Field(default_factory=_utcnow)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


def get_session() -> Session:
    return Session(engine)
