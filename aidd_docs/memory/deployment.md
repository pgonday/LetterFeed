# Deployment

## Pipeline

- GitHub Actions checks pushes and pull requests to `master`, see `.github/workflows/ci.yml`.
- Its publish jobs push images to upstream's registry, which the fork cannot write to: their failure on the fork does not affect the deploy.

## Environments

- Production runs on Dokploy, which builds both services from the fork's `master`.
- `docker-compose.yml` pulls upstream's images, without the fork's changes; `docker-compose.dev.yml` builds the local code.

## Release

- A person starts each deploy by hand in Dokploy, after the merge to `master`.

## Infrastructure

- Only the frontend is published; it reaches the backend over the compose network, and needs `LETTERFEED_BACKEND_URL` alone.
- Dokploy does not use the compose files of this repository: a change to them must be made there by hand.
- Neither container runs as root. The backend starts as root to take ownership of `/data`, then drops it.
- The SQLite database lives in the volume mounted on `/data`, and nowhere else: losing it loses every newsletter and entry.
- The backend container runs the Alembic migrations before it starts.
