# Coding Assertions

## Gates

| Command | When | Proves |
| --- | --- | --- |
| `make lint` | before commit, and in CI | Ruff and ESLint pass |
| `make test` | before commit, and in CI | pytest and Jest pass |
| `npm run typecheck` in `frontend/` | before commit, and in CI | types hold; `make lint` does not run it |
| `npm run build` in `frontend/` | before a deploy | the frontend image can be built; CI checks do not run it |

## Prerequisites

- `make install` first; without `make`, run the commands its targets hold.
- Pre-commit hooks are configured but run only after `pre-commit install`, and cover Ruff and whitespace, not the frontend.
