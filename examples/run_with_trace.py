"""Example: run an agent through LocalRunner and print its event trace.

Run with:  uv run python examples/run_with_trace.py
"""

from __future__ import annotations

import asyncio

from agentloom.agents import SimpleAgent
from agentloom.memory import InMemoryMemory
from agentloom.runners import LocalRunner


async def main() -> None:
    runner = LocalRunner(SimpleAgent(memory=InMemoryMemory()))
    reply, trace = await runner.run("给灵织加一个可观测运行器")
    print(reply.model_dump(mode="json"))
    print(trace.to_json_lines())


if __name__ == "__main__":
    asyncio.run(main())
