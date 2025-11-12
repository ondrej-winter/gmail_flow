"""Use case for filtering emails."""

from __future__ import annotations

from gmail_flow.email import Email
from gmail_flow.email_filter_service import EmailFilterService
from gmail_flow.filters import (
    DateRangeFilter,
    ReadStatusFilter,
    RecipientFilter,
    SenderFilter,
    SubjectFilter,
)


class FilterEmailsUseCase:
    """Use case for filtering emails using various criteria.

    This use case orchestrates email filtering using domain services.
    """

    def __init__(self) -> None:
        """Initialize the use case."""
        self.filter_service = EmailFilterService()

    def execute(
        self,
        emails: list[Email],
        filters: list[
            SenderFilter | DateRangeFilter | SubjectFilter | ReadStatusFilter | RecipientFilter
        ],
    ) -> list[Email]:
        """Execute the use case to filter emails.

        Args:
            emails: List of emails to filter
            filters: List of filter objects to apply sequentially

        Returns:
            Filtered list of emails

        Example:
            >>> use_case = FilterEmailsUseCase()
            >>> filters = [
            ...     RecipientFilter(base_address="shared@example.com", label="work"),
            ...     ReadStatusFilter(is_read=False)
            ... ]
            >>> filtered = use_case.execute(emails, filters)
        """
        return self.filter_service.apply_filters(emails, filters)
