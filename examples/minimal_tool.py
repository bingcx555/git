"""Minimal example: a Tool that echoes text, plus a run event.

Run with:  uv run python examples/minimal_tool.py
"""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from typing import Any

from agentloom import EventType, Message, MessageRole, RunEvent, Tool


class EchoTool:
    name = "echo"
    description = "Echo the text argument back to the caller."

    async def invoke(self, arguments: Mapping[str, Any]) -> Any:
        return {"echoed": arguments.get("text", "")}


async def main() -> None:
    tool: Tool = EchoTool()
    result = await tool.invoke({"text": "hello, loom"})
    print(result)

    message = Message(role=MessageRole.USER, content="hello, loom")
    print(message.model_dump(mode="json"))

    event = RunEvent(type=EventType.TOOL_CALL_COMPLETED, payload={"tool": tool.name})
    print(event.model_dump(mode="json"))


if __name__ == "__main__":
    asyncio.run(main())
