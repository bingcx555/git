from collections.abc import Mapping
from typing import Any

import pytest

from agentloom.agents import SimplePlanner
from agentloom.memory import InMemoryMemory
from agentloom.registry import MemoryRegistry, PlannerRegistry, ToolRegistry
from agentloom.registry.registry import ComponentNotFound


class EchoTool:
    name = "echo"
    description = "Echo text."

    async def invoke(self, arguments: Mapping[str, Any]) -> Any:
        return arguments.get("text", "")


def test_tool_registry_register_get_names() -> None:
    registry = ToolRegistry()
    tool = EchoTool()
    assert registry.register("echo", tool) is tool
    assert registry.get("echo") is tool
    assert registry.names() == ("echo",)


def test_registry_rejects_duplicates_and_blank_names() -> None:
    registry = ToolRegistry()
    registry.register("echo", EchoTool())
    with pytest.raises(ValueError):
        registry.register("echo", EchoTool())
    with pytest.raises(ValueError):
        registry.register("  ", EchoTool())


def test_registry_missing_name_lists_available() -> None:
    registry = PlannerRegistry()
    registry.register("simple", SimplePlanner())
    with pytest.raises(ComponentNotFound) as excinfo:
        registry.get("missing")
    assert excinfo.value.kind == "planner"
    assert excinfo.value.name == "missing"
    assert excinfo.value.available == ("simple",)


def test_memory_registry_factory_creates_fresh_instances() -> None:
    registry = MemoryRegistry()
    registry.register_factory("local", InMemoryMemory)
    first = registry.create("local")
    second = registry.create("local")
    assert first is not second
    assert registry.names() == ("local",)


def test_registry_decorator_registers_class() -> None:
    registry = PlannerRegistry()

    @registry.registry("deco")
    class DecoPlanner(SimplePlanner):
        pass

    assert registry.names() == ("deco",)
    assert isinstance(registry.get("deco"), DecoPlanner)
