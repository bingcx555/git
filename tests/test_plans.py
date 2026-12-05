import uuid

import pytest
from pydantic import ValidationError

from agentloom import Plan, PlanStep


def test_plan_step_defaults() -> None:
    step = PlanStep(title="Do it")
    assert isinstance(step.step_id, uuid.UUID)
    assert step.description == ""
    assert step.depends_on == ()


def test_plan_rejects_blank_goal() -> None:
    with pytest.raises(ValidationError):
        Plan(goal="   ")


def test_plan_rejects_duplicate_step_ids() -> None:
    step_id = uuid.uuid4()
    with pytest.raises(ValidationError):
        Plan(
            goal="g",
            steps=(
                PlanStep(step_id=step_id, title="a"),
                PlanStep(step_id=step_id, title="b"),
            ),
        )


def test_plan_rejects_unknown_dependency() -> None:
    with pytest.raises(ValidationError):
        Plan(goal="g", steps=(PlanStep(title="a", depends_on=(uuid.uuid4(),)),))


def test_plan_rejects_forward_dependency() -> None:
    later = PlanStep(title="later")
    earlier = PlanStep(title="earlier", depends_on=(later.step_id,))
    with pytest.raises(ValidationError):
        Plan(goal="g", steps=(earlier, later))


def test_plan_accepts_chained_dependencies() -> None:
    first = PlanStep(title="first")
    second = PlanStep(title="second", depends_on=(first.step_id,))
    plan = Plan(goal="g", steps=(first, second))
    assert plan.steps[1].depends_on == (first.step_id,)
