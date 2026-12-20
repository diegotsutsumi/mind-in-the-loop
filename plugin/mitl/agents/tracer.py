from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Sequence

from ..domain import Event
from ..spec import SpecPack, Template
from ..store import Trace
from .runner import DATA_NOTICE, AgentCall, block

GATE_CRITERIA = ("open_framing", "no_complete_procedure", "judgment_sensitive_quality")
LABELS = ("person", "ai", "ai_with_person_changes", "ai_accepted_with_reasons")

ALLOWED_RELABEL: Mapping[str, frozenset] = {
    "person": frozenset({"person", "ai"}),
    "ai": frozenset({"ai", "ai_with_person_changes", "ai_accepted_with_reasons"}),
}

SCHEMA: Dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["traces", "attribution"],
    "properties": {
        "traces": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["ref", "action", "kind_of_work", "phase", "gate", "event_ids", "why"],
                "properties": {
                    "ref": {"type": "string"},
                    "action": {"type": "string", "enum": ["open", "continue", "close", "drop"]},
                    "kind_of_work": {"type": ["string", "null"]},
                    "phase": {"type": ["string", "null"]},
                    "gate": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": ["suggested", "criteria"],
                        "properties": {
                            "suggested": {"type": "string", "enum": ["on", "off"]},
                            "criteria": {
                                "type": "array",
                                "items": {"type": "string", "enum": list(GATE_CRITERIA)},
                            },
                        },
                    },
                    "event_ids": {"type": "array", "items": {"type": "string"}},
                    "why": {"type": "string"},
                },
            },
        },
        "attribution": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["event", "label", "note"],
                "properties": {
                    "event": {"type": "string"},
                    "label": {"type": "string", "enum": list(LABELS)},
                    "note": {"type": "string"},
                },
            },
        },
    },
}


def source_label(event: Event) -> str:
    return "person" if event.actor == "person" else "ai"


def render_event(event: Event, limit: int = 1500) -> Dict[str, Any]:
    content = event.content if len(event.content) <= limit else event.content[:limit] + " [...]"
    return {"id": event.id, "source": event.actor, "kind": event.kind, "content": content}


def build_call(
    *,
    spec: SpecPack,
    template: Template,
    model: str,
    timeout_s: float,
    new_events: Sequence[Event],
    open_traces: Sequence[Trace],
    recent_by_trace: Mapping[str, Sequence[Event]],
    earlier_ids: Sequence[str] = (),
) -> AgentCall:
    kinds = [
        {"id": k["id"], "name": k["name"], "hints": k.get("match", []), "phases": sorted(k.get("phases", {})),
         "gate": k.get("gate")}
        for k in template.kinds
    ]
    system = spec.system(
        "tracer",
        spec.prompt("tracer"),
        block("GATE", spec["gate"]),
        block("OPERATIONS", spec["operations"]["operations"]),
    )
    prompt = "\n\n".join([
        DATA_NOTICE,
        block("TEMPLATE_KINDS_OF_WORK", {"template": template.ref, "kinds_of_work": kinds}),
        block("OPEN_TRACES", [
            {"id": t.id, "kind_of_work": t.kind_of_work, "phase": t.phase, "state": t.state,
             "recent_events": [render_event(e, 400) for e in recent_by_trace.get(t.id, [])]}
            for t in open_traces
        ]),
        block("EVENTS", [{**render_event(e), **({"earlier_unassigned": True} if e.id in earlier_ids else {})}
                         for e in new_events]),
    ])
    return AgentCall("tracer", model, system, prompt, SCHEMA, timeout_s)


def make_check(template: Template, new_events: Sequence[Event], open_traces: Sequence[Trace]):
    event_ids = {e.id for e in new_events}
    by_id = {e.id: e for e in new_events}
    trace_ids = {t.id for t in open_traces}
    kind_ids = {k["id"] for k in template.kinds}

    def check(output: Mapping[str, Any]) -> List[str]:
        problems: List[str] = []
        # One event may open more than one trace, but not two of the same kind of work.
        kinds_by_event: Dict[str, Dict[str, str]] = {}
        for item in output["traces"]:
            ref = item["ref"]
            if ref.startswith("new"):
                if item["action"] not in ("open", "drop"):
                    problems.append(f"{ref}: a new trace can only be opened or dropped")
            elif ref not in trace_ids:
                problems.append(f"{ref}: not an open trace id")
            kind = item["kind_of_work"]
            if kind is not None and kind not in kind_ids:
                problems.append(f"{ref}: unknown kind_of_work '{kind}'")
            for event_id in item["event_ids"]:
                if event_id not in event_ids:
                    problems.append(f"{ref}: event '{event_id}' is not a new event")
                elif kind is not None:
                    claimed = kinds_by_event.setdefault(event_id, {})
                    if claimed.get(kind) not in (None, ref):
                        problems.append(f"event '{event_id}' is in two traces of kind '{kind}'")
                    claimed[kind] = ref
        for span in output["attribution"]:
            event = by_id.get(span["event"])
            if event is None:
                problems.append(f"attribution names unknown event '{span['event']}'")
            elif span["label"] not in ALLOWED_RELABEL[source_label(event)]:
                problems.append(f"{span['event']}: cannot relabel {source_label(event)} text as '{span['label']}'")
        return problems

    return check


@dataclass(frozen=True)
class Span:
    event: str
    label: str
    note: str


def attribution(events: Sequence[Event], overrides: Sequence[Mapping[str, Any]]) -> List[Span]:
    """Code labels every event by source; the model only resolves the mixed cases it reported."""
    by_event = {o["event"]: o for o in overrides}
    spans = []
    for event in events:
        if event.actor == "tool":
            continue
        override = by_event.get(event.id)
        spans.append(Span(event.id, override["label"] if override else source_label(event), override["note"] if override else ""))
    return spans
