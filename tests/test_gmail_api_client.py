"""Tests for GmailApiClient."""

from __future__ import annotations

import base64
from datetime import UTC

import pytest
from googleapiclient.errors import HttpError

from gmail_flow.errors import AuthenticationError, EmailNotFoundError, GmailApiError
from gmail_flow.gmail_api_client import GmailApiClient


@pytest.fixture
def mock_token_provider(mocker):
    """Create mock OAuth token provider."""
    provider = mocker.Mock()
    mock_credentials = mocker.Mock()
    provider.refresh_if_needed.return_value = mock_credentials
    return provider


@pytest.fixture
def mock_gmail_service(mocker):
    """Create mock Gmail API service."""
    return mocker.Mock()


@pytest.fixture
def sample_gmail_message():
    """Create sample Gmail API message."""
    return {
        "id": "msg123",
        "labelIds": ["INBOX", "UNREAD"],
        "payload": {
            "headers": [
                {"name": "Subject", "value": "Test Email"},
                {"name": "From", "value": "sender@example.com"},
                {"name": "To", "value": "recipient@example.com"},
                {"name": "Date", "value": "Mon, 1 Jan 2024 12:00:00 +0000"},
            ],
            "body": {"data": base64.urlsafe_b64encode(b"Test body").decode()},
        },
    }


class TestGmailApiClientInit:
    """Tests for GmailApiClient initialization."""

    def test_init_with_token_provider(self, mock_token_provider):
        """Test initialization with token provider."""
        client = GmailApiClient(token_provider=mock_token_provider)

        assert client.token_provider is mock_token_provider
        assert client._service is None

    def test_get_service_creates_service_on_first_call(self, mock_token_provider, mocker):
        """Test that service is created on first call."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        client = GmailApiClient(token_provider=mock_token_provider)
        service = client._get_service()

        assert service is mock_service
        mock_token_provider.refresh_if_needed.assert_called_once()
        mock_build.assert_called_once()

    def test_get_service_returns_cached_service(self, mock_token_provider, mocker):
        """Test that subsequent calls return cached service."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        client = GmailApiClient(token_provider=mock_token_provider)
        service1 = client._get_service()
        service2 = client._get_service()

        assert service1 is service2
        mock_build.assert_called_once()

    def test_get_service_raises_authentication_error_on_failure(
        self, mock_token_provider, mocker
    ):
        """Test that service creation errors raise AuthenticationError."""
        mock_token_provider.refresh_if_needed.side_effect = Exception("Token error")

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(AuthenticationError, match="Failed to create Gmail service"):
            client._get_service()


class TestGmailApiClientFetchMessages:
    """Tests for GmailApiClient.fetch_messages()."""

    def test_fetch_messages_success(
        self, mock_token_provider, sample_gmail_message, mocker
    ):
        """Test fetching messages successfully."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        # Mock list response
        mock_service.users().messages().list().execute.return_value = {
            "messages": [{"id": "msg123"}]
        }

        # Mock get response
        mock_service.users().messages().get().execute.return_value = sample_gmail_message

        client = GmailApiClient(token_provider=mock_token_provider)
        emails = client.fetch_messages(max_results=10)

        assert len(emails) == 1
        assert emails[0].id == "msg123"
        assert emails[0].subject == "Test Email"
        assert emails[0].sender.full_address == "sender@example.com"

    def test_fetch_messages_with_query(self, mock_token_provider, mocker):
        """Test fetching messages with search query."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_service.users().messages().list().execute.return_value = {"messages": []}

        client = GmailApiClient(token_provider=mock_token_provider)
        client.fetch_messages(max_results=5, query="is:unread")

        # Verify query parameter was passed
        call_args = mock_service.users().messages().list.call_args
        assert call_args[1]["q"] == "is:unread"
        assert call_args[1]["maxResults"] == 5

    def test_fetch_messages_returns_empty_list_when_no_messages(
        self, mock_token_provider, mocker
    ):
        """Test fetching messages returns empty list when no messages."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_service.users().messages().list().execute.return_value = {"messages": []}

        client = GmailApiClient(token_provider=mock_token_provider)
        emails = client.fetch_messages()

        assert emails == []

    def test_fetch_messages_skips_not_found_messages(
        self, mock_token_provider, sample_gmail_message, mocker
    ):
        """Test that messages that can't be found are skipped."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        # Mock list with 2 messages
        mock_service.users().messages().list().execute.return_value = {
            "messages": [{"id": "msg1"}, {"id": "msg2"}]
        }

        # First message throws 404, second succeeds
        mock_response = mocker.Mock()
        mock_response.status = 404
        http_error = HttpError(resp=mock_response, content=b"Not found")

        mock_service.users().messages().get().execute.side_effect = [
            http_error,
            sample_gmail_message,
        ]

        client = GmailApiClient(token_provider=mock_token_provider)
        emails = client.fetch_messages()

        assert len(emails) == 1
        assert emails[0].id == "msg123"

    def test_fetch_messages_raises_authentication_error_on_401(
        self, mock_token_provider, mocker
    ):
        """Test that 401 errors raise AuthenticationError."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_response = mocker.Mock()
        mock_response.status = 401
        http_error = HttpError(resp=mock_response, content=b"Unauthorized")
        mock_service.users().messages().list().execute.side_effect = http_error

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(AuthenticationError, match="Authentication failed"):
            client.fetch_messages()

    def test_fetch_messages_raises_gmail_api_error_on_http_error(
        self, mock_token_provider, mocker
    ):
        """Test that other HTTP errors raise GmailApiError."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_response = mocker.Mock()
        mock_response.status = 500
        http_error = HttpError(resp=mock_response, content=b"Server error")
        mock_service.users().messages().list().execute.side_effect = http_error

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(GmailApiError, match="Failed to fetch messages"):
            client.fetch_messages()

    def test_fetch_messages_raises_gmail_api_error_on_unexpected_error(
        self, mock_token_provider, mocker
    ):
        """Test that unexpected errors raise GmailApiError."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_service.users().messages().list().execute.side_effect = Exception(
            "Unexpected"
        )

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(GmailApiError, match="Unexpected error fetching messages"):
            client.fetch_messages()


class TestGmailApiClientMarkAsRead:
    """Tests for GmailApiClient.mark_as_read()."""

    def test_mark_as_read_success(self, mock_token_provider, mocker):
        """Test marking message as read successfully."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_service.users().messages().modify().execute.return_value = {}

        client = GmailApiClient(token_provider=mock_token_provider)
        client.mark_as_read("msg123")

        # Verify modify was called with correct parameters
        call_args = mock_service.users().messages().modify.call_args
        assert call_args[1]["id"] == "msg123"
        assert call_args[1]["body"] == {"removeLabelIds": ["UNREAD"]}

    def test_mark_as_read_raises_email_not_found_on_404(
        self, mock_token_provider, mocker
    ):
        """Test that 404 errors raise EmailNotFoundError."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_response = mocker.Mock()
        mock_response.status = 404
        http_error = HttpError(resp=mock_response, content=b"Not found")
        mock_service.users().messages().modify().execute.side_effect = http_error

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(EmailNotFoundError, match="Email msg123 not found"):
            client.mark_as_read("msg123")

    def test_mark_as_read_raises_authentication_error_on_401(
        self, mock_token_provider, mocker
    ):
        """Test that 401 errors raise AuthenticationError."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_response = mocker.Mock()
        mock_response.status = 401
        http_error = HttpError(resp=mock_response, content=b"Unauthorized")
        mock_service.users().messages().modify().execute.side_effect = http_error

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(AuthenticationError, match="Authentication failed"):
            client.mark_as_read("msg123")

    def test_mark_as_read_raises_gmail_api_error_on_http_error(
        self, mock_token_provider, mocker
    ):
        """Test that other HTTP errors raise GmailApiError."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_response = mocker.Mock()
        mock_response.status = 500
        http_error = HttpError(resp=mock_response, content=b"Server error")
        mock_service.users().messages().modify().execute.side_effect = http_error

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(GmailApiError, match="Failed to mark email as read"):
            client.mark_as_read("msg123")

    def test_mark_as_read_raises_gmail_api_error_on_unexpected_error(
        self, mock_token_provider, mocker
    ):
        """Test that unexpected errors raise GmailApiError."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_service.users().messages().modify().execute.side_effect = Exception(
            "Unexpected"
        )

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(GmailApiError, match="Unexpected error marking email as read"):
            client.mark_as_read("msg123")


class TestGmailApiClientMarkAsReadBatch:
    """Tests for GmailApiClient.mark_as_read_batch()."""

    def test_mark_as_read_batch_success(self, mock_token_provider, mocker):
        """Test marking multiple messages as read successfully."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_service.users().messages().batchModify().execute.return_value = {}

        client = GmailApiClient(token_provider=mock_token_provider)
        message_ids = ["msg1", "msg2", "msg3"]
        client.mark_as_read_batch(message_ids)

        # Verify batchModify was called with correct parameters
        call_args = mock_service.users().messages().batchModify.call_args
        assert call_args[1]["body"]["ids"] == message_ids
        assert call_args[1]["body"]["removeLabelIds"] == ["UNREAD"]

    def test_mark_as_read_batch_raises_authentication_error_on_401(
        self, mock_token_provider, mocker
    ):
        """Test that 401 errors raise AuthenticationError."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_response = mocker.Mock()
        mock_response.status = 401
        http_error = HttpError(resp=mock_response, content=b"Unauthorized")
        mock_service.users().messages().batchModify().execute.side_effect = http_error

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(AuthenticationError, match="Authentication failed"):
            client.mark_as_read_batch(["msg1", "msg2"])

    def test_mark_as_read_batch_raises_gmail_api_error_on_http_error(
        self, mock_token_provider, mocker
    ):
        """Test that other HTTP errors raise GmailApiError."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_response = mocker.Mock()
        mock_response.status = 500
        http_error = HttpError(resp=mock_response, content=b"Server error")
        mock_service.users().messages().batchModify().execute.side_effect = http_error

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(GmailApiError, match="Failed to mark emails as read"):
            client.mark_as_read_batch(["msg1", "msg2"])

    def test_mark_as_read_batch_raises_gmail_api_error_on_unexpected_error(
        self, mock_token_provider, mocker
    ):
        """Test that unexpected errors raise GmailApiError."""
        mock_build = mocker.patch("gmail_flow.gmail_api_client.build")
        mock_service = mocker.Mock()
        mock_build.return_value = mock_service

        mock_service.users().messages().batchModify().execute.side_effect = Exception(
            "Unexpected"
        )

        client = GmailApiClient(token_provider=mock_token_provider)

        with pytest.raises(GmailApiError, match="Unexpected error marking emails as read"):
            client.mark_as_read_batch(["msg1", "msg2"])


class TestGmailApiClientMessageMapping:
    """Tests for GmailApiClient._map_to_email()."""

    def test_map_to_email_with_complete_message(
        self, mock_token_provider, sample_gmail_message
    ):
        """Test mapping complete Gmail message to Email entity."""
        client = GmailApiClient(token_provider=mock_token_provider)
        email = client._map_to_email(sample_gmail_message)

        assert email.id == "msg123"
        assert email.subject == "Test Email"
        assert email.sender.full_address == "sender@example.com"
        assert len(email.recipients) == 1
        assert email.recipients[0].full_address == "recipient@example.com"
        assert email.body == "Test body"
        assert email.is_read is False  # UNREAD label present
        assert email.labels is not None
        assert "INBOX" in email.labels

    def test_map_to_email_with_read_status(self, mock_token_provider, sample_gmail_message):
        """Test mapping message marked as read."""
        sample_gmail_message["labelIds"] = ["INBOX"]  # No UNREAD label

        client = GmailApiClient(token_provider=mock_token_provider)
        email = client._map_to_email(sample_gmail_message)

        assert email.is_read is True

    def test_map_to_email_with_multiple_recipients(
        self, mock_token_provider, sample_gmail_message
    ):
        """Test mapping message with multiple recipients."""
        # Update headers to include multiple recipients
        for header in sample_gmail_message["payload"]["headers"]:
            if header["name"] == "To":
                header["value"] = "recipient1@example.com, recipient2@example.com"

        client = GmailApiClient(token_provider=mock_token_provider)
        email = client._map_to_email(sample_gmail_message)

        assert len(email.recipients) == 2
        assert email.recipients[0].full_address == "recipient1@example.com"
        assert email.recipients[1].full_address == "recipient2@example.com"

    def test_map_to_email_with_sender_in_brackets(
        self, mock_token_provider, sample_gmail_message
    ):
        """Test mapping sender with display name and brackets."""
        # Update From header
        for header in sample_gmail_message["payload"]["headers"]:
            if header["name"] == "From":
                header["value"] = "John Doe <sender@example.com>"

        client = GmailApiClient(token_provider=mock_token_provider)
        email = client._map_to_email(sample_gmail_message)

        assert email.sender.full_address == "sender@example.com"

    def test_map_to_email_with_missing_subject(
        self, mock_token_provider, sample_gmail_message
    ):
        """Test mapping message with missing subject."""
        # Remove Subject header
        sample_gmail_message["payload"]["headers"] = [
            h for h in sample_gmail_message["payload"]["headers"] if h["name"] != "Subject"
        ]

        client = GmailApiClient(token_provider=mock_token_provider)
        email = client._map_to_email(sample_gmail_message)

        assert email.subject == "(No subject)"

    def test_map_to_email_with_missing_sender(
        self, mock_token_provider, sample_gmail_message
    ):
        """Test mapping message with missing sender."""
        # Remove From header
        sample_gmail_message["payload"]["headers"] = [
            h for h in sample_gmail_message["payload"]["headers"] if h["name"] != "From"
        ]

        client = GmailApiClient(token_provider=mock_token_provider)
        email = client._map_to_email(sample_gmail_message)

        assert email.sender.full_address == "unknown@unknown.com"

    def test_map_to_email_with_invalid_date(
        self, mock_token_provider, sample_gmail_message
    ):
        """Test mapping message with invalid date."""
        # Set invalid date
        for header in sample_gmail_message["payload"]["headers"]:
            if header["name"] == "Date":
                header["value"] = "Invalid date"

        client = GmailApiClient(token_provider=mock_token_provider)
        email = client._map_to_email(sample_gmail_message)

        # Should default to current UTC time
        assert email.date.tzinfo == UTC

    def test_map_to_email_with_missing_date(
        self, mock_token_provider, sample_gmail_message
    ):
        """Test mapping message with missing date."""
        # Remove Date header
        sample_gmail_message["payload"]["headers"] = [
            h for h in sample_gmail_message["payload"]["headers"] if h["name"] != "Date"
        ]

        client = GmailApiClient(token_provider=mock_token_provider)
        email = client._map_to_email(sample_gmail_message)

        # Should default to current UTC time
        assert email.date.tzinfo == UTC


class TestGmailApiClientBodyExtraction:
    """Tests for GmailApiClient._get_message_body()."""

    def test_get_message_body_from_simple_payload(self, mock_token_provider):
        """Test extracting body from simple payload."""
        payload = {
            "body": {"data": base64.urlsafe_b64encode(b"Simple body text").decode()}
        }

        client = GmailApiClient(token_provider=mock_token_provider)
        body = client._get_message_body(payload)

        assert body == "Simple body text"

    def test_get_message_body_from_multipart_payload(self, mock_token_provider):
        """Test extracting body from multipart payload."""
        payload = {
            "parts": [
                {
                    "mimeType": "text/plain",
                    "body": {
                        "data": base64.urlsafe_b64encode(b"Plain text body").decode()
                    },
                },
                {
                    "mimeType": "text/html",
                    "body": {
                        "data": base64.urlsafe_b64encode(b"<html>HTML body</html>").decode()
                    },
                },
            ]
        }

        client = GmailApiClient(token_provider=mock_token_provider)
        body = client._get_message_body(payload)

        assert body == "Plain text body"

    def test_get_message_body_returns_empty_string_when_no_body(self, mock_token_provider):
        """Test that empty string is returned when no body is found."""
        payload = {"parts": [{"mimeType": "application/pdf", "body": {}}]}

        client = GmailApiClient(token_provider=mock_token_provider)
        body = client._get_message_body(payload)

        assert body == ""

    def test_get_message_body_handles_unicode(self, mock_token_provider):
        """Test extracting body with unicode characters."""
        unicode_text = "Hello 世界 🌍"
        payload = {
            "body": {
                "data": base64.urlsafe_b64encode(unicode_text.encode("utf-8")).decode()
            }
        }

        client = GmailApiClient(token_provider=mock_token_provider)
        body = client._get_message_body(payload)

        assert body == unicode_text
