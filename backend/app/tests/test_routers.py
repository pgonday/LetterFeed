import uuid
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import Settings as EnvSettings
from app.crud.settings import create_or_update_settings, get_settings
from app.schemas.settings import SettingsCreate


def test_health_check(client: TestClient):
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_update_imap_settings(client: TestClient):
    """Test updating IMAP settings."""
    settings_data = {
        "imap_server": "imap.example.com",
        "imap_username": "test@example.com",
        "imap_password": "password",
        "search_folder": "INBOX",
        "move_to_folder": "Processed",
        "mark_as_read": True,
    }
    response = client.post("/imap/settings", json=settings_data)
    assert response.status_code == 200
    assert response.json()["imap_server"] == "imap.example.com"
    assert response.json()["imap_username"] == "test@example.com"
    assert response.json()["search_folder"] == "INBOX"
    assert response.json()["move_to_folder"] == "Processed"
    assert response.json()["mark_as_read"]


def test_get_imap_settings(client: TestClient):
    """Test getting IMAP settings."""
    settings_data = {
        "imap_server": "imap.example.com",
        "imap_username": "test@example.com",
        "imap_password": "password",
        "search_folder": "INBOX",
        "move_to_folder": "Processed",
        "mark_as_read": True,
    }
    client.post("/imap/settings", json=settings_data)

    response = client.get("/imap/settings")
    assert response.status_code == 200
    assert response.json()["imap_server"] == "imap.example.com"
    assert response.json()["imap_username"] == "test@example.com"


@patch("app.core.imap.imaplib.IMAP4_SSL")
def test_test_imap_connection(mock_imap, client: TestClient, db_session: Session):
    """Test the IMAP connection."""
    mock_imap.return_value.login.return_value = (None, None)
    mock_imap.return_value.logout.return_value = (None, None)

    settings_data = SettingsCreate(
        imap_server="imap.example.com",
        imap_username="test@example.com",
        imap_password="password",
        search_folder="INBOX",
        move_to_folder="Processed",
        mark_as_read=True,
    )
    create_or_update_settings(db_session, settings_data)

    response = client.post("/imap/test")
    assert response.status_code == 200
    assert response.json() == {"message": "Connection successful"}


@patch("app.core.imap.imaplib.IMAP4_SSL")
def test_get_imap_folders(mock_imap, client: TestClient, db_session: Session):
    """Test getting IMAP folders."""
    mock_imap.return_value.login.return_value = (None, None)
    mock_imap.return_value.logout.return_value = (None, None)
    mock_imap.return_value.list.return_value = (
        "OK",
        [b'(NOCONNECT NOSELECT) "/" "INBOX"', b'(NOCONNECT NOSELECT) "/" "Processed"'],
    )

    settings_data = SettingsCreate(
        imap_server="imap.example.com",
        imap_username="test@example.com",
        imap_password="password",
        search_folder="INBOX",
        move_to_folder="Processed",
        mark_as_read=True,
    )
    create_or_update_settings(db_session, settings_data)

    response = client.get("/imap/folders")
    assert response.status_code == 200
    assert response.json() == ["INBOX", "Processed"]


@patch("app.routers.imap.process_emails")
def test_trigger_email_processing(mock_process_emails, client: TestClient):
    """Test triggering email processing manually."""
    response = client.post("/imap/process")
    assert response.status_code == 200
    assert response.json() == {"message": "Email processing triggered successfully."}
    mock_process_emails.assert_called_once()


def test_create_newsletter(client: TestClient):
    """Test creating a newsletter."""
    unique_email = f"newsletter_{uuid.uuid4()}@example.com"
    newsletter_data = {"name": "Example Newsletter", "sender_emails": [unique_email]}
    response = client.post("/newsletters", json=newsletter_data)
    assert response.status_code == 200
    assert response.json()["name"] == "Example Newsletter"
    assert response.json()["is_active"]
    assert len(response.json()["senders"]) == 1
    assert response.json()["senders"][0]["email"] == unique_email


def test_get_newsletters(client: TestClient):
    """Test getting all newsletters."""
    unique_email = f"newsletter_{uuid.uuid4()}@example.com"
    newsletter_data = {"name": "Another Newsletter", "sender_emails": [unique_email]}
    client.post("/newsletters", json=newsletter_data)

    response = client.get("/newsletters")
    assert response.status_code == 200
    assert len(response.json()) >= 1
    assert any(
        unique_email in [s["email"] for s in nl["senders"]] for nl in response.json()
    )


def test_get_single_newsletter(client: TestClient):
    """Test getting a single newsletter."""
    unique_email = f"newsletter_{uuid.uuid4()}@example.com"
    newsletter_data = {"name": "Third Newsletter", "sender_emails": [unique_email]}
    create_response = client.post("/newsletters", json=newsletter_data)
    newsletter_id = create_response.json()["id"]

    response = client.get(f"/newsletters/{newsletter_id}")
    assert response.status_code == 200
    assert response.json()["senders"][0]["email"] == unique_email


def test_get_nonexistent_newsletter(client: TestClient):
    """Test getting a nonexistent newsletter."""
    response = client.get("/newsletters/nonexistent")
    assert response.status_code == 404
    assert response.json() == {"detail": "Newsletter not found"}


def test_get_newsletter_feed(client: TestClient):
    """Test generating a newsletter feed."""
    unique_email = f"feed_test_{uuid.uuid4()}@example.com"
    newsletter_data = {"name": "Feed Test Newsletter", "sender_emails": [unique_email]}
    create_response = client.post("/newsletters", json=newsletter_data)
    newsletter_id = create_response.json()["id"]

    # Add some entries to the newsletter
    entry_data_1 = {
        "subject": "Test Entry 1",
        "body": "<p>Content 1</p>",
        "message_id": f"<entry1_{uuid.uuid4()}@test.com>",
    }
    client.post(f"/newsletters/{newsletter_id}/entries", json=entry_data_1)
    entry_data_2 = {
        "subject": "Test Entry 2",
        "body": "<p>Content 2</p>",
        "message_id": f"<entry2_{uuid.uuid4()}@test.com>",
    }
    client.post(f"/newsletters/{newsletter_id}/entries", json=entry_data_2)

    response = client.get(f"/feeds/{newsletter_id}")
    assert response.status_code == 200
    assert "application/atom+xml" in response.headers["content-type"]
    assert "<title>Feed Test Newsletter</title>" in response.text
    import xml.etree.ElementTree as ET

    root = ET.fromstring(response.text)
    # Atom feed uses a namespace, so we need to include it in our tag searches
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    links = root.findall("atom:link", ns)
    assert any(link.get("rel") == "alternate" and link.get("href") for link in links)
    logo = root.find("atom:logo", ns)
    assert logo is not None
    icon = root.find("atom:icon", ns)
    assert icon is not None
    entry_titles = [
        entry.find("atom:title", ns).text for entry in root.findall("atom:entry", ns)
    ]
    assert "Test Entry 1" in entry_titles
    assert "Test Entry 2" in entry_titles


def test_get_newsletter_feed_nonexistent_newsletter(client: TestClient):
    """Test generating a feed for a nonexistent newsletter."""
    response = client.get("/feeds/nonexistent")
    assert response.status_code == 404
    assert response.json() == {"detail": "Newsletter not found"}


def test_newsletters_expose_last_received_at(client: TestClient):
    """The latest entry date is returned in UTC, or null without entries."""
    created = client.post(
        "/newsletters", json={"name": "Last", "sender_emails": ["last@test.com"]}
    ).json()
    assert created["last_received_at"] is None

    for i, date in enumerate(["2026-12-22T09:00:00-08:00", "2026-12-21T10:00:00Z"]):
        client.post(
            f"/newsletters/{created['id']}/entries",
            json={
                "subject": "s",
                "body": "b",
                "message_id": f"last-{i}",
                "received_at": date,
            },
        )

    assert client.get("/newsletters").json()[0]["last_received_at"] == (
        "2026-12-22T17:00:00Z"
    )
    assert client.get(f"/newsletters/{created['id']}").json()["last_received_at"] == (
        "2026-12-22T17:00:00Z"
    )


def test_master_feed_is_available_by_default(client: TestClient):
    """The master feed answers without touching the settings."""
    response = client.get("/feeds/all")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/atom+xml")


def test_settings_expose_master_feed_enabled(client: TestClient):
    """The master feed setting is returned, and on by default."""
    assert client.get("/imap/settings").json()["master_feed_enabled"] is True


def _set_master_feed(client: TestClient, enabled: bool) -> dict:
    return client.post(
        "/imap/settings",
        json={
            "imap_server": "imap.example.com",
            "imap_username": "test@example.com",
            "master_feed_enabled": enabled,
        },
    ).json()


def test_master_feed_can_be_turned_off_and_on(client: TestClient):
    """Turning it off hides the master feed only, and is reversible."""
    newsletter = client.post(
        "/newsletters", json={"name": "Kept", "sender_emails": ["kept@test.com"]}
    ).json()

    assert _set_master_feed(client, False)["master_feed_enabled"] is False
    assert client.get("/feeds/all").status_code == 404
    assert client.get(f"/feeds/{newsletter['id']}").status_code == 200

    _set_master_feed(client, True)
    assert client.get("/feeds/all").status_code == 200


def test_master_feed_setting_is_locked_by_environment(client: TestClient):
    """The environment value wins over the one saved in the UI."""
    with patch("app.crud.settings.env_settings") as env_settings:
        env_settings.model_dump.return_value = {"master_feed_enabled": False}

        saved = _set_master_feed(client, True)
        assert saved["master_feed_enabled"] is False
        assert "master_feed_enabled" in saved["locked_fields"]
        assert client.get("/feeds/all").status_code == 404


def _imap_settings(server: str, **extra):
    return {"imap_server": server, "imap_username": "test@example.com", **extra}


@pytest.mark.parametrize("password", [{}, {"imap_password": ""}])
def test_changing_the_mail_server_needs_the_password(
    client: TestClient, db_session: Session, password
):
    """Otherwise the stored password could be sent to a server of one's choice."""
    client.post(
        "/imap/settings", json=_imap_settings("imap.example.com", imap_password="old")
    )

    response = client.post(
        "/imap/settings",
        json=_imap_settings("evil.example.com", search_folder="Other", **password),
    )

    assert response.status_code == 400
    assert "password" in response.json()["detail"]
    settings = get_settings(db_session, with_password=True)
    assert settings.imap_server == "imap.example.com"
    assert settings.imap_password == "old"
    assert settings.search_folder == "INBOX"


def test_changing_the_mail_server_with_its_password(
    client: TestClient, db_session: Session
):
    """Both are replaced together."""
    client.post(
        "/imap/settings", json=_imap_settings("imap.example.com", imap_password="old")
    )

    response = client.post(
        "/imap/settings", json=_imap_settings("imap.other.com", imap_password="new")
    )

    assert response.status_code == 200
    settings = get_settings(db_session, with_password=True)
    assert (settings.imap_server, settings.imap_password) == ("imap.other.com", "new")


def test_other_settings_keep_the_stored_password(
    client: TestClient, db_session: Session
):
    """The password is only asked for when the server changes."""
    # Nothing is stored yet, so the server alone is accepted.
    response = client.post("/imap/settings", json=_imap_settings("imap.example.com"))
    assert response.status_code == 200
    client.post(
        "/imap/settings", json=_imap_settings("imap.example.com", imap_password="old")
    )

    response = client.post(
        "/imap/settings", json=_imap_settings("imap.example.com", mark_as_read=True)
    )

    assert response.status_code == 200
    settings = get_settings(db_session, with_password=True)
    assert settings.mark_as_read
    assert settings.imap_password == "old"


@pytest.mark.parametrize(
    ("env", "status_code"),
    [
        ({"imap_password": "env"}, 400),
        ({"imap_password": "env", "imap_server": "imap.example.com"}, 200),
    ],
)
def test_changing_the_mail_server_with_a_password_from_the_environment(
    client: TestClient, db_session: Session, env, status_code
):
    """Nobody can retype that password, so the server must not move without it."""
    client.post("/imap/settings", json=_imap_settings("imap.example.com"))

    with patch("app.crud.settings.env_settings", EnvSettings(_env_file=None, **env)):
        response = client.post(
            "/imap/settings",
            json=_imap_settings("evil.example.com", imap_password="mine"),
        )
        assert response.status_code == status_code
        if status_code == 400:
            assert "LETTERFEED_IMAP_SERVER" in response.json()["detail"]
        assert get_settings(db_session).imap_server == "imap.example.com"
