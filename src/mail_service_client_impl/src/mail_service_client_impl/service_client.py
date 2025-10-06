"""Service client implementation that wraps the auto-generated API client."""

from collections.abc import Iterator
from datetime import datetime

from mail_client_service_api_client import AuthenticatedClient
from mail_client_service_api_client.api.messages import get_messages
from mail_client_service_api_client.models import Email as ApiEmail

from email_api import Client, Email, EmailAddress


class ServiceClient(Client):
    """Implementation of email_api.Client using the auto-generated service client."""

    def __init__(self, base_url: str, token: str | None = None) -> None:
        """Initialize service client.

        Args:
            base_url: Base URL of the mail service
            token: Optional authentication token
        """
        self._client = AuthenticatedClient(
            base_url=base_url,
            token=token or "",
        )

    def get_messages(self, limit: int | None = None) -> Iterator[Email]:
        """Return an iterator of messages from inbox.

        Args:
            limit: Maximum number of messages to retrieve (optional)

        Yields:
            Email objects from the service

        Raises:
            ConnectionError: If unable to connect to mail service
            RuntimeError: If authentication fails
        """
        try:
            response = get_messages.sync_detailed(
                client=self._client,
                limit=limit,
            )

            if response.status_code == 401:
                msg = "Authentication failed"
                raise RuntimeError(msg)

            if response.status_code != 200:
                msg = f"Service returned status {response.status_code}"
                raise ConnectionError(msg)

            if response.parsed is None:
                msg = "Failed to parse response from service"
                raise ConnectionError(msg)

            # Convert API models to email_api models
            for api_email in response.parsed:
                yield self._convert_email(api_email)

        except RuntimeError:
            raise
        except Exception as e:
            msg = f"Failed to get messages from service: {e}"
            raise ConnectionError(msg) from e

    def _convert_email(self, api_email: ApiEmail) -> Email:
        """Convert API email model to email_api.Email.

        Args:
            api_email: Email from the auto-generated client

        Returns:
            Email object compatible with email_api
        """
        return Email(
            id=api_email.id,
            subject=api_email.subject,
            sender=EmailAddress(
                address=api_email.sender.address,
                name=api_email.sender.name,
            ),
            recipients=[
                EmailAddress(address=r.address, name=r.name)
                for r in api_email.recipients
            ],
            date_sent=self._parse_datetime(api_email.date_sent),
            date_received=self._parse_datetime(api_email.date_received),
            body=api_email.body,
        )

    def _parse_datetime(self, dt_str: str) -> datetime:
        """Parse datetime string from API.

        Args:
            dt_str: ISO format datetime string

        Returns:
            Parsed datetime object
        """
        return datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
