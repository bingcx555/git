import asyncio

from agentloom import Message, MessageRole
from agentloom.core.protocols import Memory
from agentloom.memory import InMemoryMemory


def _msg(text: str) -> Message:
    return Message(role=MessageRole.USER, content=text)


async def test_in_memory_satisfies_protocol() -> None:
    memory: Memory = InMemoryMemory()
    assert isinstance(memory, Memory)


async def test_append_and_load_preserves_order() -> None:
    memory = InMemoryMemory()
    await memory.append(_msg("first"))
    await memory.append(_msg("second"))
    loaded = await memory.load()
    assert [m.content for m in loaded] == ["first", "second"]


async def test_load_returns_copy() -> None:
    memory = InMemoryMemory()
    await memory.append(_msg("one"))
    loaded = await memory.load()
    loaded_list = list(loaded)
    loaded_list.append(_msg("mutated"))
    assert len(await memory.load()) == 1


async def test_clear_empties_memory() -> None:
    memory = InMemoryMemory()
    await memory.append(_msg("one"))
    await memory.clear()
    assert await memory.load() == []


async def test_concurrent_appends_are_all_stored() -> None:
    memory = InMemoryMemory()
    await asyncio.gather(*(memory.append(_msg(f"m{i}")) for i in range(20)))
    assert len(await memory.load()) == 20
