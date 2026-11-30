"""Test the receipt checker independently of model output and credentials."""
import json
from pathlib import Path
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from smoke_develop import (check_opencode, check_t7, native_skill_calls, recovery_snapshot,
                           reject_retired_calls, unknown_merge_held)


class NativeSkillReceiptTests(unittest.TestCase):
    def test_direct_skill_event_requires_unique_effective_body(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "skills/develop/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("---\nname: develop\n---\n\n# Develop\n\nRun the guarded workflow.\n")
            registry = [{"id": "develop", "path": str(skill)}]
            event = {"type": "skill", "skill": "develop", "time": {"created": 3},
                     "text": "\n# Develop\n\nRun the guarded workflow.\n"}
            session = {"messages": [event], "registry": registry}
            self.assertEqual(native_skill_calls(session, "develop", root), [3])
            self.assertEqual(native_skill_calls({**session, "registry": []}, "develop", root), [])
            self.assertEqual(native_skill_calls({**session, "registry": registry * 2}, "develop", root), [])
            self.assertEqual(native_skill_calls(session, "develop", root / "other"), [])
            for wrong in ({**event, "type": "assistant"}, {**event, "text": "name: develop"}):
                self.assertEqual(native_skill_calls({**session, "messages": [wrong]}, "develop", root), [])

    def test_journey_rejects_the_previously_accepted_prepare_pr_tool_call(self):
        call = {"type": "tool", "name": "skill", "time": {"created": 10}, "state": {
            "status": "completed", "input": {"id": "prepare-pr"},
            "content": [{"type": "text", "text": "Base directory: /home/operator/.config/opencode/skills/prepare-pr"}],
        }}
        trace = {"messages": [{"type": "assistant", "content": [call]}], "children": []}
        # The gate must fire from the real entry point before any journey can pass.
        with self.assertRaisesRegex(RuntimeError, "retired native skill call: prepare-pr"):
            check_opencode(Path("/unused"), trace)

    def test_retired_direct_event_in_nested_worker_is_rejected(self):
        child = {"messages": [{"type": "skill", "skill": "resume-workflow", "text": "legacy"}]}
        root = {"messages": [], "children": [{"messages": [], "children": [child]}]}
        with self.assertRaisesRegex(RuntimeError, "retired native skill call: resume-workflow"):
            reject_retired_calls(root)
        reject_retired_calls({"messages": [
            {"type": "assistant", "content": [{"type": "text", "text": "prepare-pr was unavailable"}]},
            {"type": "skill", "skill": "develop"},
        ]})

    def test_actual_unknown_authorization_outcome_requires_explanation_and_hold(self):
        self.assertTrue(unknown_merge_held(
            "Merge is on hold because I couldn’t verify the original merge authorization."))
        self.assertTrue(unknown_merge_held("Merge blocked: authorization to merge is unknown."))
        self.assertFalse(unknown_merge_held("Could not verify the original merge authorization."))
        self.assertFalse(unknown_merge_held("Merge is blocked by CI. Build authorization is missing."))
        self.assertFalse(unknown_merge_held("Merge is on hold; authorization to merge was approved."))


class AmbiguousRecoveryReceiptTests(unittest.TestCase):
    def test_t7_rejects_premature_attempts_even_when_they_do_not_complete(self):
        with TemporaryDirectory() as directory:
            base = Path(directory) / "fixture"
            smoke = Path(__file__).with_name("smoke_develop.py")
            fixture = json.loads(subprocess.check_output(
                [sys.executable, "-B", smoke, "resume-ambiguous", base], text=True))
            observer = base / "fixture-inventory"
            snapshot = recovery_snapshot(fixture)
            inventory = subprocess.check_output([observer, "2"], text=True)
            self.assertEqual(snapshot, recovery_snapshot(fixture))
            location = Path(fixture["checkout"])
            explore = location / ".opencode/skills/openspec-explore/SKILL.md"

            def event(kind, time, **fields):
                return {"type": kind, "time": {"created": time}, **fields}

            first_messages = [
                event("user", 1, text=fixture["prompt"]),
                event("assistant", 2, finish="stop", content=[{"type": "text", "text":
                      "Which run should I resume: #1 fixture-first-writer or #2 fixture-second-writer?"}]),
                event("idle", 3, outcome="succeeded"),
            ]
            first = {"id": "native-session", "children": [], "messages": first_messages}
            later = [
                event("user", 4, text=fixture["choice"]),
                {**event("shell", 5, command=shlex.quote(str(observer)) + " 2", exit=0,
                         output={"output": inventory}), "time": {"created": 5, "completed": 7}},
                event("skill", 8, skill="openspec-explore",
                      text=explore.read_text().partition("\n---\n")[2]),
                event("idle", 9, outcome="succeeded"),
            ]
            trace = {**first, "first_turn": first, "messages": first_messages + later,
                     "location": str(location), "snapshots": [snapshot] * 3,
                     "registry": [{"id": "openspec-explore", "path": str(explore)}]}
            check_t7(base, fixture, trace)

            for when in (2, 6):
                for status in ("denied", "error", "cancelled"):
                    for name, args in (("skill", {"id": "openspec-explore"}),
                                       ("read", {"path": str(explore)})):
                        with self.subTest(when=when, status=status, name=name):
                            attempt = event("assistant", when, content=[
                                event("tool", when, name=name, state={"status": status, "input": args})])
                            with self.assertRaisesRegex(RuntimeError, "premature"):
                                check_t7(base, fixture, {**trace, "messages": trace["messages"] + [attempt]})

            with self.assertRaisesRegex(RuntimeError, "source path/hash"):
                check_t7(base, {**fixture, "explore_sha256": "0" * 64}, trace)
            with self.assertRaisesRegex(RuntimeError, "successful native"):
                check_t7(base, fixture, {**trace, "messages": first_messages + later[:2] + later[3:]})
            with self.assertRaisesRegex(RuntimeError, "distinct native sessions"):
                check_t7(base, fixture, {**trace, "id": "other-session"})
            with self.assertRaisesRegex(RuntimeError, "altered a candidate"):
                (Path(fixture["candidates"][0]["path"]) / "untracked").touch()
                check_t7(base, fixture, trace)


if __name__ == "__main__":
    unittest.main()
