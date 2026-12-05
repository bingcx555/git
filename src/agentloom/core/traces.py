"""Run traces: the ordered record of a single run's events."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict, model_validator

from agentloom.core.events import RunEvent


class RunTrace(BaseModel):
    """All events emitted by one run, in emission order."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    run_id: uuid.UUID
    events: tuple[RunEvent, ...] = ()

    @model_validator(mode="after")
    def _events_must_belong_to_run(self) -> RunTrace:
        for event in self.events:
            if event.run_id != self.run_id:
                raise ValueError("every event must share the trace run_id")
        return self

    def event_types(self) -> tuple[str, ...]:
        """Return the event type values in order (handy for assertions)."""
        return tuple(event.type.value for event in self.events)

    def to_json_lines(self) -> str:
        """Serialise the trace as JSON Lines (one event per line)."""
        return "\n".join(event.model_dump_json() for event in self.events)


def events_to_json_lines(events: Sequence[RunEvent]) -> str:
    """Serialise a bare event sequence as JSON Lines."""
    return "\n".join(event.model_dump_json() for event in events)
