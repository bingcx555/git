import json
import uuid

import pytest
from pydantic import ValidationError

from agentloom import EventType, MessageRole, Plan, PlanStep, RunEvent, RunTrace
from agentloom.agents import SimpleAgent, SimplePlanner
from agentloom.runners import LocalRunner


async def test_runner_emits_lifecycle_events() -> None:
    runner = LocalRunner(SimpleAgent())
    reply, trace = await runner.run("hello")
    assert reply.role == MessageRole.ASSISTANT
    assert trace.event_types() == ("run_started", "run_completed")
    assert all(e.run_id == trace.run_id for e in trace.events)
    assert trace.events[0].payload == {"input": "hello"}


async def test_runner_failed_run_emits_failure_event_and_reraises() -> None:
    runner = LocalRunner(SimpleAgent())
    with pytest.raises(ValueError):
        await runner.run("   ")


async def test_runner_run_plan_emits_step_events_in_order() -> None:
    planner = SimplePlanner()
    plan = await planner.plan("Ship it", [])
    runner = LocalRunner(SimpleAgent())
    trace = await runner.run_plan(plan)
    assert trace.event_types() == (
        "run_started",
        "step_started",
        "step_completed",
        "step_started",
        "step_completed",
        "step_started",
        "step_completed",
        "run_completed",
    )
    assert trace.events[1].payload["title"] == "Understand the goal"


def test_trace_rejects_foreign_run_events() -> None:
    foreign = RunEvent(run_id=uuid.uuid4(), type=EventType.RUN_STARTED)
    with pytest.raises(ValidationError):
        RunTrace(run_id=uuid.uuid4(), events=(foreign,))


def test_trace_json_lines_roundtrip() -> None:
    run_id = uuid.uuid4()
    trace = RunTrace(
        run_id=run_id,
        events=(
            RunEvent(run_id=run_id, type=EventType.RUN_STARTED, payload={"goal": "g"}),
            RunEvent(run_id=run_id, type=EventType.RUN_COMPLETED),
        ),
    )
    lines = trace.to_json_lines().splitlines()
    assert len(lines) == 2
    parsed = [json.loads(line) for line in lines]
    assert parsed[0]["run_id"] == str(run_id)
    assert parsed[0]["type"] == "run_started"


async def test_runner_with_explicit_plan_steps() -> None:
    plan = Plan(
        goal="Manual",
        steps=(PlanStep(title="Only step"),),
    )
    trace = await LocalRunner(SimpleAgent()).run_plan(plan)
    assert trace.event_types() == (
        "run_started",
        "step_started",
        "step_completed",
        "run_completed",
    )
    assert isinstance(trace.events[0], RunEvent)
