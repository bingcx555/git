"""Minimal example: SimpleAgent + SimplePlanner + InMemoryMemory.

Run with:  uv run python examples/minimal_agent.py
"""

from __future__ import annotations

import asyncio

from agentloom.agents import SimpleAgent
from agentloom.memory import InMemoryMemory


async def main() -> None:
    memory = InMemoryMemory()
    agent = SimpleAgent(memory=memory)
    reply = await agent.run("给灵织加一个记忆示例")
    print(reply.model_dump(mode="json"))
    print([m.content for m in await memory.load()])


if __name__ == "__main__":
    asyncio.run(main())
