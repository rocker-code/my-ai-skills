"""Test the receipt checker independently of model output and credentials."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from smoke_develop import check_opencode, native_skill_calls, reject_retired_calls, unknown_merge_held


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


if __name__ == "__main__":
    unittest.main()
