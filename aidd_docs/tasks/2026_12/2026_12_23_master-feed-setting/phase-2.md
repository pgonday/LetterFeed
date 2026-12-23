---
status: pending
---

# Instruction: Settings dialog, home page and docs

## Architecture projection

```txt
.
├── .env.example ✏️
├── README.md ✏️
├── aidd_docs/
│   └── memory/
│       └── auth.md ✏️
└── frontend/
    └── src/
        ├── app/
        │   ├── __tests__/
        │   │   └── page.test.tsx ✅
        │   └── page.tsx ✏️
        ├── components/
        │   └── letterfeed/
        │       ├── SettingsDialog.tsx ✏️
        │       └── __tests__/
        │           └── SettingsDialog.test.tsx ✏️
        └── lib/
            ├── __tests__/
            │   └── api.test.ts ✏️
            └── api.ts ✏️
```

## Test Scope

| Scenario     | Action                  | Observable outcome   | Actor                           |
| ------------ | ----------------------- | -------------------- | ------------------------------- |
| Setup        | Start the application on a throwaway database holding one newsletter | The home page shows the master feed line | browser |
| Happy path   | Open the settings, untick "Enable master feed", save | The line leaves the page without a reload, and `/api/feeds/all` answers 404 | browser |
| Edge case    | Tick it again and save | The line is back and the feed answers 200 | browser |
| Edge case    | Untick it, cancel, then reopen the settings | The line stays, the feed answers 200 and the box is ticked | browser |
| Edge case    | Untick it, press "Test Connection", then cancel | The line stays and the feed answers 200 | browser |
| Edge case    | Open the settings with the field locked by the environment | The checkbox is disabled | browser |
| Teardown     | Stop the servers, delete the database | No process or file left | system |

## Wireframe

```txt
┌───────────────────────────────────────────────────┐
│ (1) Settings                                      │
├─────────────────────────┬─────────────────────────┤
│ (2) IMAP Configuration  │ (3) Email Processing    │
│  server                 │  folders, interval      │
│  username               │  [x] Mark as read       │
│  password               │  [ ] Auto-add senders   │
│  [Test Connection]      ├─────────────────────────┤
│                         │ (4) Feeds               │
│                         │  [x] Enable master feed │
│                         │  help text              │
├─────────────────────────┴─────────────────────────┤
│ (5)                      [Cancel] [Save Settings] │
└───────────────────────────────────────────────────┘
```

1. Header: title and the note on locked fields, unchanged.
2. IMAP Configuration: unchanged.
3. Email Processing: unchanged.
4. Feeds: new section, one checkbox, and a line saying that anyone with the address can read this feed.
5. Footer: unchanged.

## Tasks to do

### `1)` Add the checkbox

> The setting can be changed and shows when it is locked.

1. `api.ts`: `master_feed_enabled: boolean` in `Settings` and `SettingsCreate`; complete the fixtures of `api.test.ts`.
2. `SettingsDialog.tsx`: the "Feeds" section, on the model of the auto-add checkbox, disabled when locked.
3. Same file: reset the draft each time the dialog opens, and make "Test Connection" send the stored `master_feed_enabled`, not the draft one.
4. `SettingsDialog.test.tsx`: assert the saved value, the disabled state when locked, the reset on reopening, and the value sent by "Test Connection".

### `2)` Hide the master feed line

> No link to a feed that is off.

1. `page.tsx`: render `MasterFeedCard` only when `settings?.master_feed_enabled` is true.
2. `page.test.tsx`: assert the line shows when on and is absent when off, with the newsletters listed in both cases.

### `3)` Update the docs

> The variable and the access rule are written down.

1. `.env.example`: document `LETTERFEED_MASTER_FEED_ENABLED`.
2. `README.md`: add the master feed to the settings available in the UI.
3. `auth.md`: say that the master feed can be turned off, while the feeds of single newsletters stay public.

### `4)` Run the contributor checks

> Every gate of `aidd_docs/memory/coding-assertions.md` is green.

1. Run `make lint` and `make test`, or the commands their targets hold.
2. In `frontend/`, run `npm run typecheck` and `npm run build`.
3. Walk the Test Scope in a browser.

## Test acceptance criteria

| Task | Acceptance criteria              |
| ---- | -------------------------------- |
| 1 | Unticking and saving sends `master_feed_enabled` false; a locked field cannot be changed; only "Save Settings" changes the feed |
| 2 | The master feed line follows the setting right after saving |
| 3 | `.env.example` names the variable, `README.md` lists the setting and `auth.md` matches the behavior |
| 4 | Lint, tests, type check and build pass, and each browser scenario gives its outcome |
