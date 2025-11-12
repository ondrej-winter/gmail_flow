"""Email address value object with + addressing support."""

from __future__ import annotations

from dataclasses import dataclass

from gmail_flow.errors import InvalidEmailAddressError


@dataclass(frozen=True)
class EmailAddress:
    """Value object representing an email address.

    Supports Gmail's + addressing (e.g., user+label@example.com).

    Attributes:
        local: Local part of the email address (everything before @)
        domain: Domain part of the email address (everything after @)
    """

    local: str
    domain: str

    @property
    def full_address(self) -> str:
        """Get the complete email address."""
        return f"{self.local}@{self.domain}"

    @property
    def base_local(self) -> str:
        """Get the base local part without + addressing label.

        Example:
            user+label -> user
            user -> user
        """
        if "+" in self.local:
            return self.local.split("+")[0]
        return self.local

    @property
    def label(self) -> str | None:
        """Get the + addressing label if present.

        Example:
            user+label -> label
            user -> None
        """
        if "+" in self.local:
            parts = self.local.split("+", 1)
            return parts[1] if len(parts) > 1 else None
        return None

    @property
    def base_address(self) -> str:
        """Get the base email address without + addressing label.

        Example:
            user+label@example.com -> user@example.com
        """
        return f"{self.base_local}@{self.domain}"

    @classmethod
    def parse(cls, address: str) -> EmailAddress:
        """Parse an email address string.

        Args:
            address: Email address string in format 'local@domain'

        Returns:
            EmailAddress value object

        Raises:
            InvalidEmailAddressError: If address format is invalid

        Example:
            >>> addr = EmailAddress.parse("user+work@example.com")
            >>> addr.base_local
            'user'
            >>> addr.label
            'work'
        """
        if not address or "@" not in address:
            raise InvalidEmailAddressError(f"Invalid email address format: {address}")

        parts = address.split("@")
        if len(parts) != 2:
            raise InvalidEmailAddressError(f"Invalid email address format: {address}")

        local, domain = parts
        if not local or not domain:
            raise InvalidEmailAddressError(f"Invalid email address format: {address}")

        return cls(local=local, domain=domain)

    def matches_base_address(self, other: EmailAddress | str) -> bool:
        """Check if this address matches another address's base.

        Ignores + addressing labels in comparison.

        Args:
            other: Another EmailAddress object or email string

        Returns:
            True if base addresses match
        """
        if isinstance(other, str):
            other = EmailAddress.parse(other)

        return self.base_address.lower() == other.base_address.lower()

    def __str__(self) -> str:
        """String representation returns full email address."""
        return self.full_address
