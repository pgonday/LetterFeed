# VCS

## Platform

- GitHub, reached with `gh`. `origin` is the public fork `pgonday/LetterFeed`, `upstream` is `LeonMusCoden/LetterFeed`.
- Pass `-R pgonday/LetterFeed` to `gh`: on a fork it may target upstream.

## Branches

- `master` is the main branch and the one deployed.
- One branch per subject, such as `feat/newsletter-grid`.
- Upstream releases are merged into the fork; nothing is proposed back upstream.

## Commits

- Conventional commits, usually scoped `frontend`, `backend` or `imap`.

## Pull requests

- Changes reach `master` through a pull request on the fork, never on upstream.

## Agent may

- Commit after each step.
- Ask before pushing, opening a pull request or merging.
- Check for private data before committing: the fork is public.
