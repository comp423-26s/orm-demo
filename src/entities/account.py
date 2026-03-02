"""Account entity."""

from typing import TYPE_CHECKING

from sqlmodel import Column, Field, Relationship, SQLModel, String

if TYPE_CHECKING:
    from .activity import Activity


class Account(SQLModel, table=True):
    __tablename__ = "accounts"  # type: ignore[assignment]

    id: int | None = Field(default=None, primary_key=True)
    owner: str
    email: str = Field(sa_column=Column(String, unique=True, nullable=False))
    balance: int = Field(default=0)
    activities: list["Activity"] = Relationship(back_populates="account")
