"""Mail Client Service FastAPI application."""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Query, status
from fastapi.responses import JSONResponse

from email_api import get_client

app = FastAPI(title="Mail Client Service", version="0.1.0")


@app.get("/api/messages", response_class=JSONResponse)
def list_messages(
    limit: Annotated[int | None, Query(ge=1, le=500)] = None,
) -> JSONResponse:
    """Fetches a list of message summaries."""
    try:
        client = get_client()
        messages = list(client.get_messages(limit=limit))
        # Convert Email objects to dicts
        return JSONResponse(
            content=[
                {
                    "id": m.id,
                    "subject": m.subject,
                    "sender": {
                        "address": m.sender.address,
                        "name": m.sender.name,
                    },
                    "recipients": [
                        {"address": r.address, "name": r.name} for r in m.recipients
                    ],
                    "date_sent": m.date_sent.isoformat(),
                    "date_received": m.date_received.isoformat(),
                    "body": m.body,
                }
                for m in messages
            ],
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e


@app.get("/api/messages/{message_id}", response_class=JSONResponse)
def get_message(
    message_id: Annotated[str, Path(description="Message ID")],
) -> JSONResponse:
    """Fetches the full detail of a single message."""
    try:
        client = get_client()

        # Search through messages to find the one with matching ID
        for m in client.get_messages(limit=None):
            if m.id == message_id:
                return JSONResponse(
                    content={
                        "id": m.id,
                        "subject": m.subject,
                        "sender": {
                            "address": m.sender.address,
                            "name": m.sender.name,
                        },
                        "recipients": [
                            {"address": r.address, "name": r.name} for r in m.recipients
                        ],
                        "date_sent": m.date_sent.isoformat(),
                        "date_received": m.date_received.isoformat(),
                        "body": m.body,
                    },
                )

        msg = f"Message with ID {message_id} not found."
        raise FileNotFoundError(msg)
    except FileNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e


@app.post(
    "/api/messages/{message_id}/mark-as-read",
    status_code=status.HTTP_204_NO_CONTENT,
)
def mark_as_read(message_id: Annotated[str, Path(description="Message ID")]) -> None:
    """Marks a message as read."""
    try:
        client = get_client()
        if not hasattr(client, "mark_as_read"):
            msg = "mark_as_read not available on client"
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail=msg,
            )
        client.mark_as_read(message_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e


@app.delete("/api/messages/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_message(message_id: Annotated[str, Path(description="Message ID")]) -> None:
    """Deletes a message."""
    try:
        client = get_client()
        if not hasattr(client, "delete_message"):
            msg = "delete_message not available on client"
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail=msg,
            )
        client.delete_message(message_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e
