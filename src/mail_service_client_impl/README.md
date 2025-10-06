# Mail Service Client Implementation

Thin wrapper that implements `email_api.Client` interface using the auto-generated service client.

## Overview

This package provides a service-based implementation of the `email_api.Client` interface. It wraps the auto-generated OpenAPI client to communicate with a remote mail service.

## Architecture

```
email_api.Client (interface)
    ↓
ServiceClient (thin wrapper)
    ↓
Auto-generated API Client (from openapi-python-client)
    ↓
HTTP/REST Mail Service
```

## Usage

```python
from mail_service_client_impl import ServiceClient

# Create client pointing to service
client = ServiceClient(
    base_url="http://localhost:8000",
    token="your-auth-token"
)

# Use like any email_api.Client
for email in client.get_messages(limit=10):
    print(f"{email.subject} from {email.sender}")
```

## With Service Client Adapter

```python
from mail_service_client_impl import ServiceClient
from service_client_adapter import get_inbox, search_by_sender

# Create service client
service_client = ServiceClient(
    base_url="http://localhost:8000",
    token="your-token"
)

# Use convenience functions
emails = get_inbox(client=service_client, limit=10)
results = search_by_sender("boss@company.com", client=service_client)
```

## Benefits

- Same interface as local `gmail_impl.GmailClient`
- Code doesn't care if it's local or remote
- Easy to switch between implementations
- Service location is just "geography"
