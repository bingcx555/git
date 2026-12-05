import uuid

import pytest
from pydantic import ValidationError

from agentloom import Message, MessageRole


def test_message_creation() -> None:
    message = Message(role=MessageRole.USER, content="hello")
    assert message.role == "user"
    assert message.content == "hello"
    assert message.name is None
    assert isinstance(message.message_id, uuid.UUID)


def test_message_rejects_blank_content() -> None:
    with pytest.raises(ValidationError):
        Message(role=MessageRole.USER, content="   ")


def test_message_rejects_blank_name() -> None:
    with pytest.raises(ValidationError):
        Message(role=MessageRole.TOOL, content="result", name=" ")


def test_message_is_immutable() -> None:
    message = Message(role=MessageRole.ASSISTANT, content="done")
    with pytest.raises(ValidationError):
        message.content = "changed"
