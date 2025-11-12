"""Example: Read and filter emails using Gmail Flow.

This example demonstrates:
1. Reading emails from Gmail
2. Filtering by recipient with + addressing
3. Filtering by multiple criteria
4. Marking emails as read
"""

from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta

from gmail_flow.filter_emails_use_case import FilterEmailsUseCase
from gmail_flow.filters import DateRangeFilter, ReadStatusFilter, RecipientFilter, SenderFilter
from gmail_flow.gmail_api_client import GmailApiClient
from gmail_flow.mark_as_read_use_case import MarkAsReadUseCase
from gmail_flow.oauth2_token_manager import OAuth2TokenManager
from gmail_flow.read_emails_use_case import ReadEmailsUseCase


def main() -> None:
    """Run the example."""
    print("=" * 70)
    print("Gmail Flow - Example: Read and Filter Emails")
    print("=" * 70)
    print()

    # Load OAuth2 credentials from environment variables
    client_id = os.getenv("GMAIL_CLIENT_ID")
    client_secret = os.getenv("GMAIL_CLIENT_SECRET")
    refresh_token = os.getenv("GMAIL_REFRESH_TOKEN")

    if not client_id or not client_secret or not refresh_token:
        print("Error: Missing required environment variables:")
        print("- GMAIL_CLIENT_ID")
        print("- GMAIL_CLIENT_SECRET")
        print("- GMAIL_REFRESH_TOKEN")
        print("\nSee .env.example for details.")
        return

    # Initialize OAuth2 token manager
    try:
        token_manager = OAuth2TokenManager(
            client_id=client_id,
            client_secret=client_secret,
            refresh_token=refresh_token,
        )
    except ValueError as e:
        print(f"Error: {e}")
        return

    # Initialize Gmail API client
    gmail_client = GmailApiClient(token_manager)

    # Create use cases
    read_use_case = ReadEmailsUseCase(gmail_client)
    filter_use_case = FilterEmailsUseCase()
    mark_read_use_case = MarkAsReadUseCase(gmail_client)

    print("Fetching emails from Gmail...")
    try:
        emails = read_use_case.execute(max_results=20)
        print(f"Found {len(emails)} emails\n")
    except Exception as e:
        print(f"Error fetching emails: {e}")
        return

    if not emails:
        print("No emails found.")
        return

    # Display all emails
    print("All emails:")
    print("-" * 70)
    for email in emails:
        status = "✓ Read" if email.is_read else "✗ Unread"
        print(f"[{status}] {email.subject[:50]}")
        print(f"  From: {email.sender}")
        print(f"  To: {', '.join(str(r) for r in email.recipients)}")
        print(f"  Date: {email.date.strftime('%Y-%m-%d %H:%M')}")
        print()

    # Example 1: Filter by recipient with + addressing
    print("\n" + "=" * 70)
    print("Example 1: Filter by + addressing")
    print("=" * 70)
    print("Looking for emails to shared+work@example.com...")
    recipient_filter = RecipientFilter(base_address="shared@example.com", label="work")
    work_emails = filter_use_case.execute(emails, [recipient_filter])
    print(f"Found {len(work_emails)} work emails")

    # Example 2: Filter unread emails from specific sender
    print("\n" + "=" * 70)
    print("Example 2: Multiple filters")
    print("=" * 70)
    print("Looking for unread emails from @company.com domain...")
    filters = [
        SenderFilter(sender_address="company.com", exact_match=False),
        ReadStatusFilter(is_read=False),
    ]
    unread_work = filter_use_case.execute(emails, filters)
    print(f"Found {len(unread_work)} unread emails from company domain")

    # Example 3: Filter by date range
    print("\n" + "=" * 70)
    print("Example 3: Date range filter")
    print("=" * 70)
    print("Looking for emails from the last 7 days...")
    week_ago = datetime.now(tz=UTC) - timedelta(days=7)
    week_ago = week_ago.replace(hour=0, minute=0, second=0, microsecond=0)
    date_filter = DateRangeFilter(start_date=week_ago)
    recent_emails = filter_use_case.execute(emails, [date_filter])
    print(f"Found {len(recent_emails)} recent emails")

    # Example 4: Mark emails as read
    if unread_work:
        print("\n" + "=" * 70)
        print("Example 4: Mark emails as read")
        print("=" * 70)
        print(f"Marking {len(unread_work)} emails as read...")
        try:
            # Mark first email as read (single)
            if unread_work:
                mark_read_use_case.execute(unread_work[0].id)
                print(f"✓ Marked '{unread_work[0].subject[:40]}...' as read")

            # Mark remaining as read in batch
            if len(unread_work) > 1:
                remaining_ids = [email.id for email in unread_work[1:]]
                mark_read_use_case.execute_batch(remaining_ids)
                print(f"✓ Marked {len(remaining_ids)} more emails as read in batch")
        except Exception as e:
            print(f"Error marking emails as read: {e}")

    print("\n" + "=" * 70)
    print("Example completed!")
    print("=" * 70)


if __name__ == "__main__":
    main()
