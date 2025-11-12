"""Filter value objects for email filtering."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from gmail_flow.errors import InvalidFilterError


@dataclass(frozen=True)
class SenderFilter:
    """Filter emails by sender address.

    Attributes:
        sender_address: Email address to filter by (can be partial match)
        exact_match: If True, require exact match; if False, allow partial match
    """

    sender_address: str
    exact_match: bool = True

    def __post_init__(self) -> None:
        """Validate filter parameters."""
        if not self.sender_address:
            raise InvalidFilterError("Sender address cannot be empty")


@dataclass(frozen=True)
class DateRangeFilter:
    """Filter emails by date range.

    Attributes:
        start_date: Start of date range (inclusive), None for no lower bound
        end_date: End of date range (inclusive), None for no upper bound

    Note:
        When filtering emails from Gmail, use timezone-aware datetimes to avoid
        comparison errors. Email dates from Gmail are always timezone-aware.

    Example:
        from datetime import datetime, timezone, timedelta

        # Filter emails from the last 7 days
        week_ago = datetime.now(tz=timezone.utc) - timedelta(days=7)
        filter = DateRangeFilter(start_date=week_ago)
    """

    start_date: datetime | None = None
    end_date: datetime | None = None

    def __post_init__(self) -> None:
        """Validate filter parameters."""
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise InvalidFilterError("Start date must be before or equal to end date")


@dataclass(frozen=True)
class SubjectFilter:
    """Filter emails by subject keywords.

    Attributes:
        keywords: List of keywords to search for in subject
        match_all: If True, all keywords must be present; if False, any keyword matches
        case_sensitive: If True, perform case-sensitive matching
    """

    keywords: list[str]
    match_all: bool = False
    case_sensitive: bool = False

    def __post_init__(self) -> None:
        """Validate filter parameters."""
        if not self.keywords:
            raise InvalidFilterError("Keywords list cannot be empty")
        if any(not keyword for keyword in self.keywords):
            raise InvalidFilterError("Keywords cannot be empty strings")


@dataclass(frozen=True)
class ReadStatusFilter:
    """Filter emails by read/unread status.

    Attributes:
        is_read: True to filter for read emails, False for unread emails
    """

    is_read: bool


@dataclass(frozen=True)
class RecipientFilter:
    """Filter emails by recipient address with + addressing support.

    Supports filtering by base address and optional + label.

    Attributes:
        base_address: Base email address (without + label) to filter by
        label: Optional + addressing label to filter by
        exact_label_match: If True, require exact label match; if False, accept any label

    Examples:
        # Filter for shared@example.com with any label
        RecipientFilter(base_address="shared@example.com")

        # Filter for shared+user1@example.com specifically
        RecipientFilter(base_address="shared@example.com", label="user1")
    """

    base_address: str
    label: str | None = None
    exact_label_match: bool = True

    def __post_init__(self) -> None:
        """Validate filter parameters."""
        if not self.base_address or "@" not in self.base_address:
            raise InvalidFilterError(f"Invalid base address format: {self.base_address}")
        if "+" in self.base_address:
            raise InvalidFilterError(
                "Base address should not contain + label. Use the label parameter instead."
            )
