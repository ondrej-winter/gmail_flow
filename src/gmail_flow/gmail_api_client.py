"""Gmail API client implementation."""

from __future__ import annotations

import base64
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from gmail_flow.email import Email
from gmail_flow.email_address import EmailAddress
from gmail_flow.errors import AuthenticationError, EmailNotFoundError, GmailApiError
from gmail_flow.oauth_token_provider import IOAuthTokenProvider


class GmailApiClient:
    """Gmail API client adapter.

    Implements IGmailClient port using Google's Gmail API.
    """

    def __init__(self, token_provider: IOAuthTokenProvider) -> None:
        """Initialize the Gmail API client.

        Args:
            token_provider: OAuth2 token provider
        """
        self.token_provider = token_provider
        self._service = None

    def _get_service(self):
        """Get or create Gmail API service.

        Returns:
            Gmail API service instance
        """
        if self._service is None:
            try:
                credentials = self.token_provider.refresh_if_needed()
                self._service = build("gmail", "v1", credentials=credentials)
            except Exception as e:
                raise AuthenticationError(f"Failed to create Gmail service: {e}") from e

        return self._service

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
        try:
            service = self._get_service()

            # List messages
            results = (
                service.users()
                .messages()
                .list(userId="me", maxResults=max_results, q=query)
                .execute()
            )

            messages = results.get("messages", [])
            if not messages:
                return []

            # Fetch full message details
            emails = []
            for message in messages:
                try:
                    email = self._fetch_single_message(message["id"])
                    emails.append(email)
                except EmailNotFoundError:
                    # Skip messages that can't be found
                    continue

            return emails

        except HttpError as e:
            if e.resp.status == 401:
                raise AuthenticationError(f"Authentication failed: {e}") from e
            raise GmailApiError(f"Failed to fetch messages: {e}") from e
        except Exception as e:
            raise GmailApiError(f"Unexpected error fetching messages: {e}") from e

    def mark_as_read(self, message_id: str) -> None:
        """Mark a specific message as read.

        Args:
            message_id: Gmail message ID

        Raises:
            EmailNotFoundError: If message is not found
            GmailApiError: If operation fails
            AuthenticationError: If authentication fails
        """
        try:
            service = self._get_service()

            service.users().messages().modify(
                userId="me", id=message_id, body={"removeLabelIds": ["UNREAD"]}
            ).execute()

        except HttpError as e:
            if e.resp.status == 404:
                raise EmailNotFoundError(f"Email {message_id} not found") from e
            if e.resp.status == 401:
                raise AuthenticationError(f"Authentication failed: {e}") from e
            raise GmailApiError(f"Failed to mark email as read: {e}") from e
        except Exception as e:
            raise GmailApiError(f"Unexpected error marking email as read: {e}") from e

    def mark_as_read_batch(self, message_ids: list[str]) -> None:
        """Mark multiple messages as read.

        Args:
            message_ids: List of Gmail message IDs

        Raises:
            GmailApiError: If operation fails
            AuthenticationError: If authentication fails
        """
        try:
            service = self._get_service()

            service.users().messages().batchModify(
                userId="me",
                body={"ids": message_ids, "removeLabelIds": ["UNREAD"]},
            ).execute()

        except HttpError as e:
            if e.resp.status == 401:
                raise AuthenticationError(f"Authentication failed: {e}") from e
            raise GmailApiError(f"Failed to mark emails as read: {e}") from e
        except Exception as e:
            raise GmailApiError(f"Unexpected error marking emails as read: {e}") from e

    def _fetch_single_message(self, message_id: str) -> Email:
        """Fetch a single message with full details.

        Args:
            message_id: Gmail message ID

        Returns:
            Email entity

        Raises:
            EmailNotFoundError: If message is not found
            GmailApiError: If fetching fails
        """
        try:
            service = self._get_service()

            message = (
                service.users().messages().get(userId="me", id=message_id, format="full").execute()
            )

            return self._map_to_email(message)

        except HttpError as e:
            if e.resp.status == 404:
                raise EmailNotFoundError(f"Email {message_id} not found") from e
            raise GmailApiError(f"Failed to fetch email: {e}") from e

    def _map_to_email(self, message: dict) -> Email:
        """Map Gmail API message to Email entity.

        Args:
            message: Gmail API message dict

        Returns:
            Email entity
        """
        headers = {h["name"]: h["value"] for h in message["payload"]["headers"]}

        # Parse sender
        sender = EmailAddress.parse(
            headers.get("From", "unknown@unknown.com").split("<")[-1].strip(">")
        )

        # Parse recipients
        recipients = []
        to_header = headers.get("To", "")
        if to_header:
            for addr in to_header.split(","):
                addr = addr.strip().split("<")[-1].strip(">")
                if addr and "@" in addr:
                    recipients.append(EmailAddress.parse(addr))

        # Parse date
        date_str = headers.get("Date", "")
        try:
            date = parsedate_to_datetime(date_str) if date_str else datetime.now(tz=UTC)
        except Exception:
            date = datetime.now(tz=UTC)

        # Get body
        body = self._get_message_body(message["payload"])

        # Check if read
        is_read = "UNREAD" not in message.get("labelIds", [])

        # Get labels
        labels = message.get("labelIds", [])

        return Email(
            id=message["id"],
            subject=headers.get("Subject", "(No subject)"),
            sender=sender,
            recipients=recipients,
            date=date,
            body=body,
            is_read=is_read,
            labels=labels,
        )

    def _get_message_body(self, payload: dict) -> str:
        """Extract message body from payload.

        Args:
            payload: Gmail API message payload

        Returns:
            Message body text
        """
        if "body" in payload and "data" in payload["body"]:
            return base64.urlsafe_b64decode(payload["body"]["data"]).decode(
                "utf-8", errors="ignore"
            )

        if "parts" in payload:
            for part in payload["parts"]:
                if part["mimeType"] == "text/plain":
                    if "data" in part["body"]:
                        return base64.urlsafe_b64decode(part["body"]["data"]).decode(
                            "utf-8", errors="ignore"
                        )

        return ""
