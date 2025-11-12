"""Gmail client port (interface)."""

from __future__ import annotations

from typing import Protocol

from gmail_flow.email import Email


class IGmailClient(Protocol):
    """Port defining Gmail API operations interface.

    This protocol defines the contract that Gmail API adapters must implement.
    """

    def fetch_messages(self, max_results: int = 10, query: str | None = None) -> list[Email]:
        """Fetch messages from Gmail.

        Args:
            max_results: Maximum number of messages to fetch
            query: Optional Gmail search query string

        Returns:
            List of Email entities

        Raises:
            GmailApiError: If fetching fails
            AuthenticationError: If authentication fails
        """
        ...

    def mark_as_read(self, message_id: str) -> None:
        """Mark a specific message as read.

        Args:
            message_id: Gmail message ID

        Raises:
            EmailNotFoundError: If message is not found
            GmailApiError: If operation fails
            AuthenticationError: If authentication fails
        """
        ...

    def mark_as_read_batch(self, message_ids: list[str]) -> None:
        """Mark multiple messages as read.

        Args:
            message_ids: List of Gmail message IDs

        Raises:
            GmailApiError: If operation fails
            AuthenticationError: If authentication fails
        """
        ...
