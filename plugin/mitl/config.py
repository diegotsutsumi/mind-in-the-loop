from __future__ import annotations

import copy
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

from . import paths
from .jsonio import read_json, write_json_atomic

DEFAULTS: Dict[str, Any] = {
    "auto_on": None,
    "template": "software-engineering",
    "shadow": False,
    "fast_path": True,
    "standing_resend_every": 3,
    "budgets_ms": {"prompt": 5000, "tool": 2000},
    "models": {
        "tracer": "haiku",
        "evaluator": "opus",
        "recommender": "sonnet",
        "recommender_fast": "haiku",
    },
    "model_timeout_s": {"tracer": 60, "evaluator": 180, "recommender": 60, "recommender_fast": 20},
    "effort": {"tracer": None, "evaluator": None, "recommender": None, "recommender_fast": None},
    "max_concurrent_model_calls": 3,
    "idle_exit_s": 600,
    "overrides": {},
}


def _merge(base: Mapping[str, Any], top: Mapping[str, Any]) -> Dict[str, Any]:
    merged = copy.deepcopy(dict(base))
    for key, value in top.items():
        if isinstance(value, Mapping) and isinstance(merged.get(key), Mapping):
            merged[key] = _merge(merged[key], value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged


def project_config_path(cwd: Optional[str]) -> Optional[Path]:
    if not cwd:
        return None
    for directory in (Path(cwd), *Path(cwd).parents):
        candidate = directory / ".mitl" / "config.json"
        if candidate.is_file():
            return candidate
    return None


def resolve(cwd: Optional[str] = None) -> Dict[str, Any]:
    """Defaults, then user config, then the nearest project config. Session commands apply on top."""
    resolved = _merge(DEFAULTS, read_json(paths.user_config(), {}) or {})
    project = project_config_path(cwd)
    if project:
        resolved = _merge(resolved, read_json(project, {}) or {})
    return resolved


def update_user(mutator) -> Dict[str, Any]:
    current = read_json(paths.user_config(), {}) or {}
    updated = mutator(copy.deepcopy(current))
    write_json_atomic(paths.user_config(), updated)
    return updated
