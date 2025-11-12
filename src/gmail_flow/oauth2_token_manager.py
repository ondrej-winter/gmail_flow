"""OAuth2 token manager implementation."""

from __future__ import annotations

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

from gmail_flow.errors import AuthenticationError


class OAuth2TokenManager:
    """OAuth2 token manager for Gmail API.

    Manages OAuth2 credentials and handles automatic token refresh.
    """

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        refresh_token: str,
        token_uri: str = "https://oauth2.googleapis.com/token",
        scopes: list[str] | None = None,
    ) -> None:
        """Initialize the token manager.

        Args:
            client_id: OAuth2 client ID
            client_secret: OAuth2 client secret
            refresh_token: OAuth2 refresh token
            token_uri: Token endpoint URL (default: Google's OAuth2 token URI)
            scopes: List of OAuth2 scopes (defaults to Gmail readonly + modify)

        Raises:
            ValueError: If any required parameter is empty
        """
        if not client_id:
            raise ValueError("client_id cannot be empty")
        if not client_secret:
            raise ValueError("client_secret cannot be empty")
        if not refresh_token:
            raise ValueError("refresh_token cannot be empty")

        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token
        self.token_uri = token_uri
        self.scopes = scopes or [
            "https://www.googleapis.com/auth/gmail.readonly",
            "https://www.googleapis.com/auth/gmail.modify",
        ]

        self._credentials: Credentials | None = None

    def get_credentials(self) -> Credentials:
        """Get current OAuth2 credentials.

        Returns:
            Google OAuth2 Credentials object

        Raises:
            AuthenticationError: If credentials cannot be obtained
        """
        if self._credentials is None:
            self._credentials = self._create_credentials()

        return self._credentials

    def refresh_if_needed(self) -> Credentials:
        """Refresh OAuth2 credentials if they are expired.

        Returns:
            Refreshed Google OAuth2 Credentials object

        Raises:
            AuthenticationError: If refresh fails
        """
        credentials = self.get_credentials()

        if not credentials.valid:
            if credentials.refresh_token:
                try:
                    credentials.refresh(Request())
                except Exception as e:
                    raise AuthenticationError(f"Failed to refresh token: {e}") from e
            else:
                raise AuthenticationError("No refresh token available")

        return credentials

    def _create_credentials(self) -> Credentials:
        """Create OAuth2 credentials from stored parameters.

        Returns:
            Google OAuth2 Credentials object
        """
        return Credentials(
            token=None,  # Will be obtained on first use
            refresh_token=self.refresh_token,
            token_uri=self.token_uri,
            client_id=self.client_id,
            client_secret=self.client_secret,
            scopes=self.scopes,
        )
