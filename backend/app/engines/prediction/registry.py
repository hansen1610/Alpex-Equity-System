"""Model registry (PRD §13). Maps model names to trained artifacts. Stub."""

from __future__ import annotations

from app.engines.prediction.service import ModelType


def list_registered_models() -> list[ModelType]:
    """Return registered model types. Empty until Phase 5 weights are loaded."""
    return []


def get_model(_name: ModelType):
    raise NotImplementedError("model loading lands in Phase 5")
