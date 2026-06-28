import json
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.user import User
from app.schemas.chat import ChatHistoryResponse, ChatInvokeRequest, ChatMessageResponse
from app.schemas.conversation import (
    ConversationCreateRequest,
    ConversationResponse,
    ConversationUpdateRequest,
)
from app.services.chat import invoke_agent
from app.services.conversations import (
    build_history,
    create_conversation,
    list_conversations,
    update_conversation,
)

router = APIRouter()


def _get_user_conversation(db: Session, user_id, thread_id: str) -> Conversation:
    stmt = select(Conversation).where(
        Conversation.user_id == user_id, Conversation.thread_id == thread_id
    )
    conversation = db.scalar(stmt)
    if conversation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话不存在")
    return conversation


@router.get("", response_model=list[ConversationResponse])
def get_conversations(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[ConversationResponse]:
    rows = list_conversations(db, current_user.id)
    return [ConversationResponse.model_validate(row) for row in rows]


@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
def post_conversation(
    payload: ConversationCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ConversationResponse:
    conversation = create_conversation(db, current_user.id, payload)
    return ConversationResponse.model_validate(conversation)


@router.get("/{thread_id}/history", response_model=ChatHistoryResponse)
def get_history(
    thread_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ChatHistoryResponse:
    conversation = _get_user_conversation(db, current_user.id, thread_id)
    return build_history(db, conversation)


@router.patch("/{thread_id}", response_model=ConversationResponse)
def patch_conversation(
    thread_id: str,
    payload: ConversationUpdateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ConversationResponse:
    conversation = _get_user_conversation(db, current_user.id, thread_id)
    updated = update_conversation(db, conversation, payload)
    return ConversationResponse.model_validate(updated)


@router.delete("/{thread_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_conversation(
    thread_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    conversation = _get_user_conversation(db, current_user.id, thread_id)
    db.execute(delete(Message).where(Message.conversation_id == conversation.id))
    db.delete(conversation)
    db.commit()


@router.post("/{thread_id}/invoke", response_model=ChatMessageResponse)
def invoke_conversation(
    thread_id: str,
    payload: ChatInvokeRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ChatMessageResponse:
    conversation = _get_user_conversation(db, current_user.id, thread_id)
    reply = invoke_agent(
        payload,
        default_agent_id=conversation.agent_id,
        default_model=conversation.model,
    )
    conversation.updated_at = datetime.now(UTC)
    user_message = Message(conversation_id=conversation.id, role="user", content=payload.message)
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=reply.content,
        run_id=reply.run_id,
    )
    db.add(user_message)
    db.add(assistant_message)
    db.add(conversation)
    db.commit()
    db.refresh(assistant_message)

    return ChatMessageResponse(
        id=assistant_message.id,
        role=assistant_message.role,
        content=assistant_message.content,
        run_id=assistant_message.run_id,
        created_at=assistant_message.created_at,
    )


@router.post("/{thread_id}/stream")
def stream_conversation(
    thread_id: str,
    payload: ChatInvokeRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> StreamingResponse:
    conversation = _get_user_conversation(db, current_user.id, thread_id)
    reply = invoke_agent(
        payload,
        default_agent_id=conversation.agent_id,
        default_model=conversation.model,
    )
    conversation.updated_at = datetime.now(UTC)
    user_message = Message(conversation_id=conversation.id, role="user", content=payload.message)
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=reply.content,
        run_id=reply.run_id,
    )
    db.add(user_message)
    db.add(assistant_message)
    db.add(conversation)
    db.commit()

    def event_stream():
        yield f"data: {json.dumps({'type': 'message', 'content': assistant_message.content, 'run_id': assistant_message.run_id}, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
