"""The login and model keys of the person's Claude Code user settings, handed to agent calls via `--settings`.

See https://code.claude.com/docs/en/settings.md and https://code.claude.com/docs/en/amazon-bedrock.md.
"""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, Mapping

from ..jsonio import read_json, write_json_atomic

AUTH_KEYS = ("apiKeyHelper", "awsAuthRefresh", "awsCredentialExport", "gcpAuthRefresh", "env", "modelOverrides")

log = logging.getLogger("mitl.agents")


def user_settings_path() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "settings.json"


def auth_settings(settings: Mapping[str, Any]) -> Dict[str, Any]:
    return {key: settings[key] for key in AUTH_KEYS if key in settings}


def read_auth_settings(path: Path) -> Dict[str, Any]:
    try:
        settings = read_json(path, {})
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        log.warning("cannot read %s, agent calls use the default login: %s", path, exc)
        return {}
    if not isinstance(settings, dict):
        log.warning("%s is not a JSON object, agent calls use the default login", path)
        return {}
    return auth_settings(settings)


def write_auth_settings(source: Path, target: Path) -> Path:
    write_json_atomic(target, read_auth_settings(source))
    return target
