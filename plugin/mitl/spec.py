from __future__ import annotations

import copy
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

from . import SPEC_VERSION, paths
from .jsonio import read_json

OPERATIONS = ("frame", "reason", "judge", "decide", "create", "monitor")
DIMENSIONS = ("structure", "language", "argument", "novelty")
DEMAND_LEVELS = ("partial", "adequate", "superhuman")


class SpecError(Exception):
    """A spec pack or template is missing or invalid; the message says what to fix."""


AGENTS = ("tracer", "evaluator", "recommender")


@dataclass(frozen=True)
class SpecPack:
    version: str
    files: Mapping[str, Any]
    briefs: Mapping[str, str]

    def __getitem__(self, name: str) -> Any:
        return self.files[name]

    @property
    def practice_ids(self) -> Tuple[str, ...]:
        return tuple(p["id"] for p in self.files["practices"]["practices"])

    def practice(self, practice_id: str) -> Optional[Mapping[str, Any]]:
        return next((p for p in self.files["practices"]["practices"] if p["id"] == practice_id), None)

    def prompt(self, agent: str) -> str:
        return (paths.spec_dir(self.version) / "prompts" / f"{agent}.md").read_text(encoding="utf-8")

    def system(self, agent: str, *parts: str) -> str:
        """An agent's system prompt: its brief of the Foundations, then its role core and spec slices."""
        preface = (
            "You are one of three Mind in the Loop agents. The brief below gives the part of the framework your role "
            "needs; your role, steps and the exact data you must use follow after it."
        )
        return "\n\n".join((preface, f"<BRIEF agent=\"{agent}\" spec=\"{self.version}\">\n{self.briefs[agent]}\n</BRIEF>", *parts))


@lru_cache(maxsize=4)
def load_spec(version: str = SPEC_VERSION) -> SpecPack:
    root = paths.spec_dir(version)
    manifest = read_json(root / "manifest.json")
    if not manifest:
        raise SpecError(f"Spec pack {version} not found at {root}; reinstall the plugin.")
    files = {name[: -len(".json")]: read_json(root / name) for name in manifest["files"]}
    briefs = {agent: _read_text(root / "briefs" / f"{agent}.md") for agent in AGENTS}
    missing = [name for name, data in files.items() if data is None] + [f"briefs/{a}.md" for a, b in briefs.items() if b is None]
    if missing:
        raise SpecError(f"Spec pack {version} is missing {', '.join(missing)}; reinstall the plugin.")
    return SpecPack(version=version, files=files, briefs={agent: str(brief) for agent, brief in briefs.items()})


def _read_text(path: Path) -> Optional[str]:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None


def is_cell(cell: str) -> bool:
    op, _, dim = cell.partition(".")
    return op in OPERATIONS and dim in DIMENSIONS and (dim != "novelty" or op == "create")


@dataclass(frozen=True)
class Template:
    id: str
    version: str
    data: Mapping[str, Any]
    anchors: Mapping[str, Mapping[str, str]]

    @property
    def ref(self) -> str:
        return f"{self.id}@{self.version}"

    @property
    def kinds(self) -> List[Mapping[str, Any]]:
        return list(self.data["kinds_of_work"])

    def kind(self, kind_id: Optional[str]) -> Optional[Mapping[str, Any]]:
        return next((k for k in self.kinds if k["id"] == kind_id), None)

    def demand(self, kind_id: Optional[str]) -> Dict[str, str]:
        kind = self.kind(kind_id)
        return dict(kind["demand"]) if kind else {}

    def floors(self, kind_id: Optional[str]) -> List[Mapping[str, Any]]:
        kind = self.kind(kind_id)
        if not kind:
            return []
        return [c for c in kind["quality_measure"]["criteria"] if c.get("procedural")]

    def human_role(self, kind_id: Optional[str]) -> str:
        kind = self.kind(kind_id)
        return str(kind.get("human_role", "engaged")) if kind else "engaged"


def template_dirs() -> List[Path]:
    return [paths.user_templates(), paths.BUNDLED_TEMPLATES]


def find_template_dir(template_id: str) -> Optional[Path]:
    for root in template_dirs():
        candidate = root / template_id
        if (candidate / "template.json").is_file():
            return candidate
    return None


def available_templates() -> List[str]:
    found = {
        child.name
        for root in template_dirs()
        if root.is_dir()
        for child in root.iterdir()
        if (child / "template.json").is_file()
    }
    return sorted(found)


def apply_overrides(data: Mapping[str, Any], overrides: Mapping[str, Any]) -> Dict[str, Any]:
    """Overlay the person's accepted proposals (human_role, engagement) onto a template's kinds of work."""
    merged = copy.deepcopy(dict(data))
    kind_overrides = overrides.get(merged["id"], {}) if overrides else {}
    merged["kinds_of_work"] = [
        {**kind, **{k: v for k, v in kind_overrides.get(kind["id"], {}).items() if k in ("human_role", "engagement")}}
        for kind in merged["kinds_of_work"]
    ]
    return merged


def load_template(template_id: str, overrides: Optional[Mapping[str, Any]] = None) -> Template:
    directory = find_template_dir(template_id)
    if directory is None:
        known = ", ".join(available_templates()) or "none"
        raise SpecError(f"Template '{template_id}' is not installed. Installed templates: {known}.")
    data = read_json(directory / "template.json")
    anchors = read_json(directory / "anchors.json", {}) or {}
    problems = validate_template(data, anchors)
    if problems:
        raise SpecError(f"Template '{template_id}' is invalid: " + "; ".join(problems))
    effective = apply_overrides(data, overrides or {})
    return Template(id=data["id"], version=data["version"], data=effective, anchors=anchors)


def validate_template(data: Mapping[str, Any], anchors: Mapping[str, Any], spec_version: str = SPEC_VERSION) -> List[str]:
    problems: List[str] = []
    for key in ("id", "version", "spec", "beneficiary", "kinds_of_work"):
        if key not in data:
            problems.append(f"missing '{key}'")
    if problems:
        return problems
    if not spec_version.startswith(str(data["spec"]) + "."):
        problems.append(f"written for spec {data['spec']}, installed spec pack is {spec_version}")
    seen = set()
    for kind in data["kinds_of_work"]:
        kid = kind.get("id", "?")
        if kid in seen:
            problems.append(f"duplicate kind of work '{kid}'")
        seen.add(kid)
        for key in ("name", "deliverable", "quality_measure", "demand", "gate", "engagement"):
            if key not in kind:
                problems.append(f"{kid}: missing '{key}'")
        demand = kind.get("demand", {})
        for cell, level in demand.items():
            if not is_cell(cell):
                problems.append(f"{kid}: '{cell}' is not an operation.dimension cell")
            if level not in DEMAND_LEVELS:
                problems.append(f"{kid}: demand level '{level}' for {cell} is not one of {DEMAND_LEVELS}")
            if level != "partial" and level not in anchors.get(cell, {}):
                problems.append(f"{kid}: no '{level}' anchor for demanded cell {cell}")
        mapped = set()
        for criterion in kind.get("quality_measure", {}).get("criteria", []):
            maps_to = criterion.get("maps_to", [])
            if not maps_to and not criterion.get("procedural"):
                problems.append(f"{kid}: criterion '{criterion.get('id')}' maps to no cell and is not procedural")
            mapped.update(maps_to)
        unmapped = sorted(set(demand) - mapped)
        if unmapped:
            problems.append(f"{kid}: demanded cells {unmapped} come from no criterion")
        if kind.get("engagement") not in ("light", "standard", "strong"):
            problems.append(f"{kid}: engagement must be light, standard or strong")
    return problems
