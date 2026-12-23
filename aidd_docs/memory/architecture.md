# Architecture

## Stack

- Backend: Python, FastAPI, SQLAlchemy, Pydantic, APScheduler, managed with `uv`.
- Frontend: TypeScript, Next.js App Router, React, managed with `npm`.

## Config

- Environment variables are declared in `backend/app/core/config.py` with the `LETTERFEED_` prefix, and documented in `.env.example`.
- Next.js reads `LETTERFEED_BACKEND_URL` itself, in `frontend/src/middleware.ts`.

## Decisions

- A setting given by environment variable wins over the database and is locked in the UI, see `backend/app/crud/settings.py`.
- The browser only talks to Next.js, which relays API calls, so the backend is never exposed by the compose files.
- The newsletter list is sorted and searched in the browser: the page already loads every newsletter.

## Gotchas

- SQLite drops time zone offsets: every date goes through `UtcDatetime` in `backend/app/schemas/entries.py`. Entries stored before that type existed keep their sender's local time.
- IMAP messages are addressed by UID, never by sequence number, which shifts while the mailbox is modified.
- `GEMINI.md` asks for async I/O, but routes, database sessions and IMAP calls are all synchronous: follow the code.
- `get_newsletters` also feeds email processing: a default limit there silently stops newsletters from being processed.

## Flow

```mermaid
flowchart LR
  Mailbox -- IMAP --> Scheduler --> Database[(SQLite)]
  Browser --> Next[Next.js] -- relays /api --> API[FastAPI] --> Database
  Reader[RSS reader] --> Next
```
