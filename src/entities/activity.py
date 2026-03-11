"""Activity entity."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlmodel import Column, DateTime, Field, Relationship, SQLModel, func

from .activity_type import ActivityType

if TYPE_CHECKING:
    from .account import Account


class Activity(SQLModel, table=True):
    __tablename__ = "activity"  # type: ignore[assignment]

    id: int | None = Field(default=None, primary_key=True)
    account_id: int | None = Field(
        foreign_key="accounts.id", default=None, nullable=False
    )
    activity_type: ActivityType
    amount: int
    created_at: datetime | None = Field(
        default=None,
        sa_column=Column(DateTime, server_default=func.now()),
    )
    account: Account = Relationship(back_populates="activities")
