import uuid

import pytest
from pydantic import ValidationError

from agentloom import EventType, RunEvent


def test_run_event_defaults() -> None:
    event = RunEvent(type=EventType.RUN_STARTED)
    assert isinstance(event.run_id, uuid.UUID)
    assert isinstance(event.event_id, uuid.UUID)
    assert event.run_id != event.event_id
    assert event.payload == {}
    assert event.timestamp.tzinfo is not None


def test_run_event_is_immutable() -> None:
    event = RunEvent(type=EventType.RUN_STARTED)
    with pytest.raises(ValidationError):
        event.type = EventType.RUN_COMPLETED


def test_run_event_rejects_non_json_payload() -> None:
    with pytest.raises(ValidationError):
        RunEvent(type=EventType.TOOL_CALL_STARTED, payload={"bad": object()})


def test_run_event_serializes_to_json() -> None:
    run_id = uuid.uuid4()
    event = RunEvent(
        run_id=run_id,
        type=EventType.TOOL_CALL_COMPLETED,
        payload={"tool": "echo", "ok": True},
    )
    data = event.model_dump(mode="json")
    assert data["run_id"] == str(run_id)
    assert data["type"] == "tool_call_completed"
    assert data["payload"] == {"tool": "echo", "ok": True}
