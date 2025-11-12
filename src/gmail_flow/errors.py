"""Error classes for Gmail Flow."""

from __future__ import annotations


# Domain errors
class DomainError(Exception):
    """Base exception for domain errors."""


class InvalidEmailAddressError(DomainError):
    """Raised when email address format is invalid."""


class InvalidFilterError(DomainError):
    """Raised when filter parameters are invalid."""


# Application errors
class ApplicationError(Exception):
    """Base exception for application layer errors."""


class EmailNotFoundError(ApplicationError):
    """Raised when an email cannot be found."""


class AuthenticationError(ApplicationError):
    """Raised when authentication fails."""


class GmailApiError(ApplicationError):
    """Raised when Gmail API operation fails."""
