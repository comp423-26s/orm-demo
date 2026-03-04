"""Service-level tests for AccountService.

These tests verify query logic, constraints, and business rules against a
real PostgreSQL test database. Each test gets a fresh schema via the
``session`` fixture defined in ``conftest.py``.
"""

import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from entities import Account
from services.account_service import AccountService


@pytest.fixture
def account_svc(session: Session) -> AccountService:
    """Provide an AccountService backed by the test session."""
    return AccountService(session)


@pytest.mark.integration
def test_list_all_empty(account_svc: AccountService) -> None:
    """An empty database should return an empty list."""
    # Arrange – no data inserted; the fresh schema is the starting state.

    # Act

    # Assert
    ...


@pytest.mark.integration
def test_list_all_returns_accounts(
    account_svc: AccountService, session: Session
) -> None:
    """After inserting accounts, list_all should return them."""
    # Arrange

    # Act

    # Assert
    ...


@pytest.mark.integration
def test_get_by_id(account_svc: AccountService, session: Session) -> None:
    """get_by_id should return the matching account."""
    # Arrange
    account = Account(owner="SpongeBob", email="spongebob@unc.edu", balance=500)
    session.add(account)
    session.commit()
    session.refresh(account)
    assert account.id is not None

    # Act
    found = account_svc.get_by_id(account.id)

    # Assert
    assert found is not None
    assert found.owner == "SpongeBob"
    assert found.balance == 500


@pytest.mark.integration
def test_get_by_id_not_found(account_svc: AccountService) -> None:
    """get_by_id should return None for a missing account."""
    # Arrange – no data inserted; any id will be absent.

    # Act
    result = account_svc.get_by_id(999)

    # Assert
    assert result is None


@pytest.mark.integration
def test_duplicate_email_raises(session: Session) -> None:
    """The unique constraint on email should raise IntegrityError."""
    # Arrange
    session.add(Account(owner="SpongeBob", email="spongebob@unc.edu"))
    session.commit()
    session.add(Account(owner="Patrick", email="spongebob@unc.edu"))

    # Act & Assert
    with pytest.raises(IntegrityError):
        session.commit()
