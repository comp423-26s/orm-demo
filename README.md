# Bank Demo — Quickstart

## How to get started

### 1. Reset the database
From the workspace root, run this command to drop any existing tables, recreate the schema, and "seed" the database with example accounts:

```bash
uv run python -m util.reset_db
```

This uses the script at [src/util/reset_db.py](src/util/reset_db.py). It's very helpful for starting over with fresh data.

### 2. Start the development server
Run the helper script to launch the API:

```bash
./scripts/run-dev-server.sh
```

This starts the server on http://127.0.0.1:8000.

## Explore the API

The easiest way to see what the API can do is to visit the interactive documentation:

- **OpenAPI UI**: http://127.0.0.1:8000/docs (Try out the endpoints directly in your browser!)

## Project overview

This project uses **SQLModel**, a library that acts as an **ORM** (Object-Relational Mapper). This means you can work with Python classes instead of writing raw SQL for every operation.

Here is the logical flow of the project, from the data up to the API:

### 1. Entities (The Data)
These files define our "entities"—the things our system cares about (like Accounts). Because we use SQLModel, these classes define both the **database tables** and the **Python objects** we use in our code.
- [src/entities/account.py](src/entities/account.py) — Defines the `Account` table (id, owner, balance, etc.)
- [src/entities/activity.py](src/entities/activity.py) — Defines the `Activity` table (records of deposits and withdrawals)
- [src/entities/activity_type.py](src/entities/activity_type.py) — A simple helper for 'WD' (withdrawal) vs 'DEP' (deposit)

### 2. Database Layer
- [src/db.py](src/db.py) — Sets up the connection to the database.

### 3. Services
Services contain the "business logic." For example, when you transfer money, a service ensures you have enough funds before updating the database.
- [src/services/account_service.py](src/services/account_service.py)
- [src/services/activity_service.py](src/services/activity_service.py)

### 4. Models (Data Helpers)
Sometimes we need to send or receive data that doesn't perfectly match a database table (like a "Transfer Request" which involves two accounts). We put those helper models here.
- [src/models/transfer.py](src/models/transfer.py)

### 5. Routes (The API Endpoints)
These files define the actual URLs (like `/api/accounts`) that a frontend or mobile app would call.
- [src/routes/account.py](src/routes/account.py)
- [src/routes/activity.py](src/routes/activity.py)
- [src/main.py](src/main.py) — The "entry point" that ties all the routes together.

## How it all fits together

1. **Entities** are the blueprint for your data.
2. **Services** use those blueprints to perform actions (like calculating a balance).
3. **Routes** receive a request from a user, ask a **Service** to do the work, and then send the result back.
