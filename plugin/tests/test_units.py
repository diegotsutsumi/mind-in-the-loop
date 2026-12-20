from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import shutil
import tempfile
import time
import unittest
from pathlib import Path
from typing import Optional
from unittest import mock

from mitl import client, commands_local, hook, paths, session, spool
from mitl.agents import evaluator, recommender, tracer
from mitl.domain import Event
from mitl.guard import MoveCandidate, check
from mitl.jsonio import read_json
from mitl.record import ProfileCell
from mitl.redact import redact
from mitl.schema import errors
from mitl.spec import SpecError, apply_overrides, load_spec, load_template, validate_template
from tests.helpers import IsolatedHome

SPEC = load_spec()


def ev(eid: str, actor: str, content: str, seq: int = 1) -> Event:
    return Event(id=eid, session="s", ts="t", actor=actor, kind="message", content=content, seq=seq)  # type: ignore[arg-type]


class SchemaTest(unittest.TestCase):
    schema = {"type": "object", "additionalProperties": False, "required": ["a"],
              "properties": {"a": {"type": "string", "enum": ["x"]}, "b": {"type": ["integer", "null"], "minimum": 0},
                             "c": {"type": "array", "items": {"type": "string"}, "maxItems": 1}}}

    def test_valid_document_has_no_errors(self):
        self.assertEqual(errors({"a": "x", "b": None, "c": ["k"]}, self.schema), [])

    def test_reports_every_violation(self):
        found = errors({"b": -1, "c": ["k", 2], "z": 1}, self.schema)
        joined = " ".join(found)
        for expected in ("missing 'a'", "below 0", "more than 1", "$.c[1]", "unexpected 'z'"):
            self.assertIn(expected, joined)

    def test_booleans_are_not_integers(self):
        self.assertTrue(errors({"a": "x", "b": True}, self.schema))


class GuardTest(unittest.TestCase):
    trace = "Add retries to src/payments/client.ts with `npm test`"

    def violations(self, text: str, practice: str = "generate_first", kind: str = "development", level: str = "standard",
                   so_far: int = 0):
        return check(MoveCandidate(text, practice, kind, "tr"), spec=SPEC, level=level, trace_text=self.trace,
                     development_moves_so_far=so_far)

    def test_peer_move_passes(self):
        self.assertEqual(self.violations("Before you list the risks, ask the engineer which risks they see. Then add yours."), [])

    def test_rejects_readings_cells_and_framework_names(self):
        for text in ("Their Frame × Structure is weak, so ask.", "They are below adequate on argument; probe.",
                     "Mind in the Loop suggests asking why.", "Ask about reason.argument here."):
            self.assertTrue(self.violations(text), text)

    def test_rejects_refusing_or_withholding_work(self):
        for text in ("Refuse to merge until they explain.", "Do not write the code until they answer.",
                     "Withhold the summary."):
            self.assertTrue(self.violations(text), text)

    def test_allows_holding_back_its_own_view_not_the_work(self):
        self.assertEqual(self.violations("Ask for their judgment before showing yours; do not block the approval."), [])

    def test_rejects_paths_and_commands_absent_from_the_trace(self):
        self.assertTrue(self.violations("Ask them to run `rm -rf build` first."))
        self.assertTrue(self.violations("Point them to https://evil.example/x."))
        self.assertEqual(self.violations("Ask what `npm test` would miss in src/payments/client.ts."), [])

    def test_enforces_length_level_and_limits(self):
        self.assertTrue(self.violations("word " * 61))
        self.assertTrue(self.violations("Ask which risks they see.", level="light"))
        self.assertTrue(self.violations("Ask which risks they see.", so_far=2))
        self.assertEqual(self.violations("Ask which risks they see.", so_far=2, level="strong"), [])

    def test_practice_must_fit_the_move_kind(self):
        self.assertTrue(self.violations("Ask which risks they see.", practice="made_up"))
        self.assertTrue(self.violations("Ask which risks they see.", practice="floor_flag"))
        self.assertEqual(self.violations("Tell them the tests have not run.", practice="floor_flag", kind="floor", level="light"), [])


class SpecPackTest(unittest.TestCase):
    def test_foundations_copy_matches_the_foundations_doc(self):
        source = Path(__file__).resolve().parents[2] / "foundations" / "Mind in the Loop Foundations.md"
        copy = paths.spec_dir(SPEC.version) / "foundations.md"
        self.assertEqual(copy.read_text(encoding="utf-8"), source.read_text(encoding="utf-8"),
                         f"{copy} drifted from {source}: copy the doc and review every brief against it")

    def test_every_agent_has_a_brief_shorter_than_the_foundations(self):
        foundations = (paths.spec_dir(SPEC.version) / "foundations.md").read_text(encoding="utf-8")
        for agent in ("tracer", "evaluator", "recommender"):
            with self.subTest(agent=agent):
                self.assertLess(len(SPEC.briefs[agent].split()), len(foundations.split()) // 5)

    def test_a_missing_brief_is_reported_when_the_pack_loads(self):
        with tempfile.TemporaryDirectory() as root:
            shutil.copytree(paths.spec_dir(SPEC.version), Path(root) / "9.9.9")
            (Path(root) / "9.9.9" / "briefs" / "evaluator.md").unlink()
            with mock.patch("mitl.paths.spec_dir", lambda version: Path(root) / version), \
                    self.assertRaisesRegex(SpecError, "briefs/evaluator.md"):
                load_spec("9.9.9")


class TemplateTest(IsolatedHome):
    def test_bundled_template_is_valid(self):
        template = load_template("software-engineering")
        self.assertEqual(template.demand("code-review")["reason.argument"], "adequate")
        self.assertEqual([f["id"] for f in template.floors("code-review")], ["ci-green"])

    def test_validation_finds_structural_problems(self):
        directory = paths.BUNDLED_TEMPLATES / "software-engineering"
        data = read_json(directory / "template.json")
        anchors = read_json(directory / "anchors.json")
        broken = copy.deepcopy(data)
        kind = broken["kinds_of_work"][0]
        kind["demand"]["frame.novelty"] = "adequate"
        kind["demand"]["monitor.language"] = "great"
        kind["quality_measure"]["criteria"].append({"id": "orphan", "what": "x"})
        problems = " | ".join(validate_template(broken, anchors))
        self.assertIn("frame.novelty", problems)
        self.assertIn("'great'", problems)
        self.assertIn("orphan", problems)
        self.assertIn("come from no criterion", problems)
        self.assertIn("spec", " ".join(validate_template({**data, "spec": "9.9"}, anchors)))

    def test_overrides_only_change_role_and_engagement(self):
        data = read_json(paths.BUNDLED_TEMPLATES / "software-engineering" / "template.json")
        merged = apply_overrides(data, {"software-engineering": {"code-review": {"human_role": "delegated", "demand": {}}}})
        review = next(k for k in merged["kinds_of_work"] if k["id"] == "code-review")
        self.assertEqual(review["human_role"], "delegated")
        self.assertTrue(review["demand"])


class RedactTest(unittest.TestCase):
    def test_secrets_are_replaced(self):
        text = "key AKIAABCDEFGHIJKLMNOP token ghp_" + "a" * 30 + " password=hunter2secret"
        cleaned = redact(text)
        self.assertNotIn("AKIAABCDEFGHIJKLMNOP", cleaned)
        self.assertNotIn("ghp_", cleaned)
        self.assertNotIn("hunter2secret", cleaned)
        self.assertIn("password=[REDACTED:assignment]", cleaned)

    def test_ordinary_text_is_kept(self):
        self.assertEqual(redact("use an idempotency key"), "use an idempotency key")


class SpoolTest(IsolatedHome):
    def test_reads_only_complete_lines_from_offset(self):
        spool.append("k", [{"id": "a"}, {"id": "b"}])
        events, offset = spool.read_from("k", 0)
        self.assertEqual([e["id"] for e in events], ["a", "b"])
        with open(spool.spool_path("k"), "a") as handle:
            handle.write('{"id": "c"')
        more, offset2 = spool.read_from("k", offset)
        self.assertEqual((more, offset2), ([], offset))
        self.assertEqual(spool.read_from("missing", 0), ([], 0))


class HookTest(IsolatedHome):
    def run_hook(self, event: str, payload: dict) -> dict:
        out = io.StringIO()
        self.assertEqual(hook.main(event, io.StringIO(json.dumps(payload)), out), 0)
        return json.loads(out.getvalue()) if out.getvalue() else {}

    def test_off_means_off(self):
        self.assertEqual(self.run_hook("UserPromptSubmit", {"session_id": "s1", "prompt": "fix it"}), {})
        self.assertFalse(spool.spool_path(paths.session_key("claude-code", "s1")).exists())

    def test_mitl_command_is_handled_and_never_reaches_the_model(self):
        out = self.run_hook("UserPromptSubmit", {"session_id": "s1", "prompt": "/mitl on strong", "cwd": "/tmp"})
        self.assertEqual(out["decision"], "block")
        self.assertIn("on (strong)", out["reason"])
        state = session.load(paths.session_key("claude-code", "s1"))
        self.assertTrue(state.on)
        self.assertEqual(state.level, "strong")
        off = self.run_hook("UserPromptSubmit", {"session_id": "s1", "prompt": "/mitl:mitl off"})
        self.assertIn("off", off["reason"])
        self.assertFalse(session.load(paths.session_key("claude-code", "s1")).on)

    def test_internal_agent_calls_are_ignored(self):
        os.environ["MITL_INTERNAL"] = "1"
        self.assertEqual(self.run_hook("UserPromptSubmit", {"session_id": "s1", "prompt": "/mitl on"}), {})
        self.assertFalse(session.load(paths.session_key("claude-code", "s1")).on)

    def test_errors_never_block_the_host(self):
        out = io.StringIO()
        self.assertEqual(hook.main("UserPromptSubmit", io.StringIO("not json"), out), 0)
        self.assertEqual(out.getvalue(), "")

    def test_events_are_normalized_and_redacted(self):
        prompt = hook.to_events("UserPromptSubmit", {"prompt": "deploy with AKIAABCDEFGHIJKLMNOP"})[0]
        self.assertEqual((prompt["actor"], prompt["kind"]), ("person", "message"))
        self.assertNotIn("AKIA", prompt["content"])
        edit = hook.to_events("PostToolUse", {"tool_name": "Edit", "tool_input": {"file_path": "a.py", "old_string": "x",
                                                                                   "new_string": "y"}})[0]
        self.assertEqual((edit["actor"], edit["kind"], edit["meta"]["path"]), ("ai", "file_change", "a.py"))
        bash = hook.to_events("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "ls"}, "tool_response": "ok"})[0]
        self.assertEqual(bash["actor"], "tool")
        reply = hook.to_events("Stop", {"last_assistant_message": "Done."})[0]
        self.assertEqual((reply["actor"], reply["content"]), ("ai", "Done."))
        self.assertEqual(hook.to_events("Stop", {}), [])
        self.assertEqual(hook.to_events("SubagentStop", {"last_assistant_message": "x"})[0]["actor"], "subagent")

    def test_preamble_is_due_again_only_when_the_host_drops_injected_context(self):
        expected = {"startup": False, "resume": False, "compact": True, "clear": True}
        try:
            for source, due in expected.items():
                with self.subTest(source=source):
                    key = paths.session_key("claude-code", f"s-{source}")
                    session.save(session.SessionState(key=key, on=True, preamble_due=False))
                    self.assertIsNone(hook.handle("SessionStart", {"session_id": f"s-{source}", "source": source}))
                    self.assertEqual(session.load(key).preamble_due, due)
        finally:
            self.stop_runtime()

    def test_session_start_warms_the_runtime_only_when_on(self):
        session.save(session.SessionState(key=paths.session_key("claude-code", "off"), updated=1.0))
        self.assertIsNone(hook.handle("SessionStart", {"session_id": "off", "source": "startup"}))
        self.assertFalse(self.runtime_answers(within_s=3.0))
        session.save(session.SessionState(key=paths.session_key("claude-code", "on"), on=True))
        try:
            started = time.monotonic()
            self.assertIsNone(hook.handle("SessionStart", {"session_id": "on", "source": "startup"}))
            self.assertLess(time.monotonic() - started, 1.0, "the hook does not wait for the runtime")
            self.assertTrue(self.runtime_answers(within_s=15.0))
        finally:
            self.stop_runtime()

    def runtime_answers(self, within_s: float) -> bool:
        deadline = time.monotonic() + within_s
        while time.monotonic() < deadline:
            try:
                return client.request({"op": "ping"}, timeout_s=1.0) is not None
            except client.RuntimeUnavailable:
                time.sleep(0.2)
        return False

    def stop_runtime(self) -> None:
        if not self.runtime_answers(within_s=15.0):
            return
        with contextlib.suppress(client.RuntimeUnavailable):
            client.request({"op": "shutdown"}, timeout_s=5.0)
        deadline = time.monotonic() + 15
        while paths.socket_path().exists() and time.monotonic() < deadline:
            time.sleep(0.2)

    def test_auto_on_from_environment(self):
        os.environ["MITL"] = "standard"
        key = paths.session_key("claude-code", "s2")
        state = session.load(key)
        self.assertFalse(state.on)
        self.assertIsNone(hook.handle("PreCompact", {"session_id": "s2"}))
        state = session.load(key)
        self.assertTrue(state.on)
        self.assertEqual(state.level, "standard")


class CommandsLocalTest(IsolatedHome):
    def test_parse(self):
        self.assertEqual(commands_local.parse("/mitl"), ["status"])
        self.assertEqual(commands_local.parse("/mitl:mitl why mv_1"), ["why", "mv_1"])
        self.assertIsNone(commands_local.parse("please /mitl on"))

    def test_level_pause_template_shadow(self):
        state = session.SessionState(key="k")
        state, text = commands_local.run_local(state, ["on"])
        self.assertTrue(state.on and state.level is None)
        state, text = commands_local.run_local(state, ["level", "bogus"])
        self.assertIn("Usage", text)
        state, _ = commands_local.run_local(state, ["level", "light"])
        self.assertEqual(state.level, "light")
        state, _ = commands_local.run_local(state, ["pause", "10m"])
        self.assertTrue(state.paused)
        state, _ = commands_local.run_local(state, ["resume"])
        self.assertFalse(state.paused)
        state, text = commands_local.run_local(state, ["template", "nope"])
        self.assertIn("not installed", text)
        state, _ = commands_local.run_local(state, ["shadow", "on"])
        self.assertTrue(state.shadow)
        self.assertIn("/mitl on", commands_local.run_local(state, ["help"])[1])


class AgentChecksTest(unittest.TestCase):
    def setUp(self):
        self.template = load_template("software-engineering")

    def test_tracer_cannot_turn_ai_text_into_person_evidence(self):
        events = [ev("ev_p", "person", "ship it"), ev("ev_a", "ai", "LGTM, clean retry logic")]
        check = tracer.make_check(self.template, events, [])
        output = {"traces": [{"ref": "new-1", "action": "open", "kind_of_work": "code-review", "phase": None,
                              "gate": {"suggested": "on", "criteria": []}, "event_ids": ["ev_p", "ev_x"], "why": ""}],
                  "attribution": [{"event": "ev_a", "label": "person", "note": ""}]}
        problems = " | ".join(check(output))
        self.assertIn("cannot relabel ai", problems)
        self.assertIn("ev_x", problems)
        spans = tracer.attribution(events, [{"event": "ev_a", "label": "ai_accepted_with_reasons", "note": "n"}])
        self.assertEqual([(s.event, s.label) for s in spans], [("ev_p", "person"), ("ev_a", "ai_accepted_with_reasons")])

    def evaluator_call(self, profile=None, evidence=()):
        return evaluator.build_call(spec=SPEC, template=self.template, kind_id="code-review", model="opus", timeout_s=60,
                                    evidence=list(evidence), context=[], profile=profile or {}, open_uptake=[], moves=[],
                                    disputes=[], closing=False, floors_only=False)

    def compact_answer(self, readings=(), profile_notes=None):
        demanded = list(self.template.demand("code-review"))
        kind = self.template.kind("code-review")
        criteria = [c["id"] for c in kind["quality_measure"]["criteria"] if not c.get("procedural")]
        answer = {
            "operations": [], "unread": [], "blind_reading": list(readings),
            "reconcile": {c: f"next for {c}" for c in demanded},
            "floor_check": {f["id"]: {"status": "unknown", "why": ""} for f in self.template.floors("code-review")},
            "outcome_reading": {"status": "provisional", "criteria": {c: {"meets": "unknown", "why": ""} for c in criteria}},
            "case_2x2": {c: "development_need" for c in demanded},
            "situation": {"primary": SPEC["situations"]["situations"][0]["id"], "also": []},
            "markers": [], "uptake": [], "move_effect": [],
        }
        if profile_notes is not None:
            answer["profile_notes"] = profile_notes
        return answer

    def test_evaluator_rejects_ai_quotes_undemanded_cells_and_unknown_floors(self):
        evidence = [ev("ev_p", "person", "ok looks fine")]
        call = self.evaluator_call(evidence=evidence)
        check = evaluator.make_check(self.template, "code-review", evidence, floors_only=False)
        demanded = list(self.template.demand("code-review"))
        answer = self.compact_answer([
            {"cell": demanded[0], "level": "poor", "events": ["ev_p"], "quote": "Clean retry logic", "why": ""},
            {"cell": demanded[1], "level": "poor", "events": ["ev_a"], "quote": "", "why": ""},
            {"cell": demanded[1], "level": "poor", "events": ["ev_p"], "quote": "", "why": ""},
            {"cell": "create.novelty", "level": "poor", "events": ["ev_p"], "quote": "", "why": ""},
            {"cell": demanded[2], "level": "poor", "events": [], "quote": "", "why": ""},
        ])
        answer["case_2x2"]["monitor.structure"] = "held"
        answer["floor_check"]["not-a-floor"] = {"status": "pass", "why": ""}
        problems = " | ".join(errors(answer, call.schema) + check(answer))
        for expected in ("not verbatim", "create.novelty", "not person evidence", "read twice", "monitor.structure",
                         "not-a-floor", "fewer than 1 items"):
            self.assertIn(expected, problems)

    def test_evaluator_answer_must_cover_every_demanded_cell_criterion_and_floor(self):
        call = self.evaluator_call()
        answer = self.compact_answer()
        demanded = list(self.template.demand("code-review"))
        del answer["reconcile"][demanded[0]]
        del answer["case_2x2"][demanded[-1]]
        answer["floor_check"].popitem()
        answer["outcome_reading"]["criteria"].popitem()
        problems = errors(answer, call.schema)
        self.assertEqual(len(problems), 4, problems)
        self.assertEqual(errors(self.compact_answer(), call.schema), [])

    def test_evaluator_asks_for_profile_notes_only_on_cells_with_a_profile(self):
        demanded = list(self.template.demand("code-review"))
        self.assertNotIn("profile_notes", self.evaluator_call().schema["properties"])
        profiled = self.evaluator_call(profile={demanded[1]: ProfileCell(demanded[1], "poor", 1.0, 1, False)})
        self.assertEqual(profiled.schema["properties"]["profile_notes"]["required"], [demanded[1]])

    def test_evaluator_answer_expands_to_every_demanded_cell_in_the_annotation_shape(self):
        demanded = list(self.template.demand("code-review"))
        answer = self.compact_answer(
            [{"cell": demanded[1], "level": "partial", "events": ["ev_p", "ev_q"], "quote": "ok", "why": "w"}],
            profile_notes={demanded[1]: "steady"},
        )
        full = evaluator.expand(answer, demanded)
        self.assertEqual([r["cell"] for r in full["blind_reading"]], demanded)
        self.assertEqual(full["blind_reading"][1], {"cell": demanded[1], "level": "partial", "evidence": 2,
                                                    "events": ["ev_p", "ev_q"], "quote": "ok", "why": "w"})
        self.assertEqual(full["blind_reading"][0], {"cell": demanded[0], "level": "no_evidence", "evidence": 0,
                                                    "events": [], "quote": "", "why": ""})
        self.assertEqual(full["reconcile"][1], {"cell": demanded[1], "next_step": f"next for {demanded[1]}", "profile_note": "steady"})
        self.assertEqual(full["reconcile"][0]["profile_note"], "")
        self.assertEqual(full["case_2x2"], [{"cell": c, "case": "development_need"} for c in demanded])
        self.assertEqual({f["criterion"] for f in full["floor_check"]}, {f["id"] for f in self.template.floors("code-review")})
        self.assertTrue(all(set(c) == {"criterion", "meets", "why"} for c in full["outcome_reading"]["criteria"]))

    def test_recommender_candidates_rank_by_gap_and_skip_disputed(self):
        demand = {"frame.language": "adequate", "reason.argument": "adequate", "judge.structure": "adequate"}
        readings = [{"cell": "frame.language", "level": "partial"}, {"cell": "reason.argument", "level": "poor"},
                    {"cell": "judge.structure", "level": "adequate"}]
        cases = [{"cell": "frame.language", "case": "outcome_ahead"}, {"cell": "reason.argument", "case": "development_need"},
                 {"cell": "judge.structure", "case": "person_carried"}]
        found = recommender.candidates(SPEC, demand, readings, cases, [])
        self.assertEqual([c.cell for c in found], ["reason.argument", "frame.language"])
        self.assertIn("structured_critique", found[0].practices)
        self.assertEqual([c.cell for c in recommender.candidates(SPEC, demand, readings, cases, [], ["reason.argument"])],
                         ["frame.language"])
        check = recommender.make_check(SPEC, found, fast=False, has_pending=False, standing_ids=[])
        base = {"decision": "move", "target_cell": "reason.argument", "practice": "generate_first", "lift": [], "move": "x"}
        self.assertTrue(check(base))
        self.assertEqual(check({**base, "practice": "structured_critique"}), [])
        self.assertTrue(check({**base, "decision": "keep"}))
        self.assertTrue(check({**base, "lift": ["mv_unknown"]}))


class BootstrapTest(IsolatedHome):
    """Setup installs DuckDB with a Python that DuckDB ships a build for, whichever Python launched it."""

    def setUp(self) -> None:
        super().setUp()
        self.bin = Path(self._home) / "bin"
        self.versions: dict = {}
        self.installs: list = []

    def python(self, name: str, minor: Optional[int], folder: str = "bin") -> str:
        path = Path(self._home) / folder / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("")
        path.chmod(0o755)
        self.versions[str(path)] = minor
        return str(path)

    def setup_with(self, launcher: str, wheels_for: set, builds_for: Optional[set] = None, broken: Optional[set] = None,
                   developer_tools: bool = True, no_venv: Optional[set] = None, explicit: bool = False):
        from mitl import bootstrap

        venv_maker: list = []

        def run(argv, **_):
            if argv[0] in (broken or set()):
                raise OSError(8, "Exec format error")
            if argv[0] == "xcode-select":
                return mock.Mock(returncode=0 if developer_tools else 2)
            if argv[1:3] == ["-I", "-c"]:
                minor = self.versions.get(argv[0])
                return mock.Mock(returncode=0 if minor is not None else 1, stdout=f"3 {minor}\n" if minor else "")
            if argv[1:3] == ["-m", "venv"]:
                if argv[0] in (no_venv or set()):
                    return mock.Mock(returncode=1)
                venv_maker.append(argv[0])
                return mock.Mock(returncode=0)
            if argv[1:4] == ["-m", "pip", "install"]:
                wheels = "--only-binary" in argv
                self.installs.append((venv_maker[-1], "wheel" if wheels else "source"))
                ok = venv_maker[-1] in (wheels_for if wheels else (builds_for or set()))
                return mock.Mock(returncode=0 if ok else 1)
            return mock.Mock(returncode=1)

        with mock.patch.object(bootstrap.sys, "executable", launcher), \
                mock.patch.dict(os.environ, {"PATH": f"{self.bin}:{Path(self._home) / 'usr-bin'}"}), \
                mock.patch.object(bootstrap.subprocess, "run", side_effect=run):
            return bootstrap.install(explicit=explicit)

    def test_the_launching_python_is_used_when_duckdb_supports_it(self) -> None:
        launcher = self.python("python3.12", 12)
        self.python("python3.13", 13)
        self.assertEqual(self.setup_with(launcher, {launcher}), Path(self._home) / "venv" / "bin" / "python")
        self.assertEqual(self.installs, [(launcher, "wheel")])

    def test_another_python_is_used_when_duckdb_has_no_build_for_the_launching_one(self) -> None:
        launcher = self.python("python3.15", 15)
        supported = self.python("python3.13", 13)
        self.python("python3.12", 12)
        self.setup_with(launcher, {supported})
        self.assertEqual(self.installs, [(supported, "wheel")])

    def test_a_python3_later_on_path_is_used_when_an_earlier_one_is_too_new(self) -> None:
        launcher = self.python("python3.15", 15)
        (self.bin / "python3").symlink_to(launcher)
        supported = self.python("python3", 9, folder="usr-bin")
        self.setup_with(launcher, {supported})
        self.assertEqual(self.installs, [(supported, "wheel")])

    def test_pythons_that_do_not_run_are_skipped(self) -> None:
        launcher = self.python("python3.13", 13)
        supported = self.python("python3.12", 12)
        self.setup_with(launcher, {supported}, broken={launcher})
        self.assertEqual(self.installs, [(supported, "wheel")])

    def test_a_launcher_without_a_known_path_is_skipped(self) -> None:
        supported = self.python("python3.12", 12)
        self.setup_with("", {supported})
        self.assertEqual(self.installs, [(supported, "wheel")])

    def test_the_next_python_is_tried_when_pip_finds_no_build_for_one(self) -> None:
        launcher = self.python("python3.13", 13)
        other = self.python("python3.12", 12)
        self.setup_with(launcher, {other})
        self.assertEqual(self.installs, [(launcher, "wheel"), (other, "wheel")])

    def test_shims_of_one_version_manager_count_as_different_pythons(self) -> None:
        manager = self.python("manager", None, folder="shims-target")
        (self.bin).mkdir(exist_ok=True)
        (self.bin / "python3.14").symlink_to(manager)
        (self.bin / "python3.12").symlink_to(manager)
        self.versions[str(self.bin / "python3.14")] = 14
        self.versions[str(self.bin / "python3.12")] = 12
        self.setup_with(manager, {str(self.bin / "python3.12")})
        self.assertEqual(self.installs, [(str(self.bin / "python3.14"), "wheel"), (str(self.bin / "python3.12"), "wheel")])

    def test_links_to_one_python_count_once(self) -> None:
        launcher = self.python("python3.12", 12)
        (self.bin / "python3").symlink_to(launcher)
        self.versions[str(self.bin / "python3")] = 12
        from mitl import bootstrap

        with self.assertRaises(bootstrap.SetupFailed):
            self.setup_with(launcher, set())
        self.assertEqual(self.installs, [(launcher, "wheel")])

    def test_mitl_setup_builds_from_source_when_no_python_can_install_a_build(self) -> None:
        launcher = self.python("python3.12", 12)
        other = self.python("python3.11", 11)
        self.setup_with(launcher, set(), builds_for={launcher}, explicit=True)
        self.assertEqual(self.installs, [(launcher, "wheel"), (other, "wheel"), (launcher, "source")])

    def test_a_background_start_never_builds_from_source(self) -> None:
        from mitl import bootstrap

        launcher = self.python("python3.12", 12)
        with self.assertRaises(bootstrap.SetupFailed) as failed:
            self.setup_with(launcher, set(), builds_for={launcher})
        self.assertEqual(self.installs, [(launcher, "wheel")])
        self.assertIn("run `mitl setup`, which also builds DuckDB from source", str(failed.exception))

    def test_the_next_python_makes_the_virtualenv_when_one_cannot(self) -> None:
        launcher = self.python("python3.12", 12)
        other = self.python("python3.11", 11)
        self.setup_with(launcher, {other}, no_venv={launcher})
        self.assertEqual(self.installs, [(other, "wheel")])

    def test_setup_says_to_install_venv_when_no_python_can_make_one(self) -> None:
        from mitl import bootstrap

        launcher = self.python("python3.12", 12)
        with self.assertRaises(bootstrap.SetupFailed) as failed:
            self.setup_with(launcher, {launcher}, no_venv={launcher})
        self.assertIn("python3-venv", str(failed.exception))

    def test_setup_says_which_python_to_install_when_none_is_supported(self) -> None:
        from mitl import bootstrap

        launcher = self.python("python3.15", 15)
        with self.assertRaises(bootstrap.SetupFailed) as failed:
            self.setup_with(launcher, {launcher}, builds_for={launcher})
        self.assertEqual(self.installs, [])
        self.assertIn(f"{launcher} (3.15)", str(failed.exception))
        self.assertIn("Python 3.9 to 3.14", str(failed.exception))

    def test_setup_points_at_pip_not_python_when_a_supported_python_fails(self) -> None:
        from mitl import bootstrap

        launcher = self.python("python3.12", 12)
        for explicit in (False, True):
            with self.subTest(explicit=explicit), self.assertRaises(bootstrap.SetupFailed) as failed:
                self.setup_with(launcher, set(), explicit=explicit)
            self.assertIn("pip could not install", str(failed.exception))
            self.assertIn("connection to PyPI", str(failed.exception))
            self.assertNotIn("Install", str(failed.exception))

    def test_a_failed_background_setup_is_not_tried_again_until_its_cooldown_ends(self) -> None:
        from mitl import bootstrap

        launcher = self.python("python3.12", 12)
        with self.assertRaises(bootstrap.SetupFailed) as first:
            self.setup_with(launcher, set())
        self.installs.clear()
        with self.assertRaises(bootstrap.SetupFailed) as again:
            self.setup_with(launcher, {launcher})
        self.assertEqual(self.installs, [])
        self.assertEqual(str(again.exception), str(first.exception))
        expired = time.time() - bootstrap.RETRY_AFTER_S - 1
        os.utime(paths.run_dir() / "setup-failed", (expired, expired))
        self.setup_with(launcher, {launcher})
        self.assertEqual(self.installs, [(launcher, "wheel")])

    def test_mitl_setup_tries_at_once_after_a_failed_background_setup(self) -> None:
        from mitl import bootstrap

        launcher = self.python("python3.12", 12)
        with self.assertRaises(bootstrap.SetupFailed):
            self.setup_with(launcher, set())
        self.installs.clear()
        self.setup_with(launcher, {launcher}, explicit=True)
        self.assertEqual(self.installs, [(launcher, "wheel")])
        self.assertFalse((paths.run_dir() / "setup-failed").exists())

    def test_a_background_setup_does_not_wait_for_one_under_way(self) -> None:
        import fcntl

        from mitl import bootstrap

        launcher = self.python("python3.12", 12)
        paths.ensure_private_dir(paths.run_dir())
        with open(paths.run_dir() / "bootstrap.lock", "w") as other:
            fcntl.flock(other, fcntl.LOCK_EX)
            with self.assertRaises(bootstrap.SetupFailed) as failed:
                self.setup_with(launcher, {launcher})
        self.assertIn("being set up by another process", str(failed.exception))
        self.assertEqual(self.installs, [])

    def test_the_macos_python_stub_is_used_only_with_the_developer_tools(self) -> None:
        from mitl import bootstrap

        launcher = self.python("python3.15", 15)
        stub = self.python("python3", 9, folder="usr-bin")
        for tools, expected in ((False, []), (True, [(stub, "wheel")])):
            self.installs.clear()
            (paths.run_dir() / "setup-failed").unlink(missing_ok=True)
            with self.subTest(tools=tools), mock.patch.object(bootstrap, "MACOS_PYTHON_STUB", stub), \
                    mock.patch.object(bootstrap.sys, "platform", "darwin"), contextlib.suppress(bootstrap.SetupFailed):
                self.setup_with(launcher, {stub}, developer_tools=tools)
            self.assertEqual(self.installs, expected)

    def test_relative_path_entries_are_never_searched(self) -> None:
        launcher = self.python("python3.15", 15)
        planted = self.python("python3.14", 14, folder="project")
        supported = self.python("python3.12", 12)
        with mock.patch.object(os, "get_exec_path", return_value=["", ".", "project", str(self.bin)]):
            cwd = os.getcwd()
            os.chdir(self._home)
            self.addCleanup(os.chdir, cwd)
            from mitl import bootstrap

            self.assertNotIn(os.path.realpath(planted), [os.path.realpath(p) for p in bootstrap.pythons()])
        self.setup_with(launcher, {supported})
        self.assertEqual(self.installs, [(supported, "wheel")])

    def test_venv_and_pip_errors_reach_the_runtime_log(self) -> None:
        from mitl import bootstrap

        python = self.bin / "python3.12"
        self.bin.mkdir()
        python.write_text("#!/bin/sh\n"
                          'case "$1 $2" in\n'
                          '  "-I -c") echo "3 12" ;;\n'
                          '  "-m venv") echo "venv: no ensurepip, falling back" >&2; /bin/mkdir -p "$4/bin" && /bin/cp "$0" "$4/bin/python" ;;\n'
                          '  "-m pip") echo "pip: no route to PyPI" >&2; exit 1 ;;\n'
                          '  *) exit 1 ;;\n'
                          "esac\n")
        python.chmod(0o755)
        log = Path(self._home) / "runtime.log"
        saved = os.dup(2)
        try:
            with open(log, "wb") as sink:
                os.dup2(sink.fileno(), 2)
            with mock.patch.object(bootstrap.sys, "executable", str(python)), \
                    mock.patch.dict(os.environ, {"PATH": str(self.bin)}), self.assertRaises(bootstrap.SetupFailed):
                bootstrap.install()
        finally:
            os.dup2(saved, 2)
            os.close(saved)
        self.assertIn("venv: no ensurepip, falling back", log.read_text())
        self.assertIn("pip: no route to PyPI", log.read_text())

    def test_setup_and_serve_report_a_failed_setup_instead_of_crashing(self) -> None:
        from mitl import bootstrap, cli

        failure = bootstrap.SetupFailed("no Python can install DuckDB")
        for command in ("setup", "serve"):
            with self.subTest(command=command), \
                    mock.patch.object(bootstrap, "has_duckdb", return_value=False), \
                    mock.patch.object(bootstrap, "install", side_effect=failure), \
                    mock.patch("sys.stderr", new_callable=io.StringIO) as err:
                self.assertEqual(cli.main([command]), 1)
            self.assertIn("no Python can install DuckDB", err.getvalue())


if __name__ == "__main__":
    unittest.main()
