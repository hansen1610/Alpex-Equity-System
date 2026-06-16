"""Engine base contract.

Every PRD engine implements the :class:`Engine` protocol (name + healthcheck).
Engines do NOT import each other directly (PRD architecture rule) — pipeline
order lives only in an orchestrator (``workers/`` or ``engines/decision``), and
cross-engine dependencies go through typed contracts in ``schemas/``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True, slots=True)
class EngineHealth:
    status: str  # "ok" | "stub" | "degraded" | "error"
    detail: str = ""


@runtime_checkable
class Engine(Protocol):
    """Minimal structural contract shared by all engines."""

    name: str

    async def healthcheck(self) -> EngineHealth: ...


class StubEngine:
    """Mixin/base for engines that are scaffolded but not yet implemented.

    Subclass and set ``name``; ``healthcheck`` reports ``stub`` so dashboards and
    the decision orchestrator can see what is active vs. planned.
    """

    name: str = "stub"
    status: str = "stub"

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="stub", detail=f"{self.name} not implemented yet")
