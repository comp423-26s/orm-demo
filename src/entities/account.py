"""Account entity."""

from sqlmodel import Column, Field, SQLModel, String


class Account(SQLModel, table=True):
    __tablename__ = "accounts"  # type: ignore[assignment]

    id: int | None = Field(default=None, primary_key=True)
    owner: str
    email: str = Field(sa_column=Column(String, unique=True, nullable=False))
    balance: int = Field(default=0)
