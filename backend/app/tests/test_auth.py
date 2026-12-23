from datetime import timedelta
from unittest.mock import patch

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core import login_limit
from app.core.auth import create_access_token
from app.core.config import Settings
from app.crud.settings import create_or_update_settings, get_settings
from app.main import app
from app.models.settings import Settings as SettingsModel
from app.schemas.settings import SettingsCreate


def test_auth_status_disabled(client: TestClient):
    """Test auth status when auth is disabled."""
    response = client.get("/auth/status")
    assert response.status_code == 200
    assert response.json() == {"auth_enabled": False}


def test_auth_status_enabled(client: TestClient, db_session: Session):
    """Test auth status when auth is enabled."""
    settings_data = SettingsCreate(
        imap_server="test.com",
        imap_username="test",
        imap_password="password",
        auth_username="admin",
        auth_password="password",
    )
    create_or_update_settings(db_session, settings_data)

    response = client.get("/auth/status")
    assert response.status_code == 200
    assert response.json() == {"auth_enabled": True}


def test_login_endpoint(client: TestClient, db_session: Session):
    """Test the /auth/login endpoint directly."""
    # Setup auth credentials in the database
    settings_data = SettingsCreate(
        imap_server="test.com",
        imap_username="test",
        imap_password="password",
        auth_username="admin",
        auth_password="password",
    )
    create_or_update_settings(db_session, settings_data)

    # Test with correct credentials
    login_data = {"username": "admin", "password": "password"}
    response = client.post("/auth/login", data=login_data)
    assert response.status_code == 200
    json_response = response.json()
    assert "access_token" in json_response
    assert json_response["token_type"] == "bearer"

    # Test with incorrect password
    login_data["password"] = "wrongpassword"
    response = client.post("/auth/login", data=login_data)
    assert response.status_code == 401

    # Test with incorrect username
    login_data["username"] = "wronguser"
    login_data["password"] = "password"
    response = client.post("/auth/login", data=login_data)
    assert response.status_code == 401

    # Test with no credentials
    response = client.post("/auth/login")
    assert response.status_code == 422  # FastAPI validation error for missing form data


def test_protected_route_no_auth(client: TestClient, db_session: Session):
    """Test accessing a protected route without auth enabled."""
    # Health is not protected, newsletters is.
    response = client.get("/newsletters")
    assert response.status_code == 200


def test_protected_route_with_auth_fail(client: TestClient, db_session: Session):
    """Test accessing a protected route with auth enabled but wrong credentials."""
    settings_data = SettingsCreate(
        imap_server="test.com",
        imap_username="test",
        imap_password="password",
        auth_username="admin",
        auth_password="password",
    )
    create_or_update_settings(db_session, settings_data)

    response = client.get("/newsletters")
    assert response.status_code == 401

    response = client.get(
        "/newsletters", headers={"Authorization": "Bearer wrongtoken"}
    )
    assert response.status_code == 401


def test_protected_route_with_auth_success(client: TestClient, db_session: Session):
    """Test accessing a protected route with auth enabled and correct credentials."""
    settings_data = SettingsCreate(
        imap_server="test.com",
        imap_username="test",
        imap_password="password",
        auth_username="admin",
        auth_password="password",
    )
    create_or_update_settings(db_session, settings_data)

    # First, log in to get a token
    login_data = {"username": "admin", "password": "password"}
    response = client.post("/auth/login", data=login_data)
    token = response.json()["access_token"]

    # Then, use the token to access the protected route
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/newsletters", headers=headers)
    assert response.status_code == 200


def test_unprotected_route_with_auth(client: TestClient, db_session: Session):
    """Test that feed endpoint is not protected."""
    settings_data = SettingsCreate(
        imap_server="test.com",
        imap_username="test",
        imap_password="password",
        auth_username="admin",
        auth_password="password",
    )
    create_or_update_settings(db_session, settings_data)

    # Log in to get a token
    login_data = {"username": "admin", "password": "password"}
    login_response = client.post("/auth/login", data=login_data)
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create a newsletter to get a feed from
    newsletter_data = {"name": "Test Newsletter", "sender_emails": ["test@test.com"]}
    create_response = client.post("/newsletters", json=newsletter_data, headers=headers)
    newsletter_id = create_response.json()["id"]

    response = client.get(f"/feeds/{newsletter_id}")
    assert response.status_code == 200


def test_auth_with_env_vars(client: TestClient):
    """Test authentication using environment variables."""
    with patch("app.core.auth.env_settings") as mock_env_settings:
        mock_env_settings.auth_username = "env_admin"
        mock_env_settings.auth_password = "env_password"
        mock_env_settings.secret_key = "test-secret"
        mock_env_settings.algorithm = "HS256"
        mock_env_settings.access_token_expire_minutes = 30

        # Log in to get a token
        login_data = {"username": "env_admin", "password": "env_password"}
        login_response = client.post("/auth/login", data=login_data)
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = client.get("/newsletters", headers=headers)
        assert response.status_code == 200

        response = client.get(
            "/newsletters", headers={"Authorization": "Bearer wrongtoken"}
        )
        assert response.status_code == 401

        response = client.get("/auth/status")
        assert response.status_code == 200
        assert response.json() == {"auth_enabled": True}


def _set_credentials(db_session: Session, username="admin", password="password"):
    create_or_update_settings(
        db_session,
        SettingsCreate(
            imap_server="test.com",
            imap_username="test",
            auth_username=username,
            auth_password=password,
        ),
    )


def _call_with(client: TestClient, token: str) -> int:
    headers = {"Authorization": f"Bearer {token}"}
    return client.get("/newsletters", headers=headers).status_code


def test_only_a_valid_token_is_accepted(client: TestClient, db_session: Session):
    """The signature, the algorithm, the expiry and the user are all checked."""
    _set_credentials(db_session)
    minute = timedelta(minutes=1)

    assert _call_with(client, create_access_token({"sub": "admin"}, minute)) == 200
    refused = {
        "expired": create_access_token({"sub": "admin"}, -minute),
        "other user": create_access_token({"sub": "other"}, minute),
        "no user": create_access_token({}, minute),
        "wrong key": jwt.encode({"sub": "admin"}, "x" * 32, algorithm="HS256"),
        "unsigned": jwt.encode({"sub": "admin"}, None, algorithm="none"),
    }
    for reason, token in refused.items():
        assert _call_with(client, token) == 401, reason


def _login(client: TestClient, password: str, address="203.0.113.1", username="admin"):
    return client.post(
        "/auth/login",
        data={"username": username, "password": password},
        headers={"X-Forwarded-For": address},
    )


def test_login_is_refused_after_five_failures(client: TestClient, db_session: Session):
    """Even the right password is refused, or guessing could go on."""
    _set_credentials(db_session)

    for _ in range(5):
        assert _login(client, "wrong").status_code == 401
    with patch("app.routers.auth.verify_password") as verify:
        response = _login(client, "password")

    assert response.status_code == 429
    assert 0 < int(response.headers["Retry-After"]) <= 15 * 60
    assert "Too many" in response.json()["detail"]
    verify.assert_not_called()
    assert _login(client, "password", address="203.0.113.2").status_code == 200

    now = login_limit.monotonic()
    with patch("app.core.login_limit.monotonic", return_value=now + 15 * 60 + 1):
        assert _login(client, "password").status_code == 200


def test_a_successful_login_clears_the_failures(
    client: TestClient, db_session: Session
):
    """Four typos then a success leave all the attempts available."""
    _set_credentials(db_session)

    for _ in range(2):
        for _ in range(4):
            assert _login(client, "wrong").status_code == 401
        assert _login(client, "password").status_code == 200


@pytest.mark.parametrize(
    "addresses",
    [
        # Only the last value is written by the proxy, the others can be forged.
        [f"198.51.100.{i}, 203.0.113.1" for i in range(6)],
        [f"2001:db8:1:2::{i}" for i in range(1, 7)],
        ["203.0.113.1", "::ffff:203.0.113.1"] * 3,
    ],
)
def test_one_client_cannot_pass_for_several(
    client: TestClient, db_session: Session, addresses
):
    """Changing address within one's own reach gives no extra attempt."""
    _set_credentials(db_session)

    statuses = [_login(client, "wrong", address=a).status_code for a in addresses]

    assert statuses == [401] * 5 + [429]


def test_login_accepts_any_character(client: TestClient, db_session: Session):
    """No username or password makes the login fail with a 500."""
    _set_credentials(db_session, username="rené", password="motdepasse")

    response = _login(client, "motdepasse", username="rené")
    assert response.status_code == 200
    assert _call_with(client, response.json()["access_token"]) == 200
    assert _login(client, "motdepasse", username="renée").status_code == 401
    assert _login(client, "a\x00b", username="rené").status_code == 401
    assert _login(client, "a" * 5000, username="rené").status_code == 401


@pytest.mark.parametrize(
    ("username", "password", "starts"),
    [
        ("admin", None, False),
        ("admin", "", False),
        (None, "hunter2", False),
        ("", "hunter2", False),
        ("admin", "hunter2", True),
        (None, None, True),
        ("", "", True),
    ],
)
def test_partial_credentials_stop_the_startup(username, password, starts):
    """Half a configuration would silently leave the instance open."""
    env = Settings(_env_file=None, auth_username=username, auth_password=password)
    with patch("app.main.settings", env):
        if starts:
            with TestClient(app):
                pass
        else:
            with pytest.raises(RuntimeError) as error, TestClient(app):
                pass
            message = str(error.value)
            assert "LETTERFEED_AUTH_USERNAME" in message
            assert "LETTERFEED_AUTH_PASSWORD" in message
            assert "hunter2" not in message


@pytest.mark.parametrize(
    "credentials", [{"auth_username": "admin"}, {"auth_password": "hunter2"}]
)
def test_partial_credentials_cannot_be_saved(
    client: TestClient, db_session: Session, credentials
):
    """The settings API follows the same rule."""
    settings = {"imap_server": "a.com", "imap_username": "u"}

    response = client.post("/imap/settings", json={**settings, **credentials})

    assert response.status_code == 400
    assert not get_settings(db_session).imap_server


def test_partial_credentials_already_saved_do_not_block_other_settings(
    client: TestClient, db_session: Session
):
    """The dialog sends the username back, and offers no way to complete it."""
    db_session.query(SettingsModel).one().auth_username = "admin"
    db_session.commit()

    response = client.post(
        "/imap/settings",
        json={"imap_server": "a.com", "imap_username": "u", "auth_username": "admin"},
    )

    assert response.status_code == 200
