import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.chat import ChatHistoryResponse, ChatMessageResponse
from app.schemas.conversation import ConversationCreateRequest, ConversationUpdateRequest


def list_conversations(db: Session, user_id: uuid.UUID) -> list[Conversation]:
    stmt = (
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
    )
    return list(db.scalars(stmt).all())


def create_conversation(
    db: Session, user_id: uuid.UUID, payload: ConversationCreateRequest
) -> Conversation:
    conversation = Conversation(
        user_id=user_id,
        thread_id=str(uuid.uuid4()),
        title=payload.title,
        agent_id=payload.agent_id,
        model=payload.model,
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def update_conversation(
    db: Session, conversation: Conversation, payload: ConversationUpdateRequest
) -> Conversation:
    conversation.title = payload.title
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def build_history(db: Session, conversation: Conversation) -> ChatHistoryResponse:
    stmt = (
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc())
    )
    rows = list(db.scalars(stmt).all())
    return ChatHistoryResponse(
        messages=[
            ChatMessageResponse(
                id=row.id,
                role=row.role,
                content=row.content,
                run_id=row.run_id,
                created_at=row.created_at,
            )
            for row in rows
        ]
    )
