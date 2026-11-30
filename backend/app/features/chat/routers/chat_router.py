"""Chat endpoints."""

import uuid
from collections.abc import AsyncIterator

from fastapi import APIRouter, status
from fastapi.responses import StreamingResponse

from app.core.auth import CurrentUserDep
from app.features.chat.dependencies import ChatServiceDep
from app.features.chat.schemas import (
    CreateThreadRequest,
    MessageResponse,
    StreamChatRequest,
    ThreadResponse,
)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.get("/threads")
async def list_threads(
    user: CurrentUserDep, service: ChatServiceDep
) -> list[ThreadResponse]:
    threads = await service.list_threads(user)
    return [ThreadResponse.model_validate(thread) for thread in threads]


@router.post("/threads", status_code=status.HTTP_201_CREATED)
async def create_thread(
    body: CreateThreadRequest, user: CurrentUserDep, service: ChatServiceDep
) -> ThreadResponse:
    thread = await service.create_thread(user, body.title)
    return ThreadResponse.model_validate(thread)


@router.get("/threads/{thread_id}/messages")
async def list_messages(
    thread_id: uuid.UUID, user: CurrentUserDep, service: ChatServiceDep
) -> list[MessageResponse]:
    messages = await service.list_messages(user, thread_id)
    return [MessageResponse.model_validate(message) for message in messages]


@router.post("/stream")
async def stream_reply(
    body: StreamChatRequest, user: CurrentUserDep, service: ChatServiceDep
) -> StreamingResponse:
    # Check before streaming: once the first word is sent, the 200 status is
    # already on its way and can't become a 403.
    await service.get_own_thread(user, body.thread_id)
    return StreamingResponse(
        _as_events(service.stream_fake_reply(body.thread_id, body.message)),
        media_type="text/event-stream",
    )


def _as_events(pieces: AsyncIterator[str]) -> AsyncIterator[str]:
    """Wraps each piece as a Server-Sent Event: "data: <piece>" plus a blank line."""
    return (f"data: {piece}\n\n" async for piece in pieces)
