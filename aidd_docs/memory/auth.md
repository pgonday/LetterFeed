# Auth

## Authentication

- One shared account, set by environment variables or in the UI. Without credentials, the application is open.
- `backend/app/core/auth.py` issues a JWT, which needs `LETTERFEED_SECRET_KEY`; without it, login fails.

## Authorization

- No roles. `backend/app/main.py` protects the newsletter and IMAP routers with `protected_route`.
- Feeds stay public even with authentication enabled, since RSS readers cannot log in: whoever has the address can read them.
- `/feeds/all` has a guessable address and exposes the recent entries of every newsletter: the master feed setting turns it off, and it then answers 404.
- Changing the mail server requires typing its password again, and is refused when the password comes from the environment: on an open instance, any visitor could otherwise send the stored password to their own server.

## Sessions

- The token is short-lived, never refreshed, and kept in the browser's `localStorage`.
