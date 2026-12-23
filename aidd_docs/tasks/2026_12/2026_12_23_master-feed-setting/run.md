# Run: Setting to allow or disallow the master feed

## Run 1

- Head: `1f99490`
- Left: one addition to the plan, in `frontend/src/app/page.tsx`: the page no longer waits for the IMAP folders, which kept the old settings on screen for 4 s after a save

| Task | Validation | Result |
| ---- | ---------- | ------ |
| 1.1 | `pytest app/tests/test_routers.py` before any other change | the route answers 200 with an Atom document |
| 1.2 | `alembic upgrade head` then `downgrade -1` on a database holding a settings row | the row reads true, the column is removed on downgrade |
| 1.3 | full backend suite with pytest | 94 passed, 4 skipped; a teardown error on Windows, present before |
| 2.1 | `npx jest`, then the browser: cancel, reopen, test the connection, locked field | only "Save Settings" changes the feed, a locked box is disabled |
| 2.2 | `npx jest`, then the browser: save off, then on | the line and the feed follow: absent and 404, then shown and 200 |
| 2.3 | read `.env.example`, `README.md` and `auth.md` | the setting is described in all three |
| 2.4 | Ruff, ESLint, `npx jest`, `npx tsc --noEmit`, `npm run build` | all pass, 59 frontend tests |
