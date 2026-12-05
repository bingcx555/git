import pytest

from agentloom import Agent, Message, MessageRole, Planner
from agentloom.agents import SimpleAgent, SimplePlanner
from agentloom.memory import InMemoryMemory


async def test_simple_planner_satisfies_protocol_and_chains_steps() -> None:
    planner: Planner = SimplePlanner()
    assert isinstance(planner, Planner)
    plan = await planner.plan("Ship the feature", [])
    assert plan.goal == "Ship the feature"
    assert [s.title for s in plan.steps] == [
        "Understand the goal",
        "Take action",
        "Review the result",
    ]
    assert plan.steps[0].depends_on == ()
    assert plan.steps[1].depends_on == (plan.steps[0].step_id,)
    assert plan.steps[2].depends_on == (plan.steps[1].step_id,)


async def test_simple_planner_rejects_blank_goal() -> None:
    with pytest.raises(ValueError):
        await SimplePlanner().plan("   ", [])


async def test_simple_agent_satisfies_protocol() -> None:
    agent: Agent = SimpleAgent()
    assert isinstance(agent, Agent)
    reply = await agent.run("Ship the feature")
    assert reply.role == MessageRole.ASSISTANT
    assert reply.name == "simple"
    assert "Take action" in reply.content


async def test_simple_agent_records_memory() -> None:
    memory = InMemoryMemory()
    agent = SimpleAgent(memory=memory)
    await agent.run("Ship the feature")
    history = await memory.load()
    assert [m.role for m in history] == [MessageRole.USER, MessageRole.ASSISTANT]
    assert history[0].content == "Ship the feature"


async def test_simple_agent_rejects_blank_inputs() -> None:
    with pytest.raises(ValueError):
        SimpleAgent(name=" ")
    with pytest.raises(ValueError):
        await SimpleAgent().run("   ")


async def test_planner_receives_memory_history() -> None:
    seen: list[Message] = []

    class RecordingPlanner(SimplePlanner):
        async def plan(self, goal: str, history):  # type: ignore[no-untyped-def]
            seen.extend(history)
            return await super().plan(goal, history)

    memory = InMemoryMemory()
    await memory.append(Message(role=MessageRole.USER, content="earlier"))
    agent = SimpleAgent(planner=RecordingPlanner(), memory=memory)
    await agent.run("next step")
    assert [m.content for m in seen] == ["earlier", "next step"]
