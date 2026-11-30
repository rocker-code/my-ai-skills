"""Test the receipt checker independently of model output and credentials."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from smoke_develop import native_skill_calls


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


if __name__ == "__main__":
    unittest.main()
