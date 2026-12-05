"""Plans produced by planners and consumed by agents/runners.

A plan is an ordered list of steps. Steps may declare dependencies on
earlier steps; the runner (later milestone) is responsible for scheduling.
Models here are immutable value objects.
"""

from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PlanStep(BaseModel):
    """One step in a plan."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    step_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    title: str
    description: str = ""
    depends_on: tuple[uuid.UUID, ...] = ()

    @field_validator("title")
    @classmethod
    def _title_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("title must not be blank")
        return value


class Plan(BaseModel):
    """An ordered, acyclic list of steps toward a goal."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    goal: str
    steps: tuple[PlanStep, ...] = ()
    plan_id: uuid.UUID = Field(default_factory=uuid.uuid4)

    @field_validator("goal")
    @classmethod
    def _goal_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("goal must not be blank")
        return value

    @model_validator(mode="after")
    def _dependencies_must_be_valid(self) -> Plan:
        ids = [step.step_id for step in self.steps]
        if len(ids) != len(set(ids)):
            raise ValueError("step_id values must be unique")
        known = set(ids)
        seen: set[uuid.UUID] = set()
        for step in self.steps:
            for dep in step.depends_on:
                if dep not in known:
                    raise ValueError("depends_on references an unknown step_id")
                if dep not in seen:
                    raise ValueError("depends_on must reference an earlier step")
            seen.add(step.step_id)
        return self
