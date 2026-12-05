"""Structured run events.

Every run in AgentLoom should be observable: runners emit
:class:`RunEvent` records that can be serialised to JSON, stored, and
replayed. Events are immutable value objects.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class EventType(StrEnum):
    """Lifecycle events emitted during a run."""

    RUN_STARTED = "run_started"
    RUN_COMPLETED = "run_completed"
    RUN_FAILED = "run_failed"
    STEP_STARTED = "step_started"
    STEP_COMPLETED = "step_completed"
    TOOL_CALL_STARTED = "tool_call_started"
    TOOL_CALL_COMPLETED = "tool_call_completed"
    TOOL_CALL_FAILED = "tool_call_failed"


def _utcnow() -> datetime:
    return datetime.now(UTC)


def _is_json_value(value: Any) -> bool:
    if value is None or isinstance(value, (bool, int, float, str)):
        return True
    if isinstance(value, list):
        return all(_is_json_value(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _is_json_value(item) for key, item in value.items())
    return False


class RunEvent(BaseModel):
    """One immutable, structured event in a run's trace."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    run_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    event_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    type: EventType
    timestamp: datetime = Field(default_factory=_utcnow)
    payload: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _payload_must_be_json_like(self) -> RunEvent:
        if not _is_json_value(self.payload):
            raise ValueError("payload must contain only JSON-compatible values")
        return self
