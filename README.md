# LetterFeed

LetterFeed is a self-hosted application that transforms your email newsletters into RSS feeds.

It periodically scans your email inbox via IMAP for new emails from the senders you've configured. When it finds a new email, it processes it, and adds it as a new entry to the corresponding newsletter's RSS feed.

<div align="center">
  <img src="./screenshot.png">
</div>

## Changes in This Fork

This is a fork of [LeonMusCoden/LetterFeed](https://github.com/LeonMusCoden/LetterFeed). It adds:

**Features**

- Newsletters are shown in a grid, sortable by name, entries or last received, and searchable by name or sender.
- The master feed can be turned off, in the settings or with `LETTERFEED_MASTER_FEED_ENABLED`.
- Each newsletter's feed is limited to its latest 100 entries, so that RSS readers do not reject it for its size. Change the limit with `LETTERFEED_NEWSLETTER_FEED_LIMIT`.
- The original sender of emails relayed by an alias service, such as addy.io, can be read from the header named in `LETTERFEED_SENDER_HEADER`.

**Fixes**

- Emails are no longer skipped when the mailbox changes during processing, and are deleted only once copied to the target folder.
- One malformed email no longer blocks the others, or breaks a feed.
- Newsletters past the first 100 are listed and processed.
- Entry dates are stored in UTC.

**Security**

- The mail server's certificate is verified, and changing the server requires typing the password again.
- Five failed logins block a client for 15 minutes, and the backend refuses to start with only a username or only a password.
- An IMAP password set by environment variable is not copied to the database, and the frontend container no longer receives the backend's secrets.
- Neither application runs as root in its container, and other sites cannot frame the application.
- Packages with known vulnerabilities are updated.

## Getting Started

### Prerequisites

1. An existing mailbox with IMAP over SSL on port 993. The server's certificate must be valid for the server name you configure.
2. Docker and Docker Compose installed on your system.

### Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/pgonday/LetterFeed.git
    cd LetterFeed
    ```

2.  **Configure environment variables:**

    Settings related to IMAP, email processing and the master feed can be set via env variables or the UI. All other settings have to be set via env vars. Settings set in the `.env` file are locked in the UI. If you set the IMAP password there, set the IMAP server there too: otherwise the UI refuses to change the server.

    ```bash
    cp .env.example .env
    ```

    Edit the `.env` file with your specific settings. All settings are explained in the `.env.example`.

    Without `LETTERFEED_AUTH_USERNAME` and `LETTERFEED_AUTH_PASSWORD`, anyone who reaches the application can use it. Set both, with `LETTERFEED_SECRET_KEY`. On a public instance, put a reverse proxy in front: the limit on failed logins relies on the client address it reports.

3.  **Run the Docker containers:**

    ```bash
    docker compose -f docker-compose.dev.yml up -d --build
    ```

    This builds the images from this repository. The default `docker-compose.yml` pulls the original project's images, without the changes of this fork.
