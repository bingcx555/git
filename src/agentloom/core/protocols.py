"""Core protocols.

The core package defines *what* components must provide, never *how* a
concrete provider implements it. Adapters (model clients, tool
implementations, storage backends) live outside the core and are loaded via
registries in later milestones.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, Protocol, runtime_checkable

from agentloom.core.messages import Message
from agentloom.core.plans import Plan


@runtime_checkable
class Tool(Protocol):
    """A callable capability an agent may invoke.

    Implementations expose a stable ``name`` and human/model-readable
    ``description``, and accept a JSON-like mapping of arguments.
    """

    name: str
    description: str

    async def invoke(self, arguments: Mapping[str, Any]) -> Any:
        """Run the tool with ``arguments`` and return its result."""
        ...


@runtime_checkable
class Memory(Protocol):
    """Short-term conversation memory for a single run/session.

    Implementations store an ordered list of :class:`Message` objects.
    ``load`` returns messages in insertion (chronological) order; ``append``
    adds one message; ``clear`` wipes the memory. Persistent or vector
    backends are later milestones — this protocol stays storage-agnostic.
    """

    async def load(self) -> Sequence[Message]:
        """Return all stored messages in chronological order."""
        ...

    async def append(self, message: Message) -> None:
        """Append one message to the memory."""
        ...

    async def clear(self) -> None:
        """Remove all stored messages."""
        ...


@runtime_checkable
class Planner(Protocol):
    """Turns a goal (and history) into an executable :class:`Plan`.

    Implementations may be rule-based or model-backed; the protocol only
    fixes the input/output contract.
    """

    async def plan(self, goal: str, history: Sequence[Message]) -> Plan:
        """Return a plan for ``goal`` given the conversation ``history``."""
        ...


@runtime_checkable
class Model(Protocol):
    """Chat-completion model client.

    Implementations map a message history (and optional system prompt) to
    one assistant reply. Provider-specific adapters live outside the core;
    the deterministic ``EchoModel`` ships in ``agentloom.models``.
    """

    name: str

    async def complete(
        self, messages: Sequence[Message], *, system: str | None = None
    ) -> Message:
        """Return the model's assistant reply for ``messages``."""
        ...


@runtime_checkable
class Agent(Protocol):
    """An agent that responds to user input, optionally using memory/tools.

    ``run`` takes the user text and returns the agent's reply message.
    Runners (see ``agentloom.runners``) wrap agents and emit event traces.
    """

    name: str

    async def run(self, user_input: str) -> Message:
        """Process ``user_input`` and return the reply message."""
        ...
