"""Activity entity."""

from datetime import datetime

from sqlmodel import Column, DateTime, Field, SQLModel, func

from .activity_type import ActivityType


class Activity(SQLModel, table=True):
    __tablename__ = "activity"  # type: ignore[assignment]

    id: int | None = Field(default=None, primary_key=True)
    account_id: int = Field(foreign_key="accounts.id")
    activity_type: ActivityType
    amount: int
    created_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime, server_default=func.now()),
    )
