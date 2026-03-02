"""Database reset and seed script.

Run from the workspace root::

    uv run python -m reset_db

What it does:

1. **Drops** the ``activity`` and ``accounts`` tables (if they exist).
2. **Recreates** them using the SQLModel metadata that our entity classes
   register.
3. **Inserts** a small set of seed rows so there is data to experiment
   with immediately.

This script is useful during development.  In production you would use
Alembic migrations instead of dropping and recreating tables.
"""

from typing import cast

from sqlmodel import Session

from db import create_db_and_tables, drop_db_and_tables, engine
from entities import Account, Activity, ActivityType


def reset() -> None:
    """Drop all tables, recreate the schema, and seed demo data."""

    # ------------------------------------------------------------------
    # 1. Drop everything and recreate
    # ------------------------------------------------------------------
    print("→ Dropping existing tables …")
    drop_db_and_tables()

    print("→ Creating tables …")
    create_db_and_tables()

    # ------------------------------------------------------------------
    # 2. Seed accounts
    # ------------------------------------------------------------------
    print("→ Seeding accounts …")
    spongebob = Account(owner="SpongeBob", email="spongebob@unc.edu", balance=500)
    squidward = Account(owner="Squidward", email="squidward@unc.edu", balance=250)
    patrick = Account(owner="Patrick", email="patrick@unc.edu", balance=1000)

    with Session(engine) as session:
        session.add_all([spongebob, squidward, patrick])
        session.commit()

        # Refresh to get auto-generated ids.
        session.refresh(spongebob)
        session.refresh(squidward)
        session.refresh(patrick)

        # --------------------------------------------------------------
        # 3. Seed activity
        # --------------------------------------------------------------
        print("→ Seeding activity …")
        activities = [
            Activity(
                account_id=cast(int, spongebob.id),
                activity_type=ActivityType.DEP,
                amount=500,
            ),
            Activity(
                account_id=cast(int, squidward.id),
                activity_type=ActivityType.DEP,
                amount=250,
            ),
            Activity(
                account_id=cast(int, patrick.id),
                activity_type=ActivityType.DEP,
                amount=1000,
            ),
            Activity(
                account_id=cast(int, spongebob.id),
                activity_type=ActivityType.WD,
                amount=100,
            ),
            Activity(
                account_id=cast(int, spongebob.id),
                activity_type=ActivityType.DEP,
                amount=50,
            ),
            Activity(account_id=squidward.id, activity_type=ActivityType.WD, amount=30),  # type: ignore[arg-type]
        ]
        session.add_all(activities)
        session.commit()

    print("✓ Database reset complete.")


if __name__ == "__main__":
    reset()
