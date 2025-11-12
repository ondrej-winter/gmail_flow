"""Tests for EmailFilterService."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from gmail_flow.email import Email
from gmail_flow.email_address import EmailAddress
from gmail_flow.email_filter_service import EmailFilterService
from gmail_flow.filters import (
    DateRangeFilter,
    ReadStatusFilter,
    RecipientFilter,
    SenderFilter,
    SubjectFilter,
)


@pytest.fixture
def sample_emails() -> list[Email]:
    """Create sample emails for testing."""
    return [
        Email(
            id="1",
            subject="Meeting tomorrow",
            sender=EmailAddress.parse("boss@company.com"),
            recipients=[EmailAddress.parse("shared+user1@example.com")],
            date=datetime(2024, 1, 15, 10, 0),
            body="Let's meet at 10am",
            is_read=False,
        ),
        Email(
            id="2",
            subject="Project update",
            sender=EmailAddress.parse("colleague@company.com"),
            recipients=[EmailAddress.parse("shared+user2@example.com")],
            date=datetime(2024, 1, 16, 14, 30),
            body="Here's the latest update",
            is_read=True,
        ),
        Email(
            id="3",
            subject="Meeting notes",
            sender=EmailAddress.parse("boss@company.com"),
            recipients=[EmailAddress.parse("shared+user1@example.com")],
            date=datetime(2024, 1, 17, 9, 0),
            body="Notes from today's meeting",
            is_read=False,
        ),
        Email(
            id="4",
            subject="Lunch invitation",
            sender=EmailAddress.parse("friend@personal.com"),
            recipients=[EmailAddress.parse("shared@example.com")],
            date=datetime(2024, 1, 18, 12, 0),
            body="Want to grab lunch?",
            is_read=True,
        ),
    ]


class TestFilterBySender:
    """Tests for filtering by sender."""

    def test_filter_by_sender_exact_match(self, sample_emails):
        """Test filtering by exact sender match."""
        # Given: Sender filter with exact match
        service = EmailFilterService()
        filter_obj = SenderFilter(sender_address="boss@company.com", exact_match=True)

        # When: Apply filter
        result = service.filter_by_sender(sample_emails, filter_obj)

        # Then: Only emails from boss are returned
        assert len(result) == 2
        assert all(email.sender.full_address == "boss@company.com" for email in result)

    def test_filter_by_sender_partial_match(self, sample_emails):
        """Test filtering by partial sender match."""
        # Given: Sender filter with partial match
        service = EmailFilterService()
        filter_obj = SenderFilter(sender_address="company.com", exact_match=False)

        # When: Apply filter
        result = service.filter_by_sender(sample_emails, filter_obj)

        # Then: All emails from company.com domain are returned
        assert len(result) == 3

    def test_filter_by_sender_case_insensitive(self, sample_emails):
        """Test filtering is case-insensitive."""
        # Given: Sender filter with different case
        service = EmailFilterService()
        filter_obj = SenderFilter(sender_address="BOSS@COMPANY.COM", exact_match=True)

        # When: Apply filter
        result = service.filter_by_sender(sample_emails, filter_obj)

        # Then: Matches are found
        assert len(result) == 2


class TestFilterByDateRange:
    """Tests for filtering by date range."""

    def test_filter_by_start_date_only(self, sample_emails):
        """Test filtering with only start date."""
        # Given: Date range filter with start date
        service = EmailFilterService()
        filter_obj = DateRangeFilter(start_date=datetime(2024, 1, 16, 0, 0))

        # When: Apply filter
        result = service.filter_by_date_range(sample_emails, filter_obj)

        # Then: Only emails from start date onwards
        assert len(result) == 3
        assert all(email.date >= datetime(2024, 1, 16, 0, 0) for email in result)

    def test_filter_by_end_date_only(self, sample_emails):
        """Test filtering with only end date."""
        # Given: Date range filter with end date
        service = EmailFilterService()
        filter_obj = DateRangeFilter(end_date=datetime(2024, 1, 16, 23, 59))

        # When: Apply filter
        result = service.filter_by_date_range(sample_emails, filter_obj)

        # Then: Only emails up to end date
        assert len(result) == 2
        assert all(email.date <= datetime(2024, 1, 16, 23, 59) for email in result)

    def test_filter_by_date_range(self, sample_emails):
        """Test filtering with both start and end dates."""
        # Given: Date range filter with both dates
        service = EmailFilterService()
        filter_obj = DateRangeFilter(
            start_date=datetime(2024, 1, 16, 0, 0),
            end_date=datetime(2024, 1, 17, 23, 59),
        )

        # When: Apply filter
        result = service.filter_by_date_range(sample_emails, filter_obj)

        # Then: Only emails within range
        assert len(result) == 2


class TestFilterBySubject:
    """Tests for filtering by subject."""

    def test_filter_by_subject_any_keyword(self, sample_emails):
        """Test filtering by any keyword match."""
        # Given: Subject filter with multiple keywords
        service = EmailFilterService()
        filter_obj = SubjectFilter(keywords=["meeting", "project"], match_all=False)

        # When: Apply filter
        result = service.filter_by_subject(sample_emails, filter_obj)

        # Then: Emails with any keyword are returned
        assert len(result) == 3

    def test_filter_by_subject_all_keywords(self, sample_emails):
        """Test filtering by all keywords match."""
        # Given: Subject filter requiring all keywords
        service = EmailFilterService()
        filter_obj = SubjectFilter(keywords=["meeting", "tomorrow"], match_all=True)

        # When: Apply filter
        result = service.filter_by_subject(sample_emails, filter_obj)

        # Then: Only emails with all keywords
        assert len(result) == 1
        assert result[0].id == "1"

    def test_filter_by_subject_case_sensitive(self, sample_emails):
        """Test case-sensitive subject filtering."""
        # Given: Case-sensitive subject filter
        service = EmailFilterService()
        filter_obj = SubjectFilter(keywords=["Meeting"], case_sensitive=True)

        # When: Apply filter
        result = service.filter_by_subject(sample_emails, filter_obj)

        # Then: Only exact case matches (both "Meeting tomorrow" and "Meeting notes")
        assert len(result) == 2

    def test_filter_by_subject_case_insensitive(self, sample_emails):
        """Test case-insensitive subject filtering."""
        # Given: Case-insensitive subject filter
        service = EmailFilterService()
        filter_obj = SubjectFilter(keywords=["MEETING"], case_sensitive=False)

        # When: Apply filter
        result = service.filter_by_subject(sample_emails, filter_obj)

        # Then: Case doesn't matter
        assert len(result) == 2


class TestFilterByReadStatus:
    """Tests for filtering by read status."""

    def test_filter_unread_emails(self, sample_emails):
        """Test filtering for unread emails."""
        # Given: Filter for unread emails
        service = EmailFilterService()
        filter_obj = ReadStatusFilter(is_read=False)

        # When: Apply filter
        result = service.filter_by_read_status(sample_emails, filter_obj)

        # Then: Only unread emails returned
        assert len(result) == 2
        assert all(not email.is_read for email in result)

    def test_filter_read_emails(self, sample_emails):
        """Test filtering for read emails."""
        # Given: Filter for read emails
        service = EmailFilterService()
        filter_obj = ReadStatusFilter(is_read=True)

        # When: Apply filter
        result = service.filter_by_read_status(sample_emails, filter_obj)

        # Then: Only read emails returned
        assert len(result) == 2
        assert all(email.is_read for email in result)


class TestFilterByRecipient:
    """Tests for filtering by recipient with + addressing."""

    def test_filter_by_recipient_with_specific_label(self, sample_emails):
        """Test filtering by recipient with specific label."""
        # Given: Recipient filter with label
        service = EmailFilterService()
        filter_obj = RecipientFilter(base_address="shared@example.com", label="user1")

        # When: Apply filter
        result = service.filter_by_recipient(sample_emails, filter_obj)

        # Then: Only emails to user1 label
        assert len(result) == 2
        assert all(email.id in ["1", "3"] for email in result)

    def test_filter_by_recipient_base_address_only(self, sample_emails):
        """Test filtering by base address without label requirement."""
        # Given: Recipient filter without label
        service = EmailFilterService()
        filter_obj = RecipientFilter(base_address="shared@example.com")

        # When: Apply filter
        result = service.filter_by_recipient(sample_emails, filter_obj)

        # Then: All emails to shared@example.com (any label or no label)
        assert len(result) == 4

    def test_filter_by_recipient_label_not_exact(self, sample_emails):
        """Test filtering by recipient with any label."""
        # Given: Recipient filter with label but not exact match
        service = EmailFilterService()
        filter_obj = RecipientFilter(
            base_address="shared@example.com", label="user1", exact_label_match=False
        )

        # When: Apply filter
        result = service.filter_by_recipient(sample_emails, filter_obj)

        # Then: All emails to shared@example.com (any label)
        assert len(result) == 4


class TestFilterByDateRangeWithTimezone:
    """Tests for filtering by date range with timezone-aware datetimes."""

    def test_filter_timezone_aware_emails(self):
        """Test filtering emails with timezone-aware datetimes."""
        # Given: Emails with timezone-aware dates
        emails = [
            Email(
                id="1",
                subject="Test 1",
                sender=EmailAddress.parse("test@example.com"),
                recipients=[EmailAddress.parse("user@example.com")],
                date=datetime(2024, 1, 15, 10, 0, tzinfo=UTC),
                body="Test",
                is_read=False,
            ),
            Email(
                id="2",
                subject="Test 2",
                sender=EmailAddress.parse("test@example.com"),
                recipients=[EmailAddress.parse("user@example.com")],
                date=datetime(2024, 1, 20, 14, 0, tzinfo=UTC),
                body="Test",
                is_read=False,
            ),
        ]
        service = EmailFilterService()
        filter_obj = DateRangeFilter(start_date=datetime(2024, 1, 18, 0, 0, tzinfo=UTC))

        # When: Apply filter
        result = service.filter_by_date_range(emails, filter_obj)

        # Then: Only emails after start date
        assert len(result) == 1
        assert result[0].id == "2"

    def test_filter_mixed_timezone_dates(self):
        """Test filtering with different timezones."""
        # Given: Emails with different timezone dates
        emails = [
            Email(
                id="1",
                subject="Test 1",
                sender=EmailAddress.parse("test@example.com"),
                recipients=[EmailAddress.parse("user@example.com")],
                date=datetime(2024, 1, 15, 10, 0, tzinfo=UTC),
                body="Test",
                is_read=False,
            ),
            Email(
                id="2",
                subject="Test 2",
                sender=EmailAddress.parse("test@example.com"),
                recipients=[EmailAddress.parse("user@example.com")],
                date=datetime(2024, 1, 16, 14, 0, tzinfo=UTC),
                body="Test",
                is_read=False,
            ),
        ]
        service = EmailFilterService()
        # Filter with UTC timezone
        filter_obj = DateRangeFilter(
            start_date=datetime(2024, 1, 16, 0, 0, tzinfo=UTC),
            end_date=datetime(2024, 1, 17, 0, 0, tzinfo=UTC),
        )

        # When: Apply filter
        result = service.filter_by_date_range(emails, filter_obj)

        # Then: Only emails in range
        assert len(result) == 1
        assert result[0].id == "2"


class TestApplyFilters:
    """Tests for applying multiple filters."""

    def test_apply_multiple_filters_sequentially(self, sample_emails):
        """Test applying multiple filters in sequence."""
        # Given: Multiple filters
        service = EmailFilterService()
        filters = [
            SenderFilter(sender_address="company.com", exact_match=False),
            ReadStatusFilter(is_read=False),
        ]

        # When: Apply all filters
        result = service.apply_filters(sample_emails, filters)

        # Then: Filters are applied sequentially
        assert len(result) == 2
        assert all(
            "company.com" in email.sender.full_address and not email.is_read for email in result
        )

    def test_apply_empty_filter_list(self, sample_emails):
        """Test applying no filters returns all emails."""
        # Given: Empty filter list
        service = EmailFilterService()
        filters = []

        # When: Apply filters
        result = service.apply_filters(sample_emails, filters)

        # Then: All emails returned
        assert len(result) == 4

    def test_apply_filters_complex_combination(self, sample_emails):
        """Test complex filter combination."""
        # Given: Multiple filters of different types
        service = EmailFilterService()
        filters = [
            RecipientFilter(base_address="shared@example.com", label="user1"),
            DateRangeFilter(start_date=datetime(2024, 1, 15, 0, 0)),
            SubjectFilter(keywords=["meeting"], case_sensitive=False),
        ]

        # When: Apply all filters
        result = service.apply_filters(sample_emails, filters)

        # Then: All filters are satisfied
        assert len(result) == 2
        assert all(email.id in ["1", "3"] for email in result)
