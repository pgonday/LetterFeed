# Testing

## Layers

| Change | Test |
| --- | --- |
| Backend query, route or service | pytest in `backend/app/tests/`, on a real SQLite file |
| Frontend component or helper | Jest and Testing Library, in the `__tests__/` folder beside it |

## Conventions

- IMAP is always mocked: route `uid()` calls with `set_uid_responses` from `backend/app/tests/conftest.py`.
- Tables are created and dropped around each backend test, so tests share no data.
- Backend runs share one `test.db`: never run two at once.
- An npm package shipping only ES modules must be allowed in `transformIgnorePatterns` of `frontend/jest.config.mjs`.
- Narrowest run: `uv run pytest app/tests/test_crud.py` in `backend/`, `npx jest NewsletterList` in `frontend/`.

## Gotchas

- On Windows, pytest ends with a `PermissionError` on `test.db`, still open at teardown: harmless when every test passed.

## Browser QA

- Entry: `make dev`, then `http://localhost:3000`.
- Auth: none unless credentials are configured.
- State: point `LETTERFEED_DATABASE_URL` at a throwaway SQLite file, run `alembic upgrade head`, then create data through the API.
