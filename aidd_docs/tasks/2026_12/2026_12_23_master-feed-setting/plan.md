---
objective: "The master feed can be turned off in the settings: its address then answers 404 and its line leaves the home page."
status: implemented
---

# Plan: Setting to allow or disallow the master feed

Source: user request, "add in settings to allow/disallow the master feed"

## Phases

| #   | Phase        | File                         | Depends on |
| --- | ------------ | ---------------------------- | ---------- |
| 1   | Backend setting and guarded route | [`phase-1.md`](./phase-1.md) | none |
| 2   | Settings dialog, home page and docs | [`phase-2.md`](./phase-2.md) | 1 |

## External sources

| URL   | What it settled   |
| ----- | ----------------- |
| none | the code settled every point |

## Impact

| Category | Verdict and evidence | Handled in |
| --- | --- | --- |
| runtime | A migration must run on the production database. The backend image runs `alembic upgrade head` before starting (`backend/Dockerfile`). Observed: SQLite 3.50.4 locally adds and drops such a column on a filled table. Unverified: the image's SQLite version, which matters only for the downgrade (3.35 or later), never run by the image | 1 |
| regression | Low risk. No test calls `GET /feeds/all`, so its current answer is locked first. The default stays on, so existing subscriptions keep working. In the dialog, a cancelled change stays in the draft and "Test Connection" saves the whole draft (`SettingsDialog.tsx`), so the feed could go off unnoticed | 1, 2 |
| architecture | none: the setting follows the path of `auto_add_new_senders` through config, model, schema and crud | none |
| documentation | `.env.example`; `README.md`, which lists what the UI can set; `aidd_docs/memory/auth.md`, which says feeds always stay public | 2 |

## Rules

| Rule   | Why it applies |
| ------ | -------------- |
| An environment variable wins over the database and locks the field in the UI | the new setting must follow it |
| A schema change needs an Alembic migration | the `settings` table gains a column |
| Changes reach `master` through a pull request on the fork; ask before pushing | delivery |

## Decisions

| Decision   | Why   |
| ---------- | ----- |
| On by default, existing installations included | an upgrade must not cut a feed someone is subscribed to |
| Off answers 404 | nothing tells a stranger that the feed exists; the feeds of single newsletters stay reachable |
