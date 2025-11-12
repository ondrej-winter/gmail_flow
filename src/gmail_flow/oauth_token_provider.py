"""OAuth token provider port (interface)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from google.oauth2.credentials import Credentials


class IOAuthTokenProvider(Protocol):
    """Port defining OAuth token management interface.

    This protocol defines the contract for OAuth2 token providers.
    """

    def get_credentials(self) -> Credentials:
        """Get current OAuth2 credentials.

        Returns:
            Google OAuth2 Credentials object

        Raises:
            AuthenticationError: If credentials cannot be obtained
        """
        ...

    def refresh_if_needed(self) -> Credentials:
        """Refresh OAuth2 credentials if they are expired.

        Returns:
            Refreshed Google OAuth2 Credentials object

        Raises:
            AuthenticationError: If refresh fails
        """
        ...
