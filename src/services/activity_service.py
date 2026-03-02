"""ActivityService – ledger entries and transactional transfers.

The most interesting method here is ``transfer``.  It demonstrates how to
perform **multiple related writes inside a single database transaction** so
that either *all* changes succeed or *none* do (atomicity).

Why transactions matter
-----------------------
Imagine we debit Account A but the server crashes before we credit
Account B.  Without a transaction the money simply vanishes.  By wrapping
both updates (and the two ledger inserts) in ``session.begin()``, the
database guarantees that a partial failure will roll everything back.
"""

from typing import Annotated, TypeAlias, cast

from fastapi import Depends
from sqlmodel import col, select

from db import SessionDI
from entities import Account, Activity, ActivityType


class ActivityService:
    """Manages ``activity`` ledger rows and cross-account transfers."""

    def __init__(self, session: SessionDI) -> None:
        self._session = session

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def list_all(self) -> list[Activity]:
        """Return all activity rows ordered by most recent first."""
        statement = select(Activity).order_by(col(Activity.id).desc())
        return list(self._session.exec(statement).all())

    def list_for_account(self, account: Account) -> list[Activity]:
        """Return activity rows for a specific account.

        Accepts an ``Account`` instance (attached to the session) instead of
        a raw account id. This keeps callers from needing to extract the id
        and makes the API consistent with other service methods that operate
        on domain objects.
        """
        statement = (
            select(Activity)
            .where(col(Activity.account_id) == account.id)
            .order_by(col(Activity.id).desc())
        )
        return list(self._session.exec(statement).all())

    # ------------------------------------------------------------------
    # Commands
    # ------------------------------------------------------------------

    def transfer(
        self,
        from_account: Account,
        to_account: Account,
        amount: int,
    ) -> tuple[Activity, Activity]:
        """Move *amount* dollars from one account to another **atomically**.

        Steps performed inside a single transaction:

        1. Validate that ``from_account`` has sufficient funds.
        2. Debit ``from_account`` and create a ``'WD'`` activity row.
        3. Credit ``to_account`` and create a ``'DEP'`` activity row.
        4. Commit – if anything above fails the DB rolls back automatically.

        Args:
            from_account: The account to withdraw from (must be attached to
                          the current session).
            to_account:   The account to deposit into.
            amount:       Positive integer number of dollars to move.

        Returns:
            A tuple of ``(withdrawal_activity, deposit_activity)``.

        Raises:
            ValueError: If *amount* is not positive or if the source account
                        has insufficient funds.
        """
        # --- Guard clauses ------------------------------------------------
        if amount <= 0:
            raise ValueError("Transfer amount must be positive.")
        if from_account.balance < amount:
            raise ValueError(
                f"Insufficient funds: {from_account.owner} has "
                f"${from_account.balance} but transfer requires ${amount}."
            )

        # --- Mutate balances ---------------------------------------------
        from_account.balance -= amount
        to_account.balance += amount

        # --- Create ledger entries ---------------------------------------
        withdrawal = Activity(
            account_id=cast(int, from_account.id),
            activity_type=ActivityType.WD,
            amount=amount,
        )
        deposit = Activity(
            account_id=cast(int, to_account.id),
            activity_type=ActivityType.DEP,
            amount=amount,
        )

        # ``session.add()`` stages objects for INSERT/UPDATE.  Nothing hits
        # the database until ``session.commit()`` is called.
        self._session.add(from_account)
        self._session.add(to_account)
        self._session.add(withdrawal)
        self._session.add(deposit)
        self._session.commit()

        # After committing, refresh so the objects reflect DB-generated
        # values (e.g. ``id``, ``created_at``).
        self._session.refresh(withdrawal)
        self._session.refresh(deposit)

        return withdrawal, deposit


# Convenience type alias for dependency injection in route handlers.
ActivityServiceDI: TypeAlias = Annotated[ActivityService, Depends()]
