"""Domain service for filtering emails."""

from __future__ import annotations

from gmail_flow.email import Email
from gmail_flow.filters import (
    DateRangeFilter,
    ReadStatusFilter,
    RecipientFilter,
    SenderFilter,
    SubjectFilter,
)


class EmailFilterService:
    """Domain service for applying filters to email collections."""

    def filter_by_sender(self, emails: list[Email], filter_obj: SenderFilter) -> list[Email]:
        """Filter emails by sender address.

        Args:
            emails: List of emails to filter
            filter_obj: Sender filter criteria

        Returns:
            Filtered list of emails
        """
        sender_lower = filter_obj.sender_address.lower()

        if filter_obj.exact_match:
            return [email for email in emails if email.sender.full_address.lower() == sender_lower]
        else:
            return [email for email in emails if sender_lower in email.sender.full_address.lower()]

    def filter_by_date_range(self, emails: list[Email], filter_obj: DateRangeFilter) -> list[Email]:
        """Filter emails by date range.

        Args:
            emails: List of emails to filter
            filter_obj: Date range filter criteria

        Returns:
            Filtered list of emails
        """
        filtered = emails

        if filter_obj.start_date:
            filtered = [email for email in filtered if email.date >= filter_obj.start_date]

        if filter_obj.end_date:
            filtered = [email for email in filtered if email.date <= filter_obj.end_date]

        return filtered

    def filter_by_subject(self, emails: list[Email], filter_obj: SubjectFilter) -> list[Email]:
        """Filter emails by subject keywords.

        Args:
            emails: List of emails to filter
            filter_obj: Subject filter criteria

        Returns:
            Filtered list of emails
        """
        filtered = []

        for email in emails:
            subject = email.subject if filter_obj.case_sensitive else email.subject.lower()
            keywords = (
                filter_obj.keywords
                if filter_obj.case_sensitive
                else [kw.lower() for kw in filter_obj.keywords]
            )

            if filter_obj.match_all:
                # All keywords must be present
                if all(kw in subject for kw in keywords):
                    filtered.append(email)
            else:
                # Any keyword matches
                if any(kw in subject for kw in keywords):
                    filtered.append(email)

        return filtered

    def filter_by_read_status(
        self, emails: list[Email], filter_obj: ReadStatusFilter
    ) -> list[Email]:
        """Filter emails by read/unread status.

        Args:
            emails: List of emails to filter
            filter_obj: Read status filter criteria

        Returns:
            Filtered list of emails
        """
        return [email for email in emails if email.is_read == filter_obj.is_read]

    def filter_by_recipient(self, emails: list[Email], filter_obj: RecipientFilter) -> list[Email]:
        """Filter emails by recipient address with + addressing support.

        Args:
            emails: List of emails to filter
            filter_obj: Recipient filter criteria

        Returns:
            Filtered list of emails
        """
        filtered = []

        for email in emails:
            # If label is specified, filter by exact label match
            if filter_obj.label:
                if filter_obj.exact_label_match:
                    if email.has_recipient_with_label(filter_obj.base_address, filter_obj.label):
                        filtered.append(email)
                else:
                    # Any label is acceptable, just check base address
                    if email.has_recipient_with_base_address(filter_obj.base_address):
                        filtered.append(email)
            else:
                # No label specified, match base address only
                if email.has_recipient_with_base_address(filter_obj.base_address):
                    filtered.append(email)

        return filtered

    def apply_filters(
        self,
        emails: list[Email],
        filters: list[
            SenderFilter | DateRangeFilter | SubjectFilter | ReadStatusFilter | RecipientFilter
        ],
    ) -> list[Email]:
        """Apply multiple filters sequentially to emails.

        Filters are applied in the order provided, each filter narrowing
        the results from the previous filter.

        Args:
            emails: List of emails to filter
            filters: List of filter objects to apply

        Returns:
            Filtered list of emails
        """
        result = emails

        for filter_obj in filters:
            if isinstance(filter_obj, SenderFilter):
                result = self.filter_by_sender(result, filter_obj)
            elif isinstance(filter_obj, DateRangeFilter):
                result = self.filter_by_date_range(result, filter_obj)
            elif isinstance(filter_obj, SubjectFilter):
                result = self.filter_by_subject(result, filter_obj)
            elif isinstance(filter_obj, ReadStatusFilter):
                result = self.filter_by_read_status(result, filter_obj)
            elif isinstance(filter_obj, RecipientFilter):
                result = self.filter_by_recipient(result, filter_obj)

        return result
