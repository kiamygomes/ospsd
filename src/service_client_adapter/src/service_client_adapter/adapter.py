"""Mail client adapter - convenience functions for the FastAPI service."""

from typing import Any

import httpx

from email_api import Email, EmailAddress


def _parse_email(data: dict[str, Any]) -> Email:
    """Parse email data from API response."""
    return Email(
        id=data["id"],
        subject=data["subject"],
        sender=EmailAddress(
            address=data["sender"]["address"],
            name=data["sender"].get("name"),
        ),
        recipients=[
            EmailAddress(address=r["address"], name=r.get("name"))
            for r in data["recipients"]
        ],
        date_sent=data["date_sent"],
        date_received=data["date_received"],
        body=data["body"],
    )


def get_inbox(base_url: str, limit: int = 10) -> list[Email]:
    """Get inbox messages from the service.

    Args:
        base_url: Base URL of the FastAPI service
        limit: Maximum number of messages to retrieve

    Returns:
        List of Email objects

    Raises:
        httpx.HTTPError: If the API request fails
    """
    with httpx.Client(base_url=base_url) as client:
        response = client.get("/api/messages", params={"limit": limit})
        response.raise_for_status()
        data = response.json()
        return [_parse_email(item) for item in data]


def search_by_sender(
    base_url: str,
    sender: str,
    limit: int | None = None,
) -> list[Email]:
    """Search for emails from a specific sender.

    Args:
        base_url: Base URL of the FastAPI service
        sender: Email address or name to search for
        limit: Maximum number of messages to search through

    Returns:
        List of matching Email objects
    """
    emails = get_inbox(base_url, limit=limit or 100)
    sender_lower = sender.lower()

    return [
        email
        for email in emails
        if sender_lower in email.sender.address.lower()
        or (email.sender.name and sender_lower in email.sender.name.lower())
    ]


def search_by_subject(
    base_url: str,
    subject: str,
    limit: int | None = None,
) -> list[Email]:
    """Search for emails with matching subject.

    Args:
        base_url: Base URL of the FastAPI service
        subject: Subject text to search for (case-insensitive)
        limit: Maximum number of messages to search through

    Returns:
        List of matching Email objects
    """
    emails = get_inbox(base_url, limit=limit or 100)
    subject_lower = subject.lower()

    return [email for email in emails if subject_lower in email.subject.lower()]


def search_emails(
    base_url: str,
    subject: str | None = None,
    sender: str | None = None,
    limit: int | None = None,
) -> list[Email]:
    """Search emails by subject and/or sender.

    Args:
        base_url: Base URL of the FastAPI service
        subject: Subject text to search for (optional)
        sender: Sender email or name to search for (optional)
        limit: Maximum number of messages to search through

    Returns:
        List of matching Email objects
    """
    if subject and sender:
        subject_results = search_by_subject(base_url, subject, limit=limit)
        sender_lower = sender.lower()
        return [
            email
            for email in subject_results
            if sender_lower in email.sender.address.lower()
            or (email.sender.name and sender_lower in email.sender.name.lower())
        ]
    if subject:
        return search_by_subject(base_url, subject, limit=limit)
    if sender:
        return search_by_sender(base_url, sender, limit=limit)
    return get_inbox(base_url, limit=limit or 10)
