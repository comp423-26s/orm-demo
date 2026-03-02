"""Account routes: list/get accounts and transfers.

This router hosts account-focused endpoints and registers under the
`account` route group (tag). Paths are mounted at the application prefix
so routes appear as ``/api/accounts``, ``/api/accounts/{id}``, and
``/api/transfers`` (via the included router prefix).
"""

from fastapi import APIRouter, HTTPException

from entities import Account
from models.transfer import TransferRequest, TransferResponse
from services.account_service import AccountServiceDI
from services.activity_service import ActivityServiceDI

router = APIRouter(prefix="/api", tags=["account"])


@router.get("/accounts", response_model=list[Account])
def list_accounts(account_svc: AccountServiceDI) -> list[Account]:
    return account_svc.list_all()


@router.get("/accounts/{account_id}", response_model=Account)
def get_account(account_id: int, account_svc: AccountServiceDI) -> Account:
    account = account_svc.get_by_id(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found.")
    return account


@router.post("/transfers", response_model=TransferResponse)
def create_transfer(
    body: TransferRequest,
    account_svc: AccountServiceDI,
    activity_svc: ActivityServiceDI,
) -> TransferResponse:
    from_account = account_svc.get_by_id(body.from_account_id)
    if from_account is None:
        raise HTTPException(
            status_code=404,
            detail=f"Source account {body.from_account_id} not found.",
        )

    to_account = account_svc.get_by_id(body.to_account_id)
    if to_account is None:
        raise HTTPException(
            status_code=404,
            detail=f"Destination account {body.to_account_id} not found.",
        )

    try:
        withdrawal, deposit = activity_svc.transfer(
            from_account, to_account, body.amount
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return TransferResponse(withdrawal=withdrawal, deposit=deposit)
