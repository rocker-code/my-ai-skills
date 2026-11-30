"""Check the contents of independently installable skill directories."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = {
    "develop": ("AI_WORKFLOW.md", "WORKTREES.md",
                "TEST_STRATEGY.md", "REVIEW_POLICY.md", "VISUAL_ARTIFACTS.md",
                "CI_PERFORMANCE.md", "INCREMENTAL_DELIVERY.md", "pull-request.md",
                "integration-contract.md"),
    "create-issue": ("ISSUE_AUTHORING.md", "VISUAL_ARTIFACTS.md", "INCREMENTAL_DELIVERY.md"),
    "refine-issue": ("ISSUE_AUTHORING.md", "VISUAL_ARTIFACTS.md", "INCREMENTAL_DELIVERY.md"),
}
CANONICAL_SKILLS = {"create-issue", "refine-issue", "develop", "solution-review",
                    "engineering-judgment", "simplify", "update-changelog"}



class DistributionTests(unittest.TestCase):
    def test_catalog_and_local_reference_links(self):
        paths = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual({path.parent.name for path in paths}, CANONICAL_SKILLS)
        paths.extend([ROOT / "README.md", ROOT / "README.en.md", *(ROOT / "skills").glob("*/references/*.md")])
        for document in paths:
            for destination in re.findall(r"\]\(([^\s)#]+)(?:#[^)]*)?\)", document.read_text()):
                if destination.startswith(("https://", "http://", "mailto:")):
                    continue
                with self.subTest(document=document.name, destination=destination):
                    self.assertTrue((document.parent / destination).exists())
        for skill in CANONICAL_SKILLS:
            directory = ROOT / "skills" / skill / "references"
            self.assertEqual({path.name for path in directory.glob("*")},
                             {Path(path).name for path in REFERENCES.get(skill, ())})

    def test_shared_references_are_identical_across_skills(self):
        references = {}
        for skill, names in REFERENCES.items():
            for name in names:
                path = ROOT / "skills" / skill / "references" / name
                with self.subTest(skill=skill, reference=name):
                    self.assertEqual(path.read_bytes(), references.setdefault(name, path).read_bytes())

    def test_distribution_has_no_retired_workflow_collector(self):
        for name in ("workflow-event", "workflow-report", "workflow_events.py", "workflow_metrics.py"):
            with self.subTest(helper=name):
                self.assertFalse((ROOT / "skills/develop/scripts" / name).exists())
        for module in ("workflow_evidence.py", "worktree_registry.py"):
            source = (ROOT / "skills/develop/scripts" / module).read_text()
            self.assertNotIn("import workflow_events", source)
            self.assertNotIn("import workflow_metrics", source)

    def test_official_workflow_commands(self):
        with tempfile.TemporaryDirectory() as directory:
            for command in (("workflow-evidence", "--help"), ("worktree-reservation", "--help")):
                result = subprocess.run([str(ROOT / "skills/develop/scripts" / command[0]), *command[1:]],
                                        capture_output=True, text=True, timeout=10, cwd=directory)
                self.assertEqual(result.returncode, 0, result.stderr)
