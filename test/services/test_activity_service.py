"""Service-level tests for ActivityService.

These tests verify transfer logic, ledger entries, and queries against a
real PostgreSQL test database. Each test gets a fresh schema via the
``session`` fixture defined in ``conftest.py``.
"""

import pytest
from sqlmodel import Session

from entities import Account, ActivityType
from services.activity_service import ActivityService


@pytest.fixture
def activity_svc(session: Session) -> ActivityService:
    """Provide an ActivityService backed by the test session."""
    return ActivityService(session)


def _seed_two_accounts(session: Session) -> tuple[Account, Account]:
    """Helper to create two accounts for transfer tests."""
    alice = Account(owner="Alice", email="alice@unc.edu", balance=500)
    bob = Account(owner="Bob", email="bob@unc.edu", balance=250)
    session.add_all([alice, bob])
    session.commit()
    session.refresh(alice)
    session.refresh(bob)
    return alice, bob


@pytest.mark.integration
def test_transfer_creates_activity(
    activity_svc: ActivityService, session: Session
) -> None:
    """A transfer should create a WD and DEP activity row."""
    # Arrange
    alice, bob = _seed_two_accounts(session)

    # Act
    withdrawal, deposit = activity_svc.transfer(alice, bob, 200)

    # Assert
    assert withdrawal.activity_type == ActivityType.WD
    assert withdrawal.amount == 200
    assert deposit.activity_type == ActivityType.DEP
    assert deposit.amount == 200


@pytest.mark.integration
def test_transfer_updates_balances(
    activity_svc: ActivityService, session: Session
) -> None:
    """A transfer should debit the source and credit the destination."""
    # Arrange

    # Act

    # Assert
    ...


@pytest.mark.integration
def test_transfer_insufficient_funds(
    activity_svc: ActivityService, session: Session
) -> None:
    """Transferring more than the source balance should raise ValueError."""
    # Arrange
    alice, bob = _seed_two_accounts(session)

    # Act & Assert
    with pytest.raises(ValueError, match="Insufficient funds"):
        activity_svc.transfer(alice, bob, 999)


@pytest.mark.integration
def test_transfer_negative_amount(
    activity_svc: ActivityService, session: Session
) -> None:
    """Transferring a negative amount should raise ValueError."""
    # Arrange
    alice, bob = _seed_two_accounts(session)

    # Act & Assert
    with pytest.raises(ValueError, match="positive"):
        activity_svc.transfer(alice, bob, -100)


@pytest.mark.integration
def test_list_all_activity(activity_svc: ActivityService, session: Session) -> None:
    """After a transfer, list_all should return both activity rows."""
    # Arrange
    alice, bob = _seed_two_accounts(session)
    activity_svc.transfer(alice, bob, 100)

    # Act
    all_activity = activity_svc.list_all()

    # Assert – one WD + one DEP
    assert len(all_activity) == 2


@pytest.mark.integration
def test_list_for_account(activity_svc: ActivityService, session: Session) -> None:
    """list_for_account should return only that account's activity."""
    # Arrange
    alice, bob = _seed_two_accounts(session)
    activity_svc.transfer(alice, bob, 100)

    # Act
    alice_activity = activity_svc.list_for_account(alice)

    # Assert
    assert len(alice_activity) == 1
    assert alice_activity[0].activity_type == ActivityType.WD
