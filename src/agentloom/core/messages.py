"""Conversation messages.

Messages are the lingua franca between models, tools and runners. They are
intentionally provider-agnostic: adapters translate to and from concrete
model APIs.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MessageRole(StrEnum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Message(BaseModel):
    """One immutable conversation message."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    role: MessageRole
    content: str
    name: str | None = None
    message_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    timestamp: datetime = Field(default_factory=_utcnow)

    @field_validator("content")
    @classmethod
    def _content_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("content must not be blank")
        return value

    @field_validator("name")
    @classmethod
    def _name_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("name must not be blank")
        return value
