"""Tests for EmailAddress value object."""

from __future__ import annotations

import pytest

from gmail_flow.email_address import EmailAddress
from gmail_flow.errors import InvalidEmailAddressError


class TestEmailAddressParsing:
    """Tests for email address parsing."""

    def test_parse_simple_email(self):
        """Test parsing a simple email address."""
        # Given: Simple email address
        address = "user@example.com"

        # When: Parse the address
        email_addr = EmailAddress.parse(address)

        # Then: Parts are correctly extracted
        assert email_addr.local == "user"
        assert email_addr.domain == "example.com"
        assert email_addr.full_address == "user@example.com"

    def test_parse_email_with_plus_addressing(self):
        """Test parsing email with + addressing."""
        # Given: Email with + addressing
        address = "user+label@example.com"

        # When: Parse the address
        email_addr = EmailAddress.parse(address)

        # Then: Local part includes + suffix
        assert email_addr.local == "user+label"
        assert email_addr.domain == "example.com"
        assert email_addr.base_local == "user"
        assert email_addr.label == "label"
        assert email_addr.base_address == "user@example.com"

    def test_parse_email_with_multiple_plus_signs(self):
        """Test parsing email with multiple + signs."""
        # Given: Email with multiple + signs
        address = "user+label+extra@example.com"

        # When: Parse the address
        email_addr = EmailAddress.parse(address)

        # Then: Only first + is used as separator
        assert email_addr.local == "user+label+extra"
        assert email_addr.base_local == "user"
        assert email_addr.label == "label+extra"

    def test_parse_email_without_plus_addressing(self):
        """Test parsing email without + addressing."""
        # Given: Email without + addressing
        address = "user@example.com"

        # When: Parse the address
        email_addr = EmailAddress.parse(address)

        # Then: No label is present
        assert email_addr.base_local == "user"
        assert email_addr.label is None
        assert email_addr.base_address == "user@example.com"

    def test_parse_invalid_email_no_at_sign(self):
        """Test parsing invalid email without @ sign."""
        # Given: Invalid email address
        address = "userexample.com"

        # When/Then: Parsing raises error
        with pytest.raises(InvalidEmailAddressError):
            EmailAddress.parse(address)

    def test_parse_invalid_email_multiple_at_signs(self):
        """Test parsing invalid email with multiple @ signs."""
        # Given: Invalid email address
        address = "user@domain@example.com"

        # When/Then: Parsing raises error
        with pytest.raises(InvalidEmailAddressError):
            EmailAddress.parse(address)

    def test_parse_invalid_email_empty_local(self):
        """Test parsing invalid email with empty local part."""
        # Given: Invalid email address
        address = "@example.com"

        # When/Then: Parsing raises error
        with pytest.raises(InvalidEmailAddressError):
            EmailAddress.parse(address)

    def test_parse_invalid_email_empty_domain(self):
        """Test parsing invalid email with empty domain."""
        # Given: Invalid email address
        address = "user@"

        # When/Then: Parsing raises error
        with pytest.raises(InvalidEmailAddressError):
            EmailAddress.parse(address)

    def test_parse_empty_string(self):
        """Test parsing empty string."""
        # Given: Empty string
        address = ""

        # When/Then: Parsing raises error
        with pytest.raises(InvalidEmailAddressError):
            EmailAddress.parse(address)


class TestEmailAddressMatching:
    """Tests for email address matching."""

    def test_matches_base_address_with_same_label(self):
        """Test matching addresses with same label."""
        # Given: Two addresses with same base and label
        addr1 = EmailAddress.parse("user+work@example.com")
        addr2 = EmailAddress.parse("user+work@example.com")

        # When/Then: They match
        assert addr1.matches_base_address(addr2)

    def test_matches_base_address_with_different_labels(self):
        """Test matching addresses with different labels."""
        # Given: Two addresses with same base but different labels
        addr1 = EmailAddress.parse("user+work@example.com")
        addr2 = EmailAddress.parse("user+personal@example.com")

        # When/Then: They match (ignores labels)
        assert addr1.matches_base_address(addr2)

    def test_matches_base_address_one_with_label_one_without(self):
        """Test matching when one has label and other doesn't."""
        # Given: One address with label, one without
        addr1 = EmailAddress.parse("user+work@example.com")
        addr2 = EmailAddress.parse("user@example.com")

        # When/Then: They match
        assert addr1.matches_base_address(addr2)
        assert addr2.matches_base_address(addr1)

    def test_matches_base_address_with_string(self):
        """Test matching with string address."""
        # Given: Address object and string
        addr1 = EmailAddress.parse("user+work@example.com")
        addr2_str = "user+personal@example.com"

        # When/Then: They match
        assert addr1.matches_base_address(addr2_str)

    def test_does_not_match_different_base_addresses(self):
        """Test not matching different base addresses."""
        # Given: Two addresses with different bases
        addr1 = EmailAddress.parse("user1@example.com")
        addr2 = EmailAddress.parse("user2@example.com")

        # When/Then: They don't match
        assert not addr1.matches_base_address(addr2)

    def test_matches_case_insensitive(self):
        """Test matching is case-insensitive."""
        # Given: Two addresses with different cases
        addr1 = EmailAddress.parse("User@Example.com")
        addr2 = EmailAddress.parse("user@example.com")

        # When/Then: They match
        assert addr1.matches_base_address(addr2)


class TestEmailAddressProperties:
    """Tests for email address properties."""

    def test_full_address_property(self):
        """Test full_address property."""
        # Given: Email address
        addr = EmailAddress(local="user+label", domain="example.com")

        # When/Then: Full address is correct
        assert addr.full_address == "user+label@example.com"

    def test_str_representation(self):
        """Test string representation."""
        # Given: Email address
        addr = EmailAddress.parse("user+work@example.com")

        # When/Then: String representation is full address
        assert str(addr) == "user+work@example.com"
