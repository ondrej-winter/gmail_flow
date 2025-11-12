#!/usr/bin/env python3
"""Script to generate Gmail OAuth2 refresh token.

This script guides you through the OAuth2 consent flow to generate
a refresh token that can be used for automated Gmail access.
"""

from __future__ import annotations

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow

# Gmail API scopes
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
]


def main() -> None:
    """Run the OAuth2 flow to generate a refresh token."""
    print("=" * 70)
    print("Gmail Flow - OAuth2 Token Generator")
    print("=" * 70)
    print()
    print("This script will generate a refresh token for Gmail API access.")
    print("You'll need your OAuth2 Client ID and Client Secret from")
    print("the Google Cloud Console.")
    print()

    # Get client credentials
    client_id = input("Enter your Client ID: ").strip()
    client_secret = input("Enter your Client Secret: ").strip()

    if not client_id or not client_secret:
        print("\nError: Client ID and Client Secret are required.")
        return

    print("\nStarting OAuth2 flow...")
    print("Your browser will open for authentication.")
    print()

    # Create OAuth2 flow
    flow = InstalledAppFlow.from_client_config(
        {
            "installed": {
                "client_id": client_id,
                "client_secret": client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": ["http://localhost"],
            }
        },
        scopes=SCOPES,
    )

    # Run local server for OAuth callback
    try:
        credentials = flow.run_local_server(
            port=0,
            authorization_prompt_message="",
            success_message="Authentication successful! You can close this window.",
        )

        # Test token refresh to ensure it works
        credentials.refresh(Request())

        print("\n" + "=" * 70)
        print("SUCCESS! Refresh token generated")
        print("=" * 70)
        print()
        print("Add the following to your .env file:")
        print()
        print(f"GMAIL_CLIENT_ID={client_id}")
        print(f"GMAIL_CLIENT_SECRET={client_secret}")
        print(f"GMAIL_REFRESH_TOKEN={credentials.refresh_token}")
        print()
        print("=" * 70)
        print()
        print("IMPORTANT: Keep these credentials secure!")
        print("Do NOT commit the .env file to version control.")
        print()

    except Exception as e:
        print(f"\nError during authentication: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure your Client ID and Client Secret are correct")
        print("2. Make sure you've enabled the Gmail API in Google Cloud Console")
        print("3. Check that your OAuth consent screen is configured")
        print("4. Verify redirect URIs include http://localhost")


if __name__ == "__main__":
    main()
