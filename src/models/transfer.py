"""Transfer request/response models using SQLModel (no backing tables).

These extend `SQLModel` so they act like Pydantic models for FastAPI
but are not declared as database tables (no `table=True`).
"""

from sqlmodel import Field, SQLModel

from entities import Activity


class TransferRequest(SQLModel):
    from_account_id: int = Field(
        ..., description="Primary-key id of the account to withdraw from."
    )
    to_account_id: int = Field(
        ..., description="Primary-key id of the account to deposit into."
    )
    amount: int = Field(..., gt=0, description="Positive dollar amount to transfer.")


class TransferResponse(SQLModel):
    withdrawal: Activity
    deposit: Activity
