"""Tests for OAuth2TokenManager."""

from __future__ import annotations

import pytest
from google.oauth2.credentials import Credentials

from gmail_flow.errors import AuthenticationError
from gmail_flow.oauth2_token_manager import OAuth2TokenManager


class TestOAuth2TokenManagerInit:
    """Tests for OAuth2TokenManager initialization."""

    def test_init_with_valid_params(self):
        """Test initialization with all required parameters."""
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
        )

        assert manager.client_id == "test_id"
        assert manager.client_secret == "test_secret"
        assert manager.refresh_token == "test_token"
        assert manager.token_uri == "https://oauth2.googleapis.com/token"
        assert "https://www.googleapis.com/auth/gmail.readonly" in manager.scopes
        assert "https://www.googleapis.com/auth/gmail.modify" in manager.scopes

    def test_init_with_custom_token_uri(self):
        """Test initialization with custom token URI."""
        custom_uri = "https://custom.oauth.com/token"
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
            token_uri=custom_uri,
        )

        assert manager.token_uri == custom_uri

    def test_init_with_custom_scopes(self):
        """Test initialization with custom scopes."""
        custom_scopes = ["https://www.googleapis.com/auth/gmail.readonly"]
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
            scopes=custom_scopes,
        )

        assert manager.scopes == custom_scopes

    def test_init_with_empty_client_id_raises_error(self):
        """Test that empty client_id raises ValueError."""
        with pytest.raises(ValueError, match="client_id cannot be empty"):
            OAuth2TokenManager(
                client_id="",
                client_secret="test_secret",
                refresh_token="test_token",
            )

    def test_init_with_empty_client_secret_raises_error(self):
        """Test that empty client_secret raises ValueError."""
        with pytest.raises(ValueError, match="client_secret cannot be empty"):
            OAuth2TokenManager(
                client_id="test_id",
                client_secret="",
                refresh_token="test_token",
            )

    def test_init_with_empty_refresh_token_raises_error(self):
        """Test that empty refresh_token raises ValueError."""
        with pytest.raises(ValueError, match="refresh_token cannot be empty"):
            OAuth2TokenManager(
                client_id="test_id",
                client_secret="test_secret",
                refresh_token="",
            )


class TestOAuth2TokenManagerGetCredentials:
    """Tests for OAuth2TokenManager.get_credentials()."""

    def test_get_credentials_creates_credentials_on_first_call(self):
        """Test that credentials are created on first call."""
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
        )

        credentials = manager.get_credentials()

        assert isinstance(credentials, Credentials)
        assert credentials.client_id == "test_id"
        assert credentials.client_secret == "test_secret"
        assert credentials.refresh_token == "test_token"
        assert credentials.token_uri == "https://oauth2.googleapis.com/token"

    def test_get_credentials_returns_same_instance(self):
        """Test that subsequent calls return the same credentials instance."""
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
        )

        credentials1 = manager.get_credentials()
        credentials2 = manager.get_credentials()

        assert credentials1 is credentials2

    def test_get_credentials_uses_custom_scopes(self):
        """Test that credentials use custom scopes."""
        custom_scopes = ["scope1", "scope2"]
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
            scopes=custom_scopes,
        )

        credentials = manager.get_credentials()

        assert credentials.scopes == custom_scopes


class TestOAuth2TokenManagerRefresh:
    """Tests for OAuth2TokenManager.refresh_if_needed()."""

    def test_refresh_if_needed_with_valid_credentials(self, mocker):
        """Test that valid credentials are not refreshed."""
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
        )

        # Mock credentials as valid
        mock_credentials = mocker.Mock(spec=Credentials)
        mock_credentials.valid = True
        mock_credentials.refresh_token = "test_token"
        manager._credentials = mock_credentials

        result = manager.refresh_if_needed()

        assert result is mock_credentials
        mock_credentials.refresh.assert_not_called()

    def test_refresh_if_needed_refreshes_expired_credentials(self, mocker):
        """Test that expired credentials are refreshed."""
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
        )

        # Mock credentials as expired
        mock_credentials = mocker.Mock(spec=Credentials)
        mock_credentials.valid = False
        mock_credentials.refresh_token = "test_token"
        manager._credentials = mock_credentials

        mocker.patch("gmail_flow.oauth2_token_manager.Request")
        result = manager.refresh_if_needed()

        assert result is mock_credentials
        mock_credentials.refresh.assert_called_once()

    def test_refresh_if_needed_raises_error_on_refresh_failure(self, mocker):
        """Test that refresh errors are propagated as AuthenticationError."""
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
        )

        # Mock credentials that fail to refresh
        mock_credentials = mocker.Mock(spec=Credentials)
        mock_credentials.valid = False
        mock_credentials.refresh_token = "test_token"
        mock_credentials.refresh.side_effect = Exception("Network error")
        manager._credentials = mock_credentials

        mocker.patch("gmail_flow.oauth2_token_manager.Request")
        with pytest.raises(AuthenticationError, match="Failed to refresh token"):
            manager.refresh_if_needed()

    def test_refresh_if_needed_raises_error_without_refresh_token(self, mocker):
        """Test that missing refresh token raises AuthenticationError."""
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
        )

        # Mock credentials without refresh token
        mock_credentials = mocker.Mock(spec=Credentials)
        mock_credentials.valid = False
        mock_credentials.refresh_token = None
        manager._credentials = mock_credentials

        with pytest.raises(AuthenticationError, match="No refresh token available"):
            manager.refresh_if_needed()


class TestOAuth2TokenManagerIntegration:
    """Integration tests for OAuth2TokenManager."""

    def test_full_flow_with_custom_parameters(self):
        """Test complete flow with custom parameters."""
        manager = OAuth2TokenManager(
            client_id="custom_id",
            client_secret="custom_secret",
            refresh_token="custom_token",
            token_uri="https://custom.com/token",
            scopes=["custom_scope"],
        )

        credentials = manager.get_credentials()

        assert credentials.client_id == "custom_id"
        assert credentials.client_secret == "custom_secret"
        assert credentials.refresh_token == "custom_token"
        assert credentials.token_uri == "https://custom.com/token"
        assert credentials.scopes == ["custom_scope"]

    def test_credentials_created_with_default_scopes(self):
        """Test that default scopes are applied correctly."""
        manager = OAuth2TokenManager(
            client_id="test_id",
            client_secret="test_secret",
            refresh_token="test_token",
        )

        credentials = manager.get_credentials()

        assert credentials.scopes is not None
        assert len(credentials.scopes) == 2
        assert "https://www.googleapis.com/auth/gmail.readonly" in credentials.scopes
        assert "https://www.googleapis.com/auth/gmail.modify" in credentials.scopes
