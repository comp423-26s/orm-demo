"""Shared configuration, hooks, and fixtures for the test suite.

The `conftest.py` file is a special pytest file that allows for the sharing of fixtures
across multiple files, as well as the implementation of pytest hooks to customize the test
execution lifecycle (e.g., adding command-line options or modifying how tests are collected).
"""

from collections.abc import Generator

import pytest
from sqlalchemy import Engine
from sqlmodel import Session, SQLModel, create_engine

TEST_DATABASE_URL = "postgresql://postgres:mysecretpassword@db:5432/bank_test"


@pytest.fixture(scope="session")
def engine() -> Engine:
    """Create a test engine pointing at the test database."""
    return create_engine(TEST_DATABASE_URL, echo=True)


@pytest.fixture
def session(engine: Engine) -> Generator[Session, None, None]:
    """Create all tables before each test and drop them after."""
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)


def pytest_addoption(parser: pytest.Parser) -> None:
    """Registers custom command-line options with pytest.

    This hook is called during the configuration phase of the pytest lifecycle. It allows
    adding new flags that can then be checked during test collection or execution.

    Args:
        parser (pytest.Parser): The parser object used to add command-line options.
    """
    parser.addoption(
        "--integration",
        action="store_true",
        default=False,
        help="Run integration tests",
    )


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    """Modifies the collection of test items before they are executed.

    This hook is called after pytest has collected all test files and items, but before
    any tests are run. It is used here to filter out tests marked as 'integration' unless
    the `--integration` flag was provided at the command line.

    Args:
        config (pytest.Config): The pytest configuration object.
        items (list[pytest.Item]): The list of collected test items to be modified.
    """
    if config.getoption("--integration"):
        return
    skip_integration = pytest.mark.skip(reason="use --integration to run")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip_integration)
