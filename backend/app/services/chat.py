from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path

from app.schemas.chat import ChatInvokeRequest, ChatMessageResponse


def _ensure_agents_path() -> None:
    agents_src = Path(__file__).resolve().parents[3] / "agents" / "src"
    agents_src_str = str(agents_src)
    if agents_src.exists() and agents_src_str not in sys.path:
        sys.path.append(agents_src_str)


def invoke_agent(
    payload: ChatInvokeRequest,
    *,
    default_agent_id: str = "default-agent",
    default_model: str | None = None,
) -> ChatMessageResponse:
    _ensure_agents_path()
    from my_agent_service_toolkit_agents import invoke_simple_agent

    response = invoke_simple_agent(
        payload.message,
        agent_id=payload.agent_id or default_agent_id,
        model=payload.model or default_model,
    )
    return ChatMessageResponse(
        id=None,
        role="assistant",
        content=response.content,
        run_id=response.run_id,
        created_at=datetime.now(UTC),
    )
