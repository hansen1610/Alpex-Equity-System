"""Model registry (PRD §13). Loads/saves trained artifacts under a models dir.

Default location is ``<repo>/models`` (gitignored). Tests can redirect it via
``set_models_dir`` so they never clobber real weights.
"""

from __future__ import annotations

import json
from pathlib import Path

import joblib

_DEFAULT = Path(__file__).resolve().parents[4] / "models"
_models_dir: Path = _DEFAULT


def models_dir() -> Path:
    return _models_dir


def set_models_dir(path: Path) -> None:
    """Test seam: redirect where weights are read/written."""
    global _models_dir
    _models_dir = path


def list_trained() -> list[str]:
    d = models_dir()
    if not d.exists():
        return []
    return sorted(p.stem for p in d.glob("*.joblib") if p.stem != "meta")


def load_model(name: str):
    return joblib.load(models_dir() / f"{name}.joblib")


def load_meta() -> dict | None:
    meta_path = models_dir() / "meta.json"
    if not meta_path.exists():
        return None
    return json.loads(meta_path.read_text(encoding="utf-8"))


def save_meta(meta: dict) -> None:
    d = models_dir()
    d.mkdir(parents=True, exist_ok=True)
    (d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
