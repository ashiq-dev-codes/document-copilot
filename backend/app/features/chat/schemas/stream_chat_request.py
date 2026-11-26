"""The body of POST /chat/stream."""

import uuid

from pydantic import Field

from app.core.schemas import ApiSchema


class StreamChatRequest(ApiSchema):
    thread_id: uuid.UUID
    message: str = Field(min_length=1, max_length=4000)
