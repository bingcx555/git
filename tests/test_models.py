import pytest

from agentloom import Message, MessageRole, Model
from agentloom.models import EchoModel
from agentloom.registry import ModelRegistry


def _user(text: str) -> Message:
    return Message(role=MessageRole.USER, content=text)


def _assistant(text: str) -> Message:
    return Message(role=MessageRole.ASSISTANT, content=text)


async def test_echo_model_satisfies_protocol() -> None:
    model: Model = EchoModel()
    assert isinstance(model, Model)
    reply = await model.complete([_user("hello")])
    assert reply.role == MessageRole.ASSISTANT
    assert reply.name == "echo"
    assert reply.content == "Echo: hello"


async def test_echo_model_uses_last_user_message() -> None:
    model = EchoModel(prefix="")
    reply = await model.complete([_user("first"), _assistant("ok"), _user("second")])
    assert reply.content == "second"


async def test_echo_model_requires_user_message() -> None:
    with pytest.raises(ValueError):
        await EchoModel().complete([_assistant("only assistant")])


def test_echo_model_rejects_blank_name() -> None:
    with pytest.raises(ValueError):
        EchoModel(name="   ")


async def test_model_registry_roundtrip() -> None:
    registry = ModelRegistry()
    registry.register_factory("echo", EchoModel)
    model = registry.create("echo")
    reply = await model.complete([_user("ping")])
    assert reply.content == "Echo: ping"
    assert registry.names() == ("echo",)
