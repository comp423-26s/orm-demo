"""AccountService – simple read operations for bank accounts.

This service is intentionally thin: it wraps common queries so that route
handlers stay focused on HTTP concerns and don't contain raw SQL / ORM
logic directly.

Dependency injection
--------------------
FastAPI's ``Depends()`` with no arguments tells the framework to
*construct the class automatically* by inspecting its ``__init__``
parameters and resolving each one from the dependency graph.  Because
``__init__`` asks for a ``SessionDI``, FastAPI will call ``get_session()``
first, then pass the resulting ``Session`` into ``AccountService.__init__``.

The ``AccountServiceDI`` type alias at the bottom of this file lets route
handlers declare the dependency in a single, readable annotation::

    @router.get("/accounts")
    def list_accounts(account_svc: AccountServiceDI) -> ...:
        ...
"""

from typing import Annotated, TypeAlias

from fastapi import Depends
from sqlmodel import col, select

from db import SessionDI
from entities import Account


class AccountService:
    """Provides read-only helpers for the ``accounts`` table."""

    def __init__(self, session: SessionDI) -> None:
        # The session is injected by FastAPI's dependency system.
        self._session = session

    def list_all(self) -> list[Account]:
        """Return every account, ordered by id."""
        statement = select(Account).order_by(col(Account.id))
        return list(self._session.exec(statement).all())

    def get_by_id(self, account_id: int) -> Account | None:
        """Look up a single account by primary key.

        Returns ``None`` when no row matches – callers should raise an
        appropriate HTTP error in that case.
        """
        return self._session.get(Account, account_id)


# Convenience type alias for dependency injection in route handlers.
AccountServiceDI: TypeAlias = Annotated[AccountService, Depends()]
