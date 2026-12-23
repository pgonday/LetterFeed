# Database

## Store

- SQLite through SQLAlchemy, with models in `backend/app/models/`.
- `LETTERFEED_DATABASE_URL` sets its location.

## Model

- Deleting a newsletter deletes its senders and entries.
- `settings` holds a single row, created at startup from the environment, except the mailbox password: when the environment sets it, no copy is stored, and an existing one is removed at startup. One typed in the UI is stored in clear text.

## Conventions

- A schema change needs an Alembic migration in `backend/alembic/versions/`.
- The application also creates missing tables at startup, but never alters one: a forgotten migration shows only on an existing database.
- `make dev` runs no migration: run `uv run alembic upgrade head` in `backend/` before the first start.
- Dates are stored in UTC, without an offset.
