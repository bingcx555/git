"""Core protocols.

The core package defines *what* components must provide, never *how* a
concrete provider implements it. Adapters (model clients, tool
implementations, storage backends) live outside the core and are loaded via
registries in later milestones.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Protocol, runtime_checkable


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
