"""Shared skill references are generated without the personal plugin."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = {
    "develop": ("protocol/AI_WORKFLOW.md", "protocol/WORKTREES.md",
                "protocol/TEST_STRATEGY.md", "protocol/REVIEW_POLICY.md",
                "protocol/CI_PERFORMANCE.md", "protocol/INCREMENTAL_DELIVERY.md", "templates/pull-request.md",
                "templates/github/integration-contract.md"),
    "create-issue": ("protocol/ISSUE_AUTHORING.md", "protocol/VISUAL_ARTIFACTS.md", "protocol/INCREMENTAL_DELIVERY.md"),
    "refine-issue": ("protocol/ISSUE_AUTHORING.md", "protocol/VISUAL_ARTIFACTS.md", "protocol/INCREMENTAL_DELIVERY.md"),
}
CANONICAL_SKILLS = {"create-issue", "refine-issue", "develop", "solution-review",
                    "engineering-judgment", "simplify", "update-changelog"}


def digest_tree(directory):
    return {str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in directory.rglob("*") if p.is_file()}


class DistributionTests(unittest.TestCase):
    def checkout(self, root):
        (root / "scripts").mkdir()
        shutil.copy2(ROOT / "scripts/sync-skill-references", root / "scripts")
        for name in ("skills", "protocol", "templates"):
            shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns("__pycache__"))
        self.assertFalse((root / "plugins").exists())

    def run_sync(self, root):
        return subprocess.run(["bash", str(root / "scripts/sync-skill-references")],
                              capture_output=True, text=True, timeout=30)

    def test_catalog_and_local_reference_links(self):
        import re

        paths = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual({path.parent.name for path in paths}, CANONICAL_SKILLS)
        paths.extend([ROOT / "README.md", ROOT / "README.en.md", *list((ROOT / "protocol").glob("*.md"))])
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

    def test_sync_twice_is_idempotent_and_matches_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.checkout(root)
            for skill, sources in REFERENCES.items():
                for source in sources:
                    (root / "skills" / skill / "references" / Path(source).name).unlink(missing_ok=True)
            result = self.run_sync(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            for skill, sources in REFERENCES.items():
                for source in sources:
                    with self.subTest(skill=skill, source=source):
                        self.assertEqual((root / source).read_bytes(),
                                         (root / "skills" / skill / "references" / Path(source).name).read_bytes())
            first = digest_tree(root)
            result = self.run_sync(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(first, digest_tree(root))
            self.assertFalse((root / "plugins").exists())

    def test_missing_source_fails_explicitly(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.checkout(root)
            (root / "protocol/ISSUE_AUTHORING.md").unlink()
            result = self.run_sync(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("reference source not found:", result.stderr)
            self.assertIn("protocol/ISSUE_AUTHORING.md", result.stderr)
            self.assertNotIn("Synchronized skill references", result.stdout)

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
