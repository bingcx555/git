"""In-process memory backend.

Keeps messages in a plain list. Useful for tests, examples and
single-process runs; deterministic and dependency-free.
"""

from __future__ import annotations

import asyncio
from collections.abc import Sequence

from agentloom.core.messages import Message


class InMemoryMemory:
    """List-backed :class:`agentloom.core.protocols.Memory` implementation."""

    def __init__(self) -> None:
        self._messages: list[Message] = []
        self._lock = asyncio.Lock()

    async def load(self) -> Sequence[Message]:
        async with self._lock:
            return list(self._messages)

    async def append(self, message: Message) -> None:
        async with self._lock:
            self._messages.append(message)

    async def clear(self) -> None:
        async with self._lock:
            self._messages.clear()
