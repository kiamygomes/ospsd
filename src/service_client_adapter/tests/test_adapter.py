"""Tests for the service client adapter."""

from unittest.mock import MagicMock, Mock, patch

import httpx
import pytest

from email_api import Email, EmailAddress
from service_client_adapter import (
    get_inbox,
    search_by_sender,
    search_by_subject,
    search_emails,
)


@pytest.fixture
def sample_api_response() -> list[dict]:
    """Create sample API response data."""
    return [
        {
            "id": "1",
            "subject": "Meeting Tomorrow",
            "sender": {"address": "boss@company.com", "name": "Boss"},
            "recipients": [{"address": "me@company.com", "name": "Me"}],
            "date_sent": "2024-01-15T10:00:00Z",
            "date_received": "2024-01-15T10:01:00Z",
            "body": "Let's meet tomorrow at 10am to discuss the project.",
        },
        {
            "id": "2",
            "subject": "Project Update",
            "sender": {"address": "colleague@company.com", "name": "Colleague"},
            "recipients": [{"address": "me@company.com", "name": None}],
            "date_sent": "2024-01-14T15:30:00Z",
            "date_received": "2024-01-14T15:31:00Z",
            "body": "Here's the latest update on our project status.",
        },
        {
            "id": "3",
            "subject": "Invoice #12345",
            "sender": {"address": "billing@vendor.com", "name": None},
            "recipients": [{"address": "me@company.com", "name": None}],
            "date_sent": "2024-01-13T09:00:00Z",
            "date_received": "2024-01-13T09:01:00Z",
            "body": "Please find attached invoice #12345 for services rendered.",
        },
    ]


class TestGetInbox:
    """Test cases for get_inbox function."""

    @patch("httpx.Client")
    def test_get_inbox_returns_emails(
        self,
        mock_client_class: Mock,
        sample_api_response: list[dict],
    ) -> None:
        """Test that get_inbox returns Email objects."""
        mock_response = Mock()
        mock_response.json.return_value = sample_api_response
        mock_response.raise_for_status.return_value = None

        mock_client = MagicMock()
        mock_client.get.return_value = mock_response
        mock_client.__enter__.return_value = mock_client
        mock_client.__exit__.return_value = None
        mock_client_class.return_value = mock_client

        messages = get_inbox("http://localhost:8000", limit=10)

        assert len(messages) == 3
        assert all(isinstance(msg, Email) for msg in messages)
        assert messages[0].subject == "Meeting Tomorrow"
        mock_client.get.assert_called_once_with(
            "/api/messages",
            params={"limit": 10},
        )

    @patch("httpx.Client")
    def test_get_inbox_with_limit(
        self,
        mock_client_class: Mock,
        sample_api_response: list[dict],
    ) -> None:
        """Test get_inbox with limit parameter."""
        mock_response = Mock()
        mock_response.json.return_value = sample_api_response[:2]
        mock_response.raise_for_status.return_value = None

        mock_client = MagicMock()
        mock_client.get.return_value = mock_response
        mock_client.__enter__.return_value = mock_client
        mock_client.__exit__.return_value = None
        mock_client_class.return_value = mock_client

        messages = get_inbox("http://localhost:8000", limit=2)

        assert len(messages) == 2
        mock_client.get.assert_called_once_with("/api/messages", params={"limit": 2})

    @patch("httpx.Client")
    def test_get_inbox_handles_http_error(self, mock_client_class: Mock) -> None:
        """Test get_inbox handles HTTP errors."""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            "500 Server Error",
            request=Mock(),
            response=Mock(),
        )

        mock_client = MagicMock()
        mock_client.get.return_value = mock_response
        mock_client.__enter__.return_value = mock_client
        mock_client.__exit__.return_value = None
        mock_client_class.return_value = mock_client

        with pytest.raises(httpx.HTTPStatusError):
            get_inbox("http://localhost:8000")


class TestSearchBySender:
    """Test cases for search_by_sender function."""

    @patch("service_client_adapter.adapter.get_inbox")
    def test_search_by_sender_email(self, mock_get_inbox: Mock) -> None:
        """Test searching by sender email address."""
        mock_get_inbox.return_value = [
            Email(
                id="1",
                subject="Meeting Tomorrow",
                sender=EmailAddress(address="boss@company.com", name="Boss"),
                recipients=[],
                date_sent="2024-01-15T10:00:00Z",
                date_received="2024-01-15T10:01:00Z",
                body="Test",
            ),
            Email(
                id="2",
                subject="Other",
                sender=EmailAddress(address="other@company.com", name="Other"),
                recipients=[],
                date_sent="2024-01-15T10:00:00Z",
                date_received="2024-01-15T10:01:00Z",
                body="Test",
            ),
        ]

        results = search_by_sender("http://localhost:8000", "boss@company.com")

        assert len(results) == 1
        assert results[0].subject == "Meeting Tomorrow"

    @patch("service_client_adapter.adapter.get_inbox")
    def test_search_by_sender_case_insensitive(self, mock_get_inbox: Mock) -> None:
        """Test that sender search is case-insensitive."""
        mock_get_inbox.return_value = [
            Email(
                id="1",
                subject="Meeting Tomorrow",
                sender=EmailAddress(address="boss@company.com", name="Boss"),
                recipients=[],
                date_sent="2024-01-15T10:00:00Z",
                date_received="2024-01-15T10:01:00Z",
                body="Test",
            ),
        ]

        results = search_by_sender("http://localhost:8000", "BOSS")

        assert len(results) == 1


class TestSearchBySubject:
    """Test cases for search_by_subject function."""

    @patch("service_client_adapter.adapter.get_inbox")
    def test_search_by_subject(self, mock_get_inbox: Mock) -> None:
        """Test searching by subject."""
        mock_get_inbox.return_value = [
            Email(
                id="1",
                subject="Project Update",
                sender=EmailAddress(address="test@test.com"),
                recipients=[],
                date_sent="2024-01-15T10:00:00Z",
                date_received="2024-01-15T10:01:00Z",
                body="Test",
            ),
            Email(
                id="2",
                subject="Other",
                sender=EmailAddress(address="test@test.com"),
                recipients=[],
                date_sent="2024-01-15T10:00:00Z",
                date_received="2024-01-15T10:01:00Z",
                body="Test",
            ),
        ]

        results = search_by_subject("http://localhost:8000", "project")

        assert len(results) == 1
        assert results[0].subject == "Project Update"


class TestSearchEmails:
    """Test cases for search_emails function."""

    @patch("service_client_adapter.adapter.search_by_subject")
    def test_search_emails_by_subject(self, mock_search: Mock) -> None:
        """Test search_emails with subject parameter."""
        mock_search.return_value = []

        search_emails("http://localhost:8000", subject="meeting")

        mock_search.assert_called_once_with(
            "http://localhost:8000",
            "meeting",
            limit=None,
        )

    @patch("service_client_adapter.adapter.search_by_sender")
    def test_search_emails_by_sender(self, mock_search: Mock) -> None:
        """Test search_emails with sender parameter."""
        mock_search.return_value = []

        search_emails("http://localhost:8000", sender="boss")

        mock_search.assert_called_once_with("http://localhost:8000", "boss", limit=None)

    @patch("service_client_adapter.adapter.get_inbox")
    def test_search_emails_no_parameters(self, mock_get_inbox: Mock) -> None:
        """Test search_emails with no parameters returns recent."""
        mock_get_inbox.return_value = []

        search_emails("http://localhost:8000")

        mock_get_inbox.assert_called_once_with("http://localhost:8000", limit=10)
