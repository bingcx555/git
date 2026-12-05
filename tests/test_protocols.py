from collections.abc import Mapping
from typing import Any

from agentloom import Tool


class EchoTool:
    """Minimal conforming Tool used by the protocol tests."""

    name = "echo"
    description = "Echo the text argument back."

    async def invoke(self, arguments: Mapping[str, Any]) -> Any:
        return arguments.get("text", "")


async def test_tool_protocol_isinstance() -> None:
    tool: Tool = EchoTool()
    assert isinstance(tool, Tool)
    assert await tool.invoke({"text": "hello"}) == "hello"
