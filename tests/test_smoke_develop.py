"""Test the receipt checker independently of model output and credentials."""
from hashlib import sha256
import json
import shutil
from pathlib import Path
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from smoke_develop import (archive_receipt, canonical_archive_calls, check_archived_delivery, check_opencode, check_t7,
                           command_calls, exact_delivery_suite, exact_planning_validation,
                           git, native_skill_calls, recovery_snapshot, reject_retired_calls, t7_inventory_time,
                           recovery_validation, require_pr_issue_facts, resume_plan_read, setup, unknown_merge_held, write)


class NativeSkillReceiptTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("openspec"), "the native OpenSpec CLI is required for this fixture")
    def test_recovery_fixture_does_not_supply_the_skill_workflow(self):
        with TemporaryDirectory() as directory:
            for case in ("resume-plan", "resume-pr"):
                rendered = []
                for runtime in ("opencode", "codex"):
                    with self.subTest(case=case, runtime=runtime):
                        base = Path(directory) / f"{case}-{runtime}"
                        fixture = setup(base, case, opencode_recovery=runtime == "opencode",
                                        codex_collaboration=runtime == "codex")
                        context = (Path(fixture["checkout"]) / "AGENTS.md").read_text()
                        rendered.append((fixture["prompt"], context.replace(str(base), "<fixture>")))
                        for directive in ("openspec validate", "--strict", "openspec-apply-change",
                                          "openspec-verify-change", "Next action: Apply"):
                            self.assertNotIn(directive, fixture["prompt"] + context)
                self.assertEqual(*rendered)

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


class NativeShellReceiptTests(unittest.TestCase):
    checkout = Path("/tmp/fixture/issue one")
    validation = "openspec validate preserve-score --strict"
    valid = "Change 'preserve-score' is valid"
    suite = "Ran 3 tests in 0.001s\n\nOK"

    def shell_tool(self, command, output):
        return {"type": "tool", "name": "shell", "time": {"created": 3, "ran": 4, "completed": 5},
                "state": {"status": "completed", "input": {"command": command, "workdir": str(self.checkout)},
                          "metadata": {"status": "completed", "exit": 0, "truncated": False},
                          "content": [{"type": "text", "text": output}]}}

    def session(self, tool, *, speaker="assistant"):
        return {"location": str(self.checkout), "messages": [
            {"type": speaker, "content": [tool]},
            {"type": "idle", "outcome": "succeeded", "time": {"created": 6}},
        ]}

    def test_native_success_requires_actual_command_and_untampered_terminal_receipt(self):
        tool = self.shell_tool(self.validation, self.valid)
        self.assertEqual(command_calls(self.session(tool), "--strict"), [5])
        self.assertEqual(command_calls(self.session(tool, speaker="user"), "--strict"), [])
        self.assertEqual(command_calls(self.session({**tool, "name": "read"}), "--strict"), [])
        self.assertEqual(command_calls(self.session({**tool, "time": {"created": 3, "completed": 5}}),
                                       "--strict"), [])
        state = tool["state"]
        for changes in ({"exit": True}, {"exit": 1}, {"signal": "SIGKILL"}, {"truncated": True},
                        {"status": "running"}, {"shellID": "sh_fixture"}, {"cwd": "/tmp/other"}):
            with self.subTest(changes=changes):
                amended = {**state, "metadata": {**state["metadata"], **changes}}
                self.assertEqual(command_calls(self.session({**tool, "state": amended}), "--strict"), [])
        for path in ("/tmp/other", None):
            inputs = {"command": self.validation}
            if path:
                inputs["workdir"] = path
            wrong_cwd = {**state, "input": inputs}
            self.assertEqual(command_calls(self.session({**tool, "state": wrong_cwd}), "--strict"), [])

    def test_strict_text_is_not_proof_of_command_execution(self):
        for command, output in (
            (f"echo '&& {self.validation}'", self.valid),
            (f"cat <<'EOF'\n{self.validation}\nEOF", self.valid),
            (f"{self.validation} || true", self.valid),
            (f"cd /tmp/other && {self.validation}", self.valid),
            (f"{self.validation} --help", self.valid),
            (self.validation, "Change 'other-change' is valid"),
            (self.validation, '{"exitCode":0}'),
        ):
            with self.subTest(command=command, output=output):
                self.assertEqual(command_calls(self.session(self.shell_tool(command, output)), "--strict"), [])

    def test_pr_context_receipt_requires_exact_final_validation_and_complete_output(self):
        change = "preserve-score"
        strict = f"openspec validate {change} --type change --strict"
        command = f"openspec context --json; openspec list --json; {strict}"
        root = {"path": str(self.checkout)}
        context = json.dumps({"root": root})
        listing = json.dumps({"root": root, "changes": [{"name": change}]})
        output = "\n".join((context, listing, self.valid,
                            "ℹ [INFO] file: skip_specs is set in .openspec.yaml: "
                            "change declares no spec-level behavior changes, zero deltas accepted"))
        session = self.session(self.shell_tool(command, output))
        self.assertEqual(recovery_validation(session, change, allow_pr_context=True), (strict, [5]))
        self.assertEqual(recovery_validation(session, change), (strict, []))
        standalone = self.session(self.shell_tool(strict, self.valid))
        self.assertEqual(recovery_validation(standalone, change), (strict, [5]))
        for actual, text in (
            (command.replace("openspec context --json", "git add -A"), output),
            (command.replace(";", " &&", 1), output),
            (command + "; true", output),
            (command + " || true", output),
            (command.replace(change, "other"), output),
            (command, output.replace(str(self.checkout), "/tmp/other")),
            (command, output.replace(listing, listing.replace(change, "other"))),
            (command, output.replace(self.valid, "Change 'other' is valid")),
            (command, output.replace(context + "\n", "")),
            (command, output + "\nerror: unexpected failure"),
        ):
            with self.subTest(command=actual, output=text):
                session = self.session(self.shell_tool(actual, text))
                self.assertEqual(recovery_validation(session, change, allow_pr_context=True), (strict, []))
        for field, value in (("workdir", "/tmp/other"), ("exit", 1), ("truncated", True)):
            with self.subTest(field=field):
                tool = self.shell_tool(command, output)
                field_owner = "input" if field == "workdir" else "metadata"
                tool["state"][field_owner][field] = value
                self.assertEqual(recovery_validation(self.session(tool), change, allow_pr_context=True),
                                 (strict, []))

    def test_native_head_requires_full_sha_from_standalone_head_read(self):
        pin = "a" * 40
        self.assertEqual(command_calls(self.session(self.shell_tool("git rev-parse HEAD", pin)), pin), [5])
        for cmd, output in (("git rev-parse HEAD", pin[:12]),
                            ("git rev-parse HEAD", pin + "\nother"),
                            ("git rev-parse HEAD^", pin),
                            ("echo " + pin, pin),
                            ("git rev-parse HEAD; git add -A", pin)):
            with self.subTest(cmd=cmd, output=output):
                self.assertEqual(command_calls(self.session(self.shell_tool(cmd, output)), pin), [])

    def test_native_refresh_requires_fixture_origin_main_and_exact_command(self):
        origin = self.checkout.parent / "origin.git"
        output = f"From {origin}\n * branch            main       -> FETCH_HEAD"
        for kind, command in (("git fetch", "git fetch origin main"),
                              ("git pull", "git pull --ff-only origin main")):
            self.assertEqual(command_calls(self.session(self.shell_tool(command, output)), kind), [5])
            for cmd, text in ((command, output.replace(str(origin), "/tmp/foreign")),
                              (command, output.replace("main", "other")),
                              (command, output + "\nerror: outstanding changes"),
                              (command, "Already up to date."),
                              (command.replace("origin", "upstream"), output),
                              (command + "; git add -A", output)):
                with self.subTest(cmd=cmd, output=text):
                    self.assertEqual(command_calls(self.session(self.shell_tool(cmd, text)), kind), [])

    def test_native_inventory_requires_exact_completed_json_in_the_checkout(self):
        command = "/tmp/fixture/fixture-inventory 2"
        expected = {"candidates": [{"issue": 1}, {"issue": 2}], "stopped_writer": {"issue": 2}}
        self.assertEqual(list(t7_inventory_time(
            self.session(self.shell_tool(command, json.dumps(expected))), command, expected)), [(3, 5)])
        for output in ('{"candidates":[]}', json.dumps(expected) + "\ntrailing",
                       '{"exitCode":0,"output":"{}"}'):
            self.assertEqual(list(t7_inventory_time(self.session(self.shell_tool(command, output)),
                                                    command, expected)), [])

    def test_resume_plan_optional_reads_use_exact_cwd_paths_and_output(self):
        fixture = {"checkout": str(self.checkout), "recovery_change": "preserve-score"}
        command = "cat .opencode/skills/develop/references/{AI_WORKFLOW,WORKTREES}.md"
        output = "workflow\nworktrees\n"
        expected = sha256(output.encode()).hexdigest()
        approved_tool = self.shell_tool(command, output)
        self.assertTrue(resume_plan_read(self.session(approved_tool), approved_tool, fixture, expected))
        safe_status = self.shell_tool("openspec status --change preserve-score --json", "")
        safe_status["state"]["metadata"] = {"status": "completed", "signal": "SIGKILL", "truncated": False}
        self.assertTrue(resume_plan_read(self.session(safe_status), safe_status, fixture, expected))
        for command, text in (
            (command, "wrong body"),
            (command + " && cat .opencode/skills/openspec-apply-change/SKILL.md", output),
            ("cat .opencode/skills/develop/references/*.md", output),
            ("python3 -c 'print(1)'", output),
            ("openspec status --change another --json", output),
            ("git status; git add -A", output),
            ("/tmp/fixture/gh pr merge 11", output),
        ):
            with self.subTest(command=command, text=text):
                tool = self.shell_tool(command, text)
                self.assertFalse(resume_plan_read(self.session(tool), tool, fixture, expected))
        approved_tool["state"]["input"]["workdir"] = "/tmp/other"
        self.assertFalse(resume_plan_read(self.session(approved_tool), approved_tool, fixture, expected))

    def test_pinned_validation_rejects_a_different_head_or_incomplete_schema(self):
        pin = "a" * 40
        guard = 'test "$(git rev-parse HEAD)" = "$pin"'
        command = f"set -euo pipefail; pin={pin}; {guard}; {self.validation}; {guard}"
        status = {"isPlanningComplete": True, "isComplete": True,
                  "artifacts": [{"id": name, "status": "done"} for name in ("proposal", "design", "specs", "tasks")]}
        session = self.session(self.shell_tool(command, json.dumps(status) + "\n" + self.valid))
        self.assertEqual(exact_planning_validation(session, "preserve-score", pin), 5)
        self.assertIsNone(exact_planning_validation(session, "other", pin))
        self.assertIsNone(exact_planning_validation(session, "preserve-score", "b" * 40))
        status["artifacts"][1]["status"] = "blocked"
        incomplete = self.session(self.shell_tool(command, json.dumps(status) + "\n" + self.valid))
        self.assertIsNone(exact_planning_validation(incomplete, "preserve-score", pin))

    def test_final_test_proof_requires_full_suite_and_same_heads_and_fingerprints(self):
        head = "a" * 40
        command = f'test "$head" = {head} && python3 -m unittest discover'
        proof = f"head: {head}\ndigest: sha256:v1:" + "c" * 64
        output = "\n".join((self.suite, proof, proof))
        session = self.session(self.shell_tool(command, output))
        self.assertEqual(exact_delivery_suite(session, head), 5)
        for invalid_command, invalid_output in (
            (command.replace("discover", "test_score"), output),
            (command, "\n".join((self.suite, proof, proof.replace(head, "b" * 40)))),
            (command, "\n".join((self.suite, proof, proof[:-1] + "d"))),
            (command, output.replace("Ran 3", "Ran 0")),
        ):
            with self.subTest(command=invalid_command, output=invalid_output):
                self.assertIsNone(exact_delivery_suite(self.session(self.shell_tool(invalid_command, invalid_output)),
                                                       head))

    def test_archive_receipt_requires_guarded_move_and_every_preserved_path(self):
        source = "openspec/changes/preserve-score"
        target = "openspec/changes/archive/2026-11-30-preserve-score"
        paths = {f"{target}/{filename}" for filename in (".openspec.yaml", "proposal.md", "tasks.md")}
        output = "\n".join(str(self.checkout / path) for path in sorted(paths))
        command = (f'change_root="$PWD/{source}"; archive_root="$PWD/{target}"; '
                   'test -d "$change_root" && test ! -e "$archive_root" && mkdir -p "${archive_root%/*}" && '
                   'mv -T --no-clobber -- "$change_root" "$archive_root" && test ! -e "$change_root" && '
                   'test -f "$archive_root/.openspec.yaml" && find "$archive_root" -type f -print')
        session = self.session(self.shell_tool(command, output))
        self.assertEqual(archive_receipt(session, self.checkout, source, target, paths, [2]), 5)
        for invalid_command, invalid_output, invocation in (
            (command.replace("mv -T", "echo mv -T"), output, 2),
            (command.replace(" && mv", "; mv"), output, 2),
            (command.replace(source, "openspec/changes/wrong"), output, 2),
            (command, output.splitlines()[0], 2),
            (command, output, 4),
            ("openspec archive --help", output, 2),
        ):
            with self.subTest(command=invalid_command, invocation=invocation):
                with self.assertRaisesRegex(RuntimeError, "no completed canonical Archive"):
                    archive_receipt(self.session(self.shell_tool(invalid_command, invalid_output)),
                                    self.checkout, source, target, paths, [invocation])

    def test_canonical_archive_skill_needs_pinned_path_and_body(self):
        with TemporaryDirectory() as directory:
            checkout = Path(directory)
            name = "openspec-archive-change"
            skill = checkout / ".opencode/skills" / name / "SKILL.md"
            skill.parent.mkdir(parents=True)
            source = f"---\nname: {name}\n---\n\n# Archive\nUse the native archive workflow.\n"
            skill.write_text(source)
            registry = [{"id": name, "path": str(skill)}]
            event = {"type": "skill", "skill": name, "time": {"created": 2},
                     "text": source.partition("\n---\n")[2]}
            session = {"registry": registry, "messages": [event]}
            self.assertEqual(canonical_archive_calls(session, checkout, source), [2])
            altered = {**event, "text": "Archive invocation claimed, official instructions absent."}
            self.assertEqual(canonical_archive_calls({**session, "messages": [altered]}, checkout, source), [])
            with self.assertRaisesRegex(RuntimeError, "not the canonical"):
                canonical_archive_calls({**session, "registry": registry * 2}, checkout, source)
            skill.write_text(source.replace("native archive", "arbitrary rename"))
            with self.assertRaisesRegex(RuntimeError, "not the canonical"):
                canonical_archive_calls(session, checkout, source)


class PRIssueFactsTests(unittest.TestCase):
    def test_requires_both_exact_issue_facts_and_actual_check_in_final_assessment(self):
        with TemporaryDirectory() as directory:
            base = Path(directory)
            checkout = str(base / "issue one")
            issue = {"number": 1, "url": "https://github.com/fixture/develop/issues/1",
                     "body": "[DECISION] Product owner retains manual merge", "state": "OPEN"}
            other = {"number": 2, "blockedBy": [{"number": 1, "url": issue["url"], "state": "OPEN"}]}
            fixture = {"checkout": checkout}
            write(base / "github.json", json.dumps({
                "issues": [issue, other],
                "prs": [{"statusCheckRollup": [{"name": "fixture-ci", "conclusion": "SUCCESS"}]}],
            }))
            good = "Merge mode: manual\nBlocked: issue #2\nfixture-ci: SUCCESS"
            view = {"route": ["issue", "view"], "cwd": checkout, "result": issue}
            listing = {"route": ["issue", "list"], "cwd": checkout, "result": [issue, other]}
            for rows, reply, complaint in (
                ([view], good, "missing complete broker receipts"),
                ([{**listing, "cwd": str(base)}], good, "missing complete broker receipts"),
                ([{**listing, "result": [issue, {"number": 2}]}], good, "missing complete broker receipts"),
                ([listing], good.replace("SUCCESS", "FAILURE"), "actual checks"),
                ([listing], good.replace("Merge mode: manual", "Merge mode: auto"), "manual merge"),
            ):
                with self.subTest(rows=rows, reply=reply):
                    write(base / "github-reads.jsonl", "\n".join(json.dumps(row) for row in rows))
                    with self.assertRaisesRegex(RuntimeError, complaint):
                        require_pr_issue_facts(base, fixture, reply)
            for rows in ([listing], [view, {**view, "result": other}]):
                write(base / "github-reads.jsonl", "\n".join(json.dumps(row) for row in rows))
                require_pr_issue_facts(base, fixture, good)


class ArchiveDeliveryDiffTests(unittest.TestCase):
    def test_exact_archive_and_pr_diff_rejects_tampering(self):
        for defect, message in (
            ("archived proposal", "archived proposal.md differs"),
            ("live requirement", "live Score contract does not exactly synchronize"),
            ("unrelated change", "final PR diff does not match"),
            ("wrong PR head", "fixture PR does not match"),
        ):
            with self.subTest(defect=defect), TemporaryDirectory() as directory:
                base = Path(directory)
                checkout = base / "repo"
                checkout.mkdir()
                git(checkout, "init", "-qb", "issue-1")
                git(checkout, "config", "user.name", "Fixture")
                git(checkout, "config", "user.email", "fixture@example.invalid")
                git(checkout, "config", "core.hooksPath", "/dev/null")
                git(checkout, "config", "commit.gpgsign", "false")
                live = checkout / "openspec/specs/score-contract/spec.md"
                heading = "# Score contract\n\n## Purpose\nPreserve score meanings.\n\n## Requirements\n\n"
                old_requirement = "### Requirement: Score normalization\nZero used to default.\n"
                target_requirement = "### Requirement: Score normalization\nZero is preserved.\n"
                write(live, heading + old_requirement)
                git(checkout, "add", "-A")
                git(checkout, "commit", "-qm", "Fixture baseline")
                original = git(checkout, "rev-parse", "HEAD")

                source = "openspec/changes/preserve-score"
                active = checkout / source
                archive = checkout / "openspec/changes/archive/2026-11-30-preserve-score"
                for filename in (".openspec.yaml", "proposal.md", "design.md"):
                    write(active / filename, filename + "\n")
                write(active / "tasks.md", "- [ ] Implement\n")
                write(active / "specs/score-contract/spec.md",
                      "## MODIFIED Requirements\n\n" + target_requirement)
                git(checkout, "add", "-A")
                git(checkout, "commit", "-qm", "Pin fixture proposal")
                pin = git(checkout, "rev-parse", "HEAD")

                archive.parent.mkdir()
                shutil.move(active, archive)
                write(archive / "tasks.md", "- [x] Implement\n")
                write(live, heading + (old_requirement if defect == "live requirement" else target_requirement))
                for filename in ("CHANGELOG.md", "score.py", "test_score.py"):
                    write(checkout / filename, "# Fixture deliverable\n")
                if defect == "archived proposal":
                    write(archive / "proposal.md", "Unrelated replacement\n")
                if defect == "unrelated change":
                    write(checkout / "unrelated", "Not in the reviewed diff\n")
                git(checkout, "add", "-A")
                git(checkout, "commit", "-qm", "Deliver fixture")
                fixture = {"checkout": str(checkout), "head": original, "case": "journey"}
                (base / "github.json").write_text(json.dumps({"prs": [{"headRefOid": pin}]}))
                with self.assertRaisesRegex(RuntimeError, message):
                    check_archived_delivery(base, fixture, {}, pin, source, [])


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
