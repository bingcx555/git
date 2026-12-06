"""Minimal example: complete a chat turn with the deterministic EchoModel.

Run with:  uv run python examples/minimal_model.py
"""

from __future__ import annotations

import asyncio

from agentloom import Message, MessageRole
from agentloom.models import EchoModel


async def main() -> None:
    model = EchoModel()
    reply = await model.complete(
        [Message(role=MessageRole.USER, content="hello, loom")],
        system="You are a helpful assistant.",
    )
    print(reply.model_dump(mode="json"))


if __name__ == "__main__":
    asyncio.run(main())
