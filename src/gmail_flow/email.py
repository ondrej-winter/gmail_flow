"""Email entity representing a Gmail message."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from gmail_flow.email_address import EmailAddress


@dataclass
class Email:
    """Entity representing an email message.

    Attributes:
        id: Unique message ID from Gmail
        subject: Email subject line
        sender: Sender's email address
        recipients: List of recipient email addresses
        date: Date and time the email was sent (timezone-aware datetime)
        body: Email body content (plain text)
        is_read: Whether the email has been read
        labels: Gmail labels applied to the email

    Note:
        The `date` attribute is always timezone-aware. When fetched from Gmail,
        it preserves the timezone information from the email headers. If no date
        is available, it defaults to the current UTC time.
    """

    id: str
    subject: str
    sender: EmailAddress
    recipients: list[EmailAddress]
    date: datetime
    body: str
    is_read: bool = False
    labels: list[str] | None = None

    def __post_init__(self) -> None:
        """Initialize default values."""
        if self.labels is None:
            self.labels = []

    def has_recipient_with_base_address(self, base_address: str) -> bool:
        """Check if any recipient matches the given base address.

        Ignores + addressing labels in comparison.

        Args:
            base_address: Base email address to check (without + label)

        Returns:
            True if any recipient matches the base address
        """
        base_lower = base_address.lower()
        return any(recipient.base_address.lower() == base_lower for recipient in self.recipients)

    def has_recipient_with_label(self, base_address: str, label: str) -> bool:
        """Check if any recipient matches base address with specific label.

        Args:
            base_address: Base email address to check
            label: + addressing label to check

        Returns:
            True if any recipient matches base address and label
        """
        base_lower = base_address.lower()
        label_lower = label.lower()
        return any(
            recipient.base_address.lower() == base_lower
            and recipient.label
            and recipient.label.lower() == label_lower
            for recipient in self.recipients
        )

    def __str__(self) -> str:
        """String representation of the email."""
        return f"Email(id={self.id}, subject='{self.subject}', from={self.sender})"
