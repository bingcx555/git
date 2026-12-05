"""Local, in-process runner.

Executes an :class:`~agentloom.core.protocols.Agent` or an explicit
:class:`~agentloom.core.plans.Plan`, emitting a :class:`RunTrace` of
structured events. No network, no server: this is the reference runner the
optional FastAPI runner will mirror later.
"""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from agentloom.core.events import EventType, RunEvent
from agentloom.core.messages import Message
from agentloom.core.plans import Plan
from agentloom.core.protocols import Agent
from agentloom.core.traces import RunTrace


class LocalRunner:
    """Run an agent (or a plan) and return its reply plus event trace."""

    def __init__(self, agent: Agent) -> None:
        self._agent = agent

    async def run(self, user_input: str) -> tuple[Message, RunTrace]:
        """Run the wrapped agent once; events bracket the call."""
        run_id = uuid.uuid4()
        events: list[RunEvent] = [
            self._event(run_id, EventType.RUN_STARTED, {"input": user_input})
        ]
        try:
            reply = await self._agent.run(user_input)
        except Exception as exc:
            events.append(
                self._event(
                    run_id,
                    EventType.RUN_FAILED,
                    {"error": type(exc).__name__, "message": str(exc)},
                )
            )
            raise
        events.append(
            self._event(run_id, EventType.RUN_COMPLETED, {"reply": reply.content})
        )
        return reply, RunTrace(run_id=run_id, events=tuple(events))

    async def run_plan(self, plan: Plan) -> RunTrace:
        """Emit step lifecycle events for ``plan`` in dependency order."""
        run_id = uuid.uuid4()
        events: list[RunEvent] = [
            self._event(run_id, EventType.RUN_STARTED, {"goal": plan.goal})
        ]
        for step in plan.steps:
            events.append(
                self._event(
                    run_id,
                    EventType.STEP_STARTED,
                    {"step_id": str(step.step_id), "title": step.title},
                )
            )
            events.append(
                self._event(
                    run_id,
                    EventType.STEP_COMPLETED,
                    {"step_id": str(step.step_id), "title": step.title},
                )
            )
        events.append(
            self._event(run_id, EventType.RUN_COMPLETED, {"goal": plan.goal})
        )
        return RunTrace(run_id=run_id, events=tuple(events))

    @staticmethod
    def _event(
        run_id: uuid.UUID, event_type: EventType, payload: dict[str, object]
    ) -> RunEvent:
        # Payload values are all str by construction above; cast for mypy.
        clean: dict[str, object] = {}
        for key, value in payload.items():
            clean[key] = value if isinstance(value, str) else str(value)
        return RunEvent(run_id=run_id, type=event_type, payload=clean)


def trace_from_events(run_id: uuid.UUID, events: Sequence[RunEvent]) -> RunTrace:
    """Build a validated trace from a bare event sequence."""
    return RunTrace(run_id=run_id, events=tuple(events))
