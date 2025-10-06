"""Service client adapter - convenience functions for email_api."""

from service_client_adapter.adapter import (
    get_inbox,
    search_by_sender,
    search_by_subject,
    search_emails,
)

__all__ = [
    "get_inbox",
    "search_by_sender",
    "search_by_subject",
    "search_emails",
]
