"""Tests for the service client implementation."""

from datetime import datetime
from unittest.mock import Mock, patch

from mail_client_service_api_client.models import (
    Email as ApiEmail,
)
from mail_client_service_api_client.models import (
    EmailAddress as ApiEmailAddress,
)
import pytest

from email_api import Email
from mail_service_client_impl import ServiceClient


@pytest.fixture
def mock_api_response():
    """Create mock API response."""
    return [
        ApiEmail(
            id="1",
            subject="Test Email",
            sender=ApiEmailAddress(address="sender@example.com", name="Sender"),
            recipients=[ApiEmailAddress(address="recipient@example.com", name=None)],
            date_sent="2024-01-15T10:00:00Z",
            date_received="2024-01-15T10:01:00Z",
            body="Test body",
        ),
    ]


class TestServiceClient:
    """Test cases for ServiceClient."""

    def test_initialization(self):
        """Test client initialization."""
        client = ServiceClient(base_url="http://localhost:8000", token="test-token")
        assert client._client.base_url == "http://localhost:8000"

    @patch("mail_service_client_impl.service_client.get_messages")
    def test_get_messages_success(self, mock_get_messages, mock_api_response):
        """Test successful message retrieval."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.parsed = mock_api_response
        mock_get_messages.sync_detailed.return_value = mock_response

        client = ServiceClient(base_url="http://localhost:8000")
        messages = list(client.get_messages(limit=10))

        assert len(messages) == 1
        assert isinstance(messages[0], Email)
        assert messages[0].subject == "Test Email"
        assert messages[0].sender.address == "sender@example.com"

    @patch("mail_service_client_impl.service_client.get_messages")
    def test_get_messages_authentication_error(self, mock_get_messages):
        """Test authentication error handling."""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_get_messages.sync_detailed.return_value = mock_response

        client = ServiceClient(base_url="http://localhost:8000")

        with pytest.raises(RuntimeError, match="Authentication failed"):
            list(client.get_messages())

    @patch("mail_service_client_impl.service_client.get_messages")
    def test_get_messages_connection_error(self, mock_get_messages):
        """Test connection error handling."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_get_messages.sync_detailed.return_value = mock_response

        client = ServiceClient(base_url="http://localhost:8000")

        with pytest.raises(ConnectionError, match="Service returned status 500"):
            list(client.get_messages())

    def test_convert_email(self, mock_api_response):
        """Test email conversion from API model."""
        client = ServiceClient(base_url="http://localhost:8000")
        email = client._convert_email(mock_api_response[0])

        assert isinstance(email, Email)
        assert email.id == "1"
        assert email.subject == "Test Email"
        assert email.sender.address == "sender@example.com"
        assert email.sender.name == "Sender"
        assert len(email.recipients) == 1
        assert email.recipients[0].address == "recipient@example.com"

    def test_parse_datetime(self):
        """Test datetime parsing."""
        client = ServiceClient(base_url="http://localhost:8000")
        dt = client._parse_datetime("2024-01-15T10:00:00Z")

        assert isinstance(dt, datetime)
        assert dt.year == 2024
        assert dt.month == 1
        assert dt.day == 15
        assert dt.hour == 10
        assert dt.tzinfo is not None
