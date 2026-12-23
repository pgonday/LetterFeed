# Ecosystem

```mermaid
flowchart LR
  Human([Human])
  Agent([Agent])
  App([App])
  Vcs["GitHub fork · vcs.md"]
  Upstream["Upstream repository · vcs.md"]
  Dokploy["Dokploy · deployment.md · human only"]
  Mailbox["IMAP mailbox"]

  Agent -- cli --> Vcs
  Agent -- cli --> Upstream
  App -- imap --> Mailbox
  Human -- web --> Dokploy
  Upstream -- "release merged by hand" --> Vcs
  Vcs -- "manual deploy builds master" --> Dokploy
```

## Services

- IMAP mailbox: SSL only, with a username and password. An unreachable server is logged, the folder is skipped, and the next scheduled run tries again.
