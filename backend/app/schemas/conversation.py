from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ConversationCreateRequest(BaseModel):
    title: str = "新对话"
    agent_id: str = "default-agent"
    model: str | None = None


class ConversationUpdateRequest(BaseModel):
    title: str


class ConversationResponse(BaseModel):
    id: UUID
    user_id: UUID
    thread_id: str
    title: str
    agent_id: str
    model: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
