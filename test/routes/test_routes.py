"""Integration tests for the account and activity HTTP routes.

These tests exercise the full request → response cycle using FastAPI's
``TestClient``. The production ``get_session`` dependency is overridden so
that all requests hit the test PostgreSQL database.
"""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlmodel import Session, SQLModel

from db import get_session
from entities import Account
from main import app


@pytest.fixture
def client(engine: Engine) -> Generator[TestClient, None, None]:
    """Provide a test client with overridden session dependency."""
    SQLModel.metadata.create_all(engine)

    def get_test_session() -> Generator[Session, None, None]:
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    yield TestClient(app)
    app.dependency_overrides.clear()
    SQLModel.metadata.drop_all(engine)


@pytest.mark.integration
def test_get_account_not_found(client: TestClient) -> None:
    """GET /api/accounts/999 should return 404."""
    # Arrange – no data inserted; id 999 will not exist.

    # Act
    response = client.get("/api/accounts/999")

    # Assert
    assert response.status_code == 404


@pytest.mark.integration
def test_list_accounts_with_data(client: TestClient, engine: Engine) -> None:
    """GET /api/accounts should return seeded accounts."""
    # Arrange
    with Session(engine) as session:
        session.add(Account(owner="SpongeBob", email="spongebob@unc.edu", balance=500))
        session.commit()

    # Act
    response = client.get("/api/accounts")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["owner"] == "SpongeBob"


@pytest.mark.integration
def test_get_account_by_id(client: TestClient, engine: Engine) -> None:
    """GET /api/accounts/{id} should return the matching account."""
    # Arrange
    with Session(engine) as session:
        account = Account(owner="Patrick", email="patrick@unc.edu", balance=1000)
        session.add(account)
        session.commit()
        session.refresh(account)
        account_id = account.id

    # Act
    response = client.get(f"/api/accounts/{account_id}")

    # Assert
    assert response.status_code == 200
    assert response.json()["owner"] == "Patrick"


@pytest.mark.integration
def test_list_activity_empty(client: TestClient) -> None:
    """GET /api/activity on an empty DB should return []."""
    # Arrange – no data inserted; the fresh schema is the starting state.

    # Act
    response = client.get("/api/activity")

    # Assert
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.integration
def test_transfer_success(client: TestClient, engine: Engine) -> None:
    """POST /api/transfers should move funds and return activity rows."""
    # Arrange
    with Session(engine) as session:
        alice = Account(owner="Alice", email="alice@unc.edu", balance=500)
        bob = Account(owner="Bob", email="bob@unc.edu", balance=250)
        session.add_all([alice, bob])
        session.commit()
        session.refresh(alice)
        session.refresh(bob)
        alice_id = alice.id
        bob_id = bob.id

    # Act
    response = client.post(
        "/api/transfers",
        json={"from_account_id": alice_id, "to_account_id": bob_id, "amount": 200},
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["withdrawal"]["activity_type"] == "WD"
    assert data["deposit"]["activity_type"] == "DEP"


@pytest.mark.integration
def test_transfer_insufficient_funds(client: TestClient, engine: Engine) -> None:
    """POST /api/transfers with insufficient funds should return 400."""
    # Arrange
    with Session(engine) as session:
        alice = Account(owner="Alice", email="alice@unc.edu", balance=100)
        bob = Account(owner="Bob", email="bob@unc.edu", balance=250)
        session.add_all([alice, bob])
        session.commit()
        session.refresh(alice)
        session.refresh(bob)
        alice_id = alice.id
        bob_id = bob.id

    # Act
    response = client.post(
        "/api/transfers",
        json={"from_account_id": alice_id, "to_account_id": bob_id, "amount": 500},
    )

    # Assert
    assert response.status_code == 400


@pytest.mark.integration
def test_transfer_to_account_not_found(client: TestClient, engine: Engine) -> None:
    """POST /api/transfers where only the destination account is missing returns 404."""
    # Arrange
    with Session(engine) as session:
        alice = Account(owner="Alice", email="alice@unc.edu", balance=500)
        session.add(alice)
        session.commit()
        session.refresh(alice)
        alice_id = alice.id

    # Act
    response = client.post(
        "/api/transfers",
        json={"from_account_id": alice_id, "to_account_id": 999, "amount": 100},
    )

    # Assert
    assert response.status_code == 404


@pytest.mark.integration
def test_list_account_activity(client: TestClient, engine: Engine) -> None:
    """GET /api/accounts/{id}/activity should return that account's activity rows."""
    # Arrange
    with Session(engine) as session:
        alice = Account(owner="Alice", email="alice@unc.edu", balance=500)
        bob = Account(owner="Bob", email="bob@unc.edu", balance=250)
        session.add_all([alice, bob])
        session.commit()
        session.refresh(alice)
        session.refresh(bob)
        alice_id = alice.id
        bob_id = bob.id
    client.post(
        "/api/transfers",
        json={"from_account_id": alice_id, "to_account_id": bob_id, "amount": 100},
    )

    # Act
    response = client.get(f"/api/accounts/{alice_id}/activity")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["activity_type"] == "WD"


@pytest.mark.integration
def test_list_account_activity_not_found(client: TestClient) -> None:
    """GET /api/accounts/{id}/activity for a missing account should return 404."""
    # Arrange – no data inserted; id 999 will not exist.

    # Act
    response = client.get("/api/accounts/999/activity")

    # Assert
    assert response.status_code == 404


@pytest.mark.integration
def test_transfer_account_not_found(client: TestClient) -> None:
    """POST /api/transfers with a missing account should return 404."""
    # Arrange – no data inserted; both account ids will be absent.

    # Act
    response = client.post(
        "/api/transfers",
        json={"from_account_id": 999, "to_account_id": 998, "amount": 100},
    )

    # Assert
    assert response.status_code == 404
