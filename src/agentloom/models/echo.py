"""Deterministic echo model adapter.

Replies with the last user message, optionally prefixed. Useful for tests,
examples and CI without any network or API key. Real provider adapters
implement the same ``Model`` protocol.
"""

from __future__ import annotations

from collections.abc import Sequence

from agentloom.core.messages import Message, MessageRole


class EchoModel:
    """Model that echoes the last user message back as an assistant reply."""

    def __init__(self, name: str = "echo", prefix: str = "Echo: ") -> None:
        if not name.strip():
            raise ValueError("name must not be blank")
        self.name = name
        self._prefix = prefix

    @property
    def prefix(self) -> str:
        return self._prefix

    async def complete(
        self, messages: Sequence[Message], *, system: str | None = None
    ) -> Message:
        """Return an assistant reply echoing the last user message."""
        last_user: Message | None = None
        for message in reversed(messages):
            if message.role == MessageRole.USER:
                last_user = message
                break
        if last_user is None:
            raise ValueError("at least one user message is required")
        return Message(
            role=MessageRole.ASSISTANT,
            content=f"{self._prefix}{last_user.content}",
            name=self.name,
        )
