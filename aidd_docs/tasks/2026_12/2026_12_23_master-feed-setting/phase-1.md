---
status: pending
---

# Instruction: Backend setting and guarded route

## Architecture projection

```txt
.
└── backend/
    ├── alembic/
    │   └── versions/
    │       └── a3f1c9d27b40_add_master_feed_enabled_to_settings.py ✅
    └── app/
        ├── core/
        │   └── config.py ✏️
        ├── crud/
        │   └── settings.py ✏️
        ├── models/
        │   └── settings.py ✏️
        ├── routers/
        │   └── feeds.py ✏️
        ├── schemas/
        │   └── settings.py ✏️
        └── tests/
            └── test_routers.py ✏️
```

## Test Scope

| Scenario     | Action                  | Observable outcome   | Actor                           |
| ------------ | ----------------------- | -------------------- | ------------------------------- |
| Setup        | Start the test client on an empty database | Default settings exist | system |
| Happy path   | Save the settings with `master_feed_enabled` false, then get `/feeds/all` | 404 | api |
| Edge case    | Get `/feeds/all` without touching the settings | 200 and an Atom document | api |
| Edge case    | Turn it off, then get the feed of one newsletter | 200 | api |
| Edge case    | Turn it off, then on again | `/feeds/all` answers 200 | api |
| Edge case    | Set `master_feed_enabled` in the environment, then save the opposite value | The environment value wins and the field is listed in `locked_fields` | api |
| Edge case    | Upgrade a database that already holds a settings row | The row reads `master_feed_enabled` true | cli |
| Teardown     | Drop the tables, delete the throwaway database | No data left | system |

## Tasks to do

### `1)` Lock the current behavior

> A test for the untested route, before changing it.

1. In `test_routers.py`, assert that `GET /feeds/all` answers 200 with `application/atom+xml`.

### `2)` Add the setting

> `master_feed_enabled`, on by default.

1. `config.py`: `master_feed_enabled: bool = True`, read from `LETTERFEED_MASTER_FEED_ENABLED` through the existing prefix.
2. `models/settings.py`: a non-null `Boolean` column, with `default=True` and a true `server_default`.
3. `schemas/settings.py`: the field in `SettingsBase`, true by default.
4. `crud/settings.py`: the field in the `db_data` of `get_settings`.
5. Write the migration after `75ed3dbf1e16`: add the column with the true server default, drop it on downgrade.
6. Upgrade a throwaway database to `75ed3dbf1e16`, insert a settings row, upgrade to head, read the row, then downgrade once.

### `3)` Guard the route

> Off means not found.

1. `feeds.py`: in `get_master_feed`, raise a 404 when `get_settings(db).master_feed_enabled` is false, before building the feed.
2. Test off, on again, a single newsletter's feed while off, and the locked environment value by patching `app.crud.settings.env_settings`, as `test_crud.py` does: it is read at import.

## Test acceptance criteria

| Task | Acceptance criteria              |
| ---- | -------------------------------- |
| 1 | The new test passes on the code before any other change |
| 2 | `GET /imap/settings` returns `master_feed_enabled`, true on a new and on an upgraded database |
| 3 | `GET /feeds/all` answers 404 when off and 200 when on, while newsletter feeds always answer 200 |
