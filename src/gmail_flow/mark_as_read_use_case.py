"""Use case for marking emails as read."""

from __future__ import annotations

from gmail_flow.gmail_client import IGmailClient


class MarkAsReadUseCase:
    """Use case for marking emails as read in Gmail.

    This use case orchestrates marking one or more emails as read.
    """

    def __init__(self, gmail_client: IGmailClient) -> None:
        """Initialize the use case.

        Args:
            gmail_client: Gmail client implementation
        """
        self.gmail_client = gmail_client

    def execute(self, message_id: str) -> None:
        """Execute the use case to mark a single email as read.

        Args:
            message_id: Gmail message ID to mark as read

        Raises:
            EmailNotFoundError: If message is not found
            GmailApiError: If operation fails
            AuthenticationError: If authentication fails

        Example:
            >>> use_case = MarkAsReadUseCase(gmail_client)
            >>> use_case.execute("message_id_123")
        """
        self.gmail_client.mark_as_read(message_id)

    def execute_batch(self, message_ids: list[str]) -> None:
        """Execute the use case to mark multiple emails as read.

        Args:
            message_ids: List of Gmail message IDs to mark as read

        Raises:
            GmailApiError: If operation fails
            AuthenticationError: If authentication fails

        Example:
            >>> use_case = MarkAsReadUseCase(gmail_client)
            >>> use_case.execute_batch(["id1", "id2", "id3"])
        """
        self.gmail_client.mark_as_read_batch(message_ids)
