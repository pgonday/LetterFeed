# Codebase Map

## Areas

- `backend/app/core/`: configuration, authentication, IMAP helpers and scheduler.
- `backend/app/crud/`: every database query; routers and services go through it.
- `backend/app/services/`: email processing and feed generation.
- `frontend/src/components/letterfeed/`: the application's own components.
- `frontend/src/components/ui/`: shadcn/ui components, copied into the project.
- `frontend/src/lib/api.ts`: every backend call and its types.

## Entry points

- Backend: `backend/app/main.py`, which also starts the scheduler.
- Frontend: `frontend/src/app/page.tsx`.
- `make dev` starts both, and needs a `.env` at the root.
