# API

## Surface

- REST in JSON for the UI, Atom for the feeds, with one router per domain in `backend/app/routers/`.
- `frontend/src/middleware.ts` relays `/api/*` and strips `/api`: backend routes carry no such prefix.
- The OpenAPI pages are disabled in production.

## Conventions

- Errors carry a `detail` string, shown as is in a toast by `frontend/src/lib/api.ts`.
- Dates are returned in UTC, and formatted in the browser's time zone.

## Compatibility

- Feed addresses and entry ids are stored by RSS readers: changing them breaks subscriptions or duplicates items.
