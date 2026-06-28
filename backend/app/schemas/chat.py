from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ChatInvokeRequest(BaseModel):
    message: str
    agent_id: str | None = None
    model: str | None = None


class ChatMessageResponse(BaseModel):
    id: UUID | None = None
    role: str
    content: str
    run_id: str | None = None
    created_at: datetime | None = None


class ChatHistoryResponse(BaseModel):
    messages: list[ChatMessageResponse]
