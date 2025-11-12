"""Use case for reading emails from Gmail."""

from __future__ import annotations

from gmail_flow.email import Email
from gmail_flow.gmail_client import IGmailClient


class ReadEmailsUseCase:
    """Use case for fetching emails from Gmail.

    This use case orchestrates the retrieval of emails from Gmail API.
    """

    def __init__(self, gmail_client: IGmailClient) -> None:
        """Initialize the use case.

        Args:
            gmail_client: Gmail client implementation
        """
        self.gmail_client = gmail_client

    def execute(self, max_results: int = 10, query: str | None = None) -> list[Email]:
        """Execute the use case to fetch emails.

        Args:
            max_results: Maximum number of emails to fetch (default: 10)
            query: Optional Gmail search query string

        Returns:
            List of Email entities

        Raises:
            GmailApiError: If fetching fails
            AuthenticationError: If authentication fails

        Example:
            >>> use_case = ReadEmailsUseCase(gmail_client)
            >>> emails = use_case.execute(max_results=50)
            >>> for email in emails:
            ...     print(f"{email.subject} from {email.sender}")
        """
        return self.gmail_client.fetch_messages(max_results=max_results, query=query)
