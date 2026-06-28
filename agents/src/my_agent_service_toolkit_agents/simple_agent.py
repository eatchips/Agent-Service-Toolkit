from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4


@dataclass(slots=True)
class AgentResponse:
    content: str
    run_id: str = field(default_factory=lambda: str(uuid4()))
    agent_id: str = "default-agent"
    model: str | None = None


def invoke_simple_agent(
    message: str,
    *,
    agent_id: str = "default-agent",
    model: str | None = None,
) -> AgentResponse:
    """Return a deterministic placeholder response for the first scaffold stage."""
    normalized = message.strip() or "你好"
    content = (
        f"Agent `{agent_id}` 已收到你的消息：{normalized}。"
        " 当前还是第一阶段骨架实现，所以这里先返回可验证的占位响应。"
        " 下一步会在这个模块里继续接入真实模型调用、工具链和多 Agent 编排。"
    )
    return AgentResponse(content=content, agent_id=agent_id, model=model)
