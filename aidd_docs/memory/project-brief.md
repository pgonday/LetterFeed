# Project Brief

## Purpose

- Self-hosted application that turns email newsletters into Atom feeds, so they are read in an RSS reader instead of the inbox.

## Users

- Self-hosters. Several people may share an instance, but all through the same account, mailbox and newsletters: the code holds no per-user data.

## Main journey

1. Configure the mailbox in the settings dialog or with environment variables.
2. Register a newsletter with its sender addresses, or let unknown senders be added automatically.
3. The scheduler, or "Process Now", reads unread emails and stores each one as an entry.
4. Subscribe to the feed of one newsletter, or to the master feed, in an RSS reader.

## Domain language

| Term | Meaning |
| --- | --- |
| Newsletter | a named source with one or more senders, and its own feed |
| Sender | an email address, owned by a single newsletter |
| Entry | one received email, published as a feed item |
| Master feed | the feed merging the entries of every newsletter |
| Slug | an optional custom feed address, used instead of the id |
| Sender header | the header holding the original sender when an alias service relays the mail |

## Business rules

- An email is stored once: its message id is unique.
- A sender address belongs to one newsletter only.
- An email is flagged for deletion only after its copy to the target folder succeeded.

## Out of scope

- Reading or searching emails inside the application: that is the job of the RSS reader.
