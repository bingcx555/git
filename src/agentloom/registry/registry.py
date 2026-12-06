"""Named component registries.

Components are registered under a stable name and looked up by the runner,
CLI, or user code. Registration is explicit (no import-time side effects):

- ``register(name, component)`` stores an existing instance;
- ``register_factory(name, factory)`` stores a zero-arg factory — ``create``
  invokes it for a fresh instance (including factory registrations), while
  instance registrations return the stored component.

Duplicate names raise :class:`ValueError` so wiring mistakes surface early.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Generic, TypeVar

from agentloom.core.protocols import Memory, Model, Planner, Tool

T = TypeVar("T")


class ComponentNotFound(KeyError):
    """Raised when a name is not present in a registry."""

    def __init__(self, kind: str, name: str, available: Iterable[str]) -> None:
        self.kind = kind
        self.name = name
        self.available = tuple(sorted(available))
        listing = ", ".join(self.available) if self.available else "<empty>"
        super().__init__(f"unknown {kind} {name!r}; available: {listing}")


class _BaseRegistry(Generic[T]):
    """Shared registry mechanics, parameterised by the component type."""

    kind: str

    def __init__(self) -> None:
        self._factories: dict[str, Callable[[], T]] = {}

    @staticmethod
    def _clean_name(name: str) -> str:
        clean = name.strip()
        if not clean:
            raise ValueError("component name must not be blank")
        return clean

    def _add(self, name: str, factory: Callable[[], T]) -> None:
        clean = self._clean_name(name)
        if clean in self._factories:
            raise ValueError(f"{self.kind} {clean!r} is already registered")
        self._factories[clean] = factory

    def register(self, name: str, component: T) -> T:
        """Register an existing instance; returns it for chaining."""
        self._add(name, lambda: component)
        return component

    def register_factory(self, name: str, factory: Callable[[], T]) -> None:
        """Register a zero-arg factory producing fresh instances."""
        self._add(name, factory)

    def registry(self, name: str) -> Callable[[type[T]], type[T]]:
        """Decorator: register a class under ``name`` (via factory)."""
        clean = self._clean_name(name)

        def decorator(cls: type[T]) -> type[T]:
            self.register_factory(clean, cls)
            return cls

        return decorator

    def names(self) -> tuple[str, ...]:
        """Return all registered names, sorted."""
        return tuple(sorted(self._factories))

    def get(self, name: str) -> T:
        """Return the component registered as ``name``."""
        return self._resolve(name)

    def create(self, name: str) -> T:
        """Return a component instance (fresh for factory registrations)."""
        return self._resolve(name)

    def _resolve(self, name: str) -> T:
        clean = self._clean_name(name)
        try:
            factory = self._factories[clean]
        except KeyError:
            raise ComponentNotFound(self.kind, clean, self._factories) from None
        return factory()


class ToolRegistry(_BaseRegistry[Tool]):
    kind = "tool"


class MemoryRegistry(_BaseRegistry[Memory]):
    kind = "memory"


class PlannerRegistry(_BaseRegistry[Planner]):
    kind = "planner"


class ModelRegistry(_BaseRegistry[Model]):
    kind = "model"

