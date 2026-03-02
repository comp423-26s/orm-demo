"""Activity routes: list ledger entries and per-account activity.

This router registers activity-related endpoints under the application
prefix so the endpoints are available at ``/api/activity`` and
``/api/accounts/{account_id}/activity``. The router is tagged as
`activity` for grouping in the OpenAPI UI.
"""

from fastapi import APIRouter, HTTPException

from entities import Activity
from services.account_service import AccountServiceDI
from services.activity_service import ActivityServiceDI

router = APIRouter(prefix="/api", tags=["activity"])


@router.get("/activity", response_model=list[Activity])
def list_activity(activity_svc: ActivityServiceDI) -> list[Activity]:
    return activity_svc.list_all()


@router.get("/accounts/{account_id}/activity", response_model=list[Activity])
def list_account_activity(
    account_id: int,
    account_svc: AccountServiceDI,
    activity_svc: ActivityServiceDI,
) -> list[Activity]:
    account = account_svc.get_by_id(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found.")
    return activity_svc.list_for_account(account)
