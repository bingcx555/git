"""Deterministic, dependency-free planner and agent implementations.

``SimplePlanner`` turns a goal into an ordered set of review/confirm
steps without any model call. ``SimpleAgent`` wraps it with optional
memory: it records the user turn, plans, and replies with the planned
step titles. Model-backed implementations arrive as adapters later.
"""

from __future__ import annotations

from collections.abc import Sequence

from agentloom.core.messages import Message, MessageRole
from agentloom.core.plans import Plan, PlanStep
from agentloom.core.protocols import Memory


class SimplePlanner:
    """Rule-based planner: understand -> act -> review."""

    async def plan(self, goal: str, history: Sequence[Message]) -> Plan:
        clean_goal = goal.strip()
        if not clean_goal:
            raise ValueError("goal must not be blank")
        steps: list[PlanStep] = []
        previous_id = None
        for title in ("Understand the goal", "Take action", "Review the result"):
            depends_on = (previous_id,) if previous_id is not None else ()
            step = PlanStep(title=title, description=clean_goal, depends_on=depends_on)
            steps.append(step)
            previous_id = step.step_id
        return Plan(goal=clean_goal, steps=tuple(steps))


class SimpleAgent:
    """Minimal agent: memory (optional) + planner -> assistant reply."""

    def __init__(
        self,
        name: str = "simple",
        planner: SimplePlanner | None = None,
        memory: Memory | None = None,
    ) -> None:
        if not name.strip():
            raise ValueError("name must not be blank")
        self.name = name
        self._planner = planner if planner is not None else SimplePlanner()
        self._memory = memory

    @property
    def planner(self) -> SimplePlanner:
        return self._planner

    @property
    def memory(self) -> Memory | None:
        return self._memory

    async def run(self, user_input: str) -> Message:
        clean_input = user_input.strip()
        if not clean_input:
            raise ValueError("user_input must not be blank")

        user_message = Message(role=MessageRole.USER, content=clean_input)
        history: Sequence[Message] = ()
        if self._memory is not None:
            await self._memory.append(user_message)
            history = await self._memory.load()

        plan = await self._planner.plan(clean_input, history)
        reply = " -> ".join(step.title for step in plan.steps)
        assistant_message = Message(
            role=MessageRole.ASSISTANT, content=reply, name=self.name
        )
        if self._memory is not None:
            await self._memory.append(assistant_message)
        return assistant_message
