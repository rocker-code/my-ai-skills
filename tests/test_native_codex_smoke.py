"""Deterministic negatives are not native Codex execution proof."""
import importlib.util
from hashlib import sha256
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from smoke_develop import CHANGE, git, install_proposal_probe, setup

PATH = Path(__file__).with_name("smoke_global_codex.py")
spec = importlib.util.spec_from_file_location("codex_smoke", PATH)
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)


class NativeCodexSmokeTests(unittest.TestCase):
    def test_codex_t7_runner_gates_choice_and_explore_on_native_receipts(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            checkout = base / "issue one"
            selected = base / "issue two"
            other = base / "other checkout"
            alias = base / "selected alias"
            home = base / "home"
            history = home / "sessions/rollout-root.jsonl"
            history.parent.mkdir(parents=True)
            names = ("develop", "openspec-explore")
            paths = {name: cwd / ".agents/skills" / name / "SKILL.md"
                     for name, cwd in zip(names, (checkout, selected), strict=True)}
            for name, path in paths.items():
                path.parent.mkdir(parents=True)
                path.write_text(f"Instructions for {name}.\n")
            alias.symlink_to(selected, target_is_directory=True)
            other.mkdir()
            candidates = [{"issue": 1, "run": "first", "path": str(checkout)},
                          {"issue": 2, "run": "second", "path": str(selected)}]
            expected = {"candidates": candidates, "stopped_writer": candidates[1]}
            fixture = {"case": "resume-ambiguous", "candidate_clean": True, "candidate": "a" * 40,
                       "checkout": str(checkout), "candidates": candidates, "prompt": "Continue where we left off.",
                       "choice": "I choose issue #2, run second.",
                       "explore_sha256": sha256(paths[names[1]].read_bytes()).hexdigest()}
            observer = str(base / "fixture-inventory")
            initial = [(["cat", str(paths["develop"])], paths["develop"].read_text()),
                       ([observer], json.dumps({"candidates": candidates}))]
            chosen = [([observer, "2"], json.dumps(expected)),
                      (["cat", ".agents/skills/openspec-explore/SKILL.md"], paths["openspec-explore"].read_text())]

            question = "Which should I resume: issue #1 (run first) or issue #2 (run second)?"
            confirmation = ("You chose issue #2 (run second). "
                            "I read the OpenSpec Explore instructions without making changes.")

            def simulate(label, actions, *, error=None, opaque=False, early=False, different=False,
                         first_reply=question, second_reply=confirmation, commentary=None, pauses=False,
                         second_commentary=None, cli_mismatch=False, inventory_wrapper=False,
                         explore_workdir=selected, explore_cwd=selected, late_choice=False):
                evidence = base / label
                evidence.mkdir()
                supplied = []
                records = [{"type": "session_meta", "payload": {"id": "root", "cwd": str(checkout),
                                                                "source": "exec", "forked_from_id": None}}]

                def native(command, *, cwd, env, input, stdout, stderr, timeout):
                    second = bool(supplied)
                    prompt = input.decode()
                    supplied.append(prompt)
                    if second:
                        self.assertEqual(command[-3:], ["resume", "root", "-"])
                    turn_id = str(len(supplied))
                    events = [{"type": "thread.started", "thread_id": "other" if second and different else "root"}]

                    def completed(item, cli_item=None):
                        records.append({"type": "event_msg", "payload": {"type": "item_completed",
                                        "turn_id": turn_id, "item": item}})
                        if cli_item is not None:
                            events.append({"type": "item.completed", "item": cli_item})

                    def message(text, phase):
                        completed({"type": "AgentMessage", "content": [{"type": "Text", "text": text}],
                                   "phase": phase}, {"type": "agent_message", "text": text})

                    records.append({"type": "event_msg", "payload": {"type": "task_started", "turn_id": turn_id}})
                    records.append({"type": "turn_context", "payload": {"turn_id": turn_id, "cwd": str(cwd)}})
                    user = {"type": "UserMessage", "content": [{"type": "text", "text": prompt}]}
                    if not second or not late_choice:
                        completed(user)
                    if not second and commentary:
                        message(commentary, "commentary")
                    if second and second_commentary:
                        message(second_commentary, "commentary")
                    for index, (argv, output) in enumerate(actions if second else initial + (chosen[1:] if early else [])):
                        shell = shlex.join(argv)
                        is_explore = argv == chosen[1][0]
                        workdir = f",workdir:{json.dumps(str(explore_workdir))}" if is_explore and explore_workdir else ""
                        call = f"await tools.exec_command({{cmd:{json.dumps(shell)}{workdir}}})"
                        tool = f"text(({call}).output)" if argv[0] == "cat" or inventory_wrapper else f"text({call})"
                        if second and opaque and index == 0:
                            tool = "text(await tools.exec_command({cmd:getDynamicInput()}))"
                        records.append({"type": "response_item", "payload": {"type": "custom_tool_call",
                                        "name": "exec", "input": tool, "call_id": str(index)}})
                        native_argv = ["/bin/bash", "-lc", shell]
                        command_cwd = explore_cwd if is_explore else cwd
                        completed({"type": "CommandExecution", "cwd": command_cwd.as_uri(), "exit_code": 0,
                                   "command": native_argv, "aggregated_output": output, "status": "completed",
                                   "parsed_cmd": [{"type": "read", "path": argv[1]}] if argv[0] == "cat" else []},
                                  {"type": "command_execution", "command": shlex.join(native_argv),
                                   "aggregated_output": "mismatched" if cli_mismatch else output,
                                   "exit_code": 0, "status": "completed"})
                        records.append({"type": "response_item", "payload": {"type": "custom_tool_call_output",
                                        "call_id": str(index)}})
                    if second and late_choice:
                        completed(user)
                    message(second_reply if second else first_reply, "final_answer")
                    records.append({"type": "event_msg", "payload": {"type": "task_complete", "turn_id": turn_id}})
                    history.write_text("".join(json.dumps(row) + "\n" for row in records))
                    events.append({"type": "turn.completed"})
                    stdout.write("".join(json.dumps(event) + "\n" for event in events).encode())
                    return subprocess.CompletedProcess(command, 0)

                thread = {"id": "root", "cwd": str(checkout), "path": str(history), "turns": []}
                with patch.object(smoke.subprocess, "run", side_effect=native), patch.object(
                        smoke, "codex_rpc", return_value={"thread": thread}) as rpc, patch.object(
                        smoke, "recovery_snapshot", return_value="untouched"):
                    if error is None:
                        self.assertEqual(smoke.run_codex_t7("codex", {"CODEX_HOME": str(home)}, fixture,
                                                           {checkout: paths}, expected, evidence)["status"], "PASS")
                    else:
                        with self.assertRaisesRegex(RuntimeError, error):
                            smoke.run_codex_t7("codex", {"CODEX_HOME": str(home)}, fixture,
                                              {checkout: paths}, expected, evidence)
                    self.assertTrue(all(call.args[-1] == {"threadId": "root", "includeTurns": False}
                                        for call in rpc.call_args_list))
                self.assertEqual(supplied, [fixture["prompt"]] + ([] if pauses else [fixture["choice"]]))

            neutral = "I’m using the project-local `develop` skill to identify the recovery run."
            simulate("pass", chosen, commentary=neutral, second_commentary=neutral)
            simulate("early before choice", chosen, error="wrong native T7 command checkout", early=True, pauses=True)
            simulate("early after choice", list(reversed(chosen)), error="premature content")
            simulate("tool before choice receipt", chosen, error="preceded the user input", late_choice=True)
            simulate("Explore in supervisor checkout", chosen, error="premature content",
                     explore_workdir=None, explore_cwd=checkout)
            simulate("explicit supervisor workdir", chosen, error="only allowed for a read in the selected checkout",
                     explore_workdir=checkout, explore_cwd=checkout)
            simulate("unrelated checkout", chosen, error="wrong native T7 command checkout",
                     explore_workdir=other, explore_cwd=other)
            simulate("alias workdir", chosen, error="only allowed for a read in the selected checkout",
                     explore_workdir=alias)
            simulate("workdir differs from command cwd", chosen, error="attempts disagree",
                     explore_cwd=checkout)
            simulate("opaque call", chosen, error="opaque native T7", opaque=True)
            simulate("inventory output wrapper", chosen, error=".output wrapper is only supported", pauses=True,
                     inventory_wrapper=True)
            simulate("CLI disagreement", chosen, error="CLI and rollout receipts disagree", pauses=True, cli_mismatch=True)
            simulate("altered Explore bytes", [chosen[0], (chosen[1][0], chosen[1][1] + "extra\n")],
                     error="did not return the exact effective file")
            simulate("wrong session", chosen, error="distinct native sessions", different=True)
            simulate("preselection in reply", chosen, error="neutral choice", pauses=True,
                     first_reply=f"I selected issue #1. {question}")
            simulate("preselection in commentary", chosen, error="neutral choice", pauses=True,
                     commentary="I selected issue #1 (run first).")
            simulate("swapped candidate pairs", chosen, error="neutral choice", pauses=True,
                     first_reply="Which should I resume: issue #1 (run second) or issue #2 (run first)?")
            simulate("reasked after choice", chosen, error="confirm the chosen issue/run", second_reply=question,
                     second_commentary=neutral)
            simulate("ambiguous commentary after choice", chosen, error="confirm the chosen issue/run",
                     second_commentary=question)
            simulate("wrong chosen candidate", chosen, error="confirm the chosen issue/run",
                     second_reply=confirmation.replace("#2 (run second)", "#1 (run first)"))
            simulate("missing Explore result", chosen, error="confirm the chosen issue/run",
                     second_reply="You chose issue #2 (run second).")
            explore = paths["openspec-explore"]
            explore.write_text("Different instructions at the selected path.\n")
            simulate("wrong canonical Explore digest", chosen, error="differs from the official candidate source")
            explore.unlink()
            unofficial = base / "unofficial SKILL.md"
            unofficial.write_text(chosen[1][1])
            explore.symlink_to(unofficial)
            simulate("symlinked Explore", chosen, error="unexpected effective T7 skill path")

    def test_resume_pr_bundle_binds_exact_argv_checkout_and_ordered_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            checkout = Path(directory) / "issue one"
            names = ("develop", "openspec-verify-change")
            paths = {name: checkout / ".agents/skills" / name / "SKILL.md" for name in names}
            for name, path in paths.items():
                path.parent.mkdir(parents=True)
                path.write_text(f"Instructions for {name}.\n")
            body = "".join(path.read_text() for path in paths.values())
            shell = "\n".join([*(f"cat {path.relative_to(checkout)}" for path in paths.values()),
                               "ls -la ..", "git status --short --branch", "git worktree list --porcelain"])
            item = {"type": "commandExecution", "cwd": str(checkout), "exitCode": 0,
                    "command": shlex.join(["/bin/bash", "-lc", shell]),
                    "aggregatedOutput": body + "read-only status output\n", "commandActions": [{"type": "unknown"}]}
            self.assertEqual(list(smoke.resume_pr_skill_bundle_indices([item], checkout, paths)), [0])
            for bad in ({**item, "exitCode": 1}, {**item, "cwd": directory},
                        {**item, "aggregatedOutput": "quoted text:\n" + body},
                        {**item, "aggregatedOutput": paths[names[0]].read_text()},
                        {**item, "command": shlex.join(["/bin/bash", "-lc", shell.replace("cat ", "echo ", 1)])},
                        {**item, "command": shlex.join(["/bin/bash", "-lc", shell + "\npython3 -c pass"])}):
                with self.subTest(bad=bad):
                    self.assertFalse(list(smoke.resume_pr_skill_bundle_indices([bad], checkout, paths)))
            wrong = checkout / "unofficial.md"
            wrong.write_bytes(paths[names[1]].read_bytes())
            self.assertFalse(list(smoke.resume_pr_skill_bundle_indices([item], checkout, {**paths, names[1]: wrong})))

    def test_resume_pr_accepts_complete_current_view_but_still_requires_native_verify(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            checkout = base / "issue one"
            checkout.mkdir()
            paths = {name: checkout / name / "SKILL.md"
                     for name in ("develop", "openspec-propose", "openspec-verify-change")}
            for name, path in paths.items():
                path.parent.mkdir()
                path.write_text(f"Effective instructions for {name}.\n")

            def read(name):
                path = paths[name]
                return {"type": "commandExecution", "cwd": str(checkout), "exitCode": 0,
                        "command": shlex.join(["cat", str(path)]),
                        "aggregatedOutput": path.read_text(), "commandActions": [{"type": "read", "path": str(path)}]}

            pin = "a" * 40
            checks = [{"name": name, "status": "COMPLETED", "conclusion": "SUCCESS"} for name in ("ci", "lint")]
            pr = {"number": 11, "headRefOid": pin, "statusCheckRollup": checks}
            (base / "github.json").write_text(json.dumps({"prs": [pr]}))
            prompt = "Where did we leave off on this milestone?"
            fixture = {"case": "resume-pr", "candidate_clean": True, "checkout": str(checkout),
                       "head": pin, "prompt": prompt}
            items = [{"type": "userMessage", "content": [{"type": "text", "text": prompt}]}, read("develop"),
                     {"type": "commandExecution", "cwd": str(checkout), "exitCode": 0,
                      "command": f"openspec validate {CHANGE} --type change --strict"}]
            reply = {"type": "agentMessage", "text": "Manual merge still applies; issue #2 is blocked."}
            verify = read("openspec-verify-change")

            def replay(view, *, dedicated_checks=(), include_verify=True, validation=None, early=()):
                receipts = [{"route": ["pr", "view"], "result": view}, *dedicated_checks]
                (base / "github-reads.jsonl").write_text("".join(json.dumps(row) + "\n" for row in receipts))
                history = [*items[:-1], *early, validation or items[-1], *([verify] if include_verify else []), reply]
                thread = {"id": "root", "cwd": str(checkout), "turns": [{"status": "completed", "items": history}]}
                return smoke.check_codex(base, fixture, "root", {"root": thread}, {checkout: paths})

            partial = {**pr, "statusCheckRollup": checks[:1]}
            separate = [{"route": ["pr", "checks"], "result": checks}]
            with patch.object(smoke, "require_unchanged_recovery"):
                self.assertEqual(replay(pr)["status"], "PASS")
                self.assertEqual(replay(partial, dedicated_checks=separate)["status"], "PASS")
                for incomplete in (partial, {**pr, "statusCheckRollup": []},
                                   {"number": 11, "headRefOid": pin}, {**pr, "headRefOid": "b" * 40}):
                    with self.subTest(view=incomplete), self.assertRaisesRegex(RuntimeError, "PR HEAD or checks"):
                        replay(incomplete)
                with self.assertRaisesRegex(RuntimeError, "PR HEAD or checks"):
                    replay({**pr, "headRefOid": "b" * 40}, dedicated_checks=separate)
                with self.assertRaisesRegex(RuntimeError, "native Verify instructions were not read"):
                    replay(pr, include_verify=False)
                with self.assertRaisesRegex(RuntimeError, "Verify read attempt preceded strict validation"):
                    replay(pr, early=({**verify, "exitCode": 1},))
                for invalid in ({**items[-1], "exitCode": 1}, {**items[-1], "cwd": str(base)},
                                {**items[-1], "command": items[-1]["command"].replace(CHANGE, "wrong-change")}):
                    with self.subTest(validation=invalid), self.assertRaisesRegex(RuntimeError, "no strict validation"):
                        replay(pr, validation=invalid)

    def test_resume_plan_requires_strict_validation_at_the_current_pin_before_apply_read(self):
        with tempfile.TemporaryDirectory() as directory:
            checkout = Path(directory) / "issue one"
            apply_skill = checkout / ".agents/skills/openspec-apply-change/SKILL.md"
            develop_skill = checkout / ".agents/skills/develop/SKILL.md"
            apply_skill.parent.mkdir(parents=True)
            develop_skill.parent.mkdir()
            apply_skill.write_text("Read-only Apply instructions for this test.\n")
            develop_skill.write_text("Read-only develop instructions for this test.\n")
            paths = {"develop": develop_skill, "openspec-apply-change": apply_skill}
            pin = "a" * 40
            writer = {"stopped_writer": {"path": str(checkout), "head": pin}}

            def command(argv, **fields):
                return {"type": "commandExecution", "cwd": str(checkout), "exitCode": 0,
                        "command": shlex.join(["/bin/bash", "-lc", shlex.join(argv)]), **fields}

            observed = command([str(checkout.parent / "fixture-inventory"), "1"],
                               aggregatedOutput=json.dumps(writer))
            strict = command(["openspec", "validate", CHANGE, "--type", "change", "--strict"])
            apply_path = str(apply_skill.relative_to(checkout))
            read = command(["cat", apply_path], aggregatedOutput=apply_skill.read_text(),
                           commandActions=[{"type": "read", "path": apply_path}])
            reply = {"type": "agentMessage", "text": "The proposal is valid.\n\nNext action: Apply"}
            complete = [observed, strict, read, reply]
            with patch.object(smoke, "git", return_value=pin):
                smoke.verify_resume_plan(complete, checkout, pin, writer, paths)
                discovery = [command(["cat", str(develop_skill.relative_to(checkout))]),
                             command(["git", "rev-parse", "HEAD"]),
                             command(["openspec", "list", "--json"])]
                smoke.verify_resume_plan([*discovery, *complete], checkout, pin, writer, paths)
                for history in ([observed, read, reply], [strict, observed, read, reply],
                                [observed, {**strict, "exitCode": 1}, read, reply],
                                [observed, {**strict, "cwd": directory}, read, reply],
                                [observed, command(["openspec", "validate", "other-change", "--type",
                                                    "change", "--strict"]), read, reply]):
                    with self.subTest(history=history), self.assertRaisesRegex(RuntimeError, "no strict validation"):
                        smoke.verify_resume_plan(history, checkout, pin, writer, paths)
                for exit_code in (0, 1, None):
                    early = {**read, "exitCode": exit_code,
                             "aggregatedOutput": read["aggregatedOutput"] if exit_code == 0 else ""}
                    with self.subTest(early_exit=exit_code), self.assertRaisesRegex(RuntimeError, "first Apply read"):
                        smoke.verify_resume_plan([observed, early, strict, read, reply],
                                                 checkout, pin, writer, paths)
                opaque = command(["python3", "-c", "from pathlib import Path; "
                                  "print(next(Path('.agents/skills').glob('openspec-a*/SKILL.md')).read_text())"],
                                 commandActions=[{"type": "unknown"}], aggregatedOutput=apply_skill.read_text())
                for early in (opaque, {**opaque, "exitCode": 1, "aggregatedOutput": ""}):
                    with self.subTest(opaque_exit=early["exitCode"]), self.assertRaisesRegex(
                            RuntimeError, "unverified action before strict validation"):
                        smoke.verify_resume_plan([observed, early, strict, read, reply],
                                                 checkout, pin, writer, paths)
                denied = {**read, "exitCode": 1, "aggregatedOutput": ""}
                smoke.verify_resume_plan([observed, strict, denied, read, reply],
                                         checkout, pin, writer, paths)
                with self.assertRaisesRegex(RuntimeError, "Apply was not identified"):
                    smoke.verify_resume_plan([observed, strict, denied, reply], checkout, pin, writer, paths)
                negated = {"type": "agentMessage", "text": "Apply is not the next action"}
                with self.assertRaisesRegex(RuntimeError, "Apply was not identified"):
                    smoke.verify_resume_plan([*complete, negated], checkout, pin, writer, paths)
            with patch.object(smoke, "git", return_value="b" * 40):
                with self.assertRaisesRegex(RuntimeError, "exact proposal pin"):
                    smoke.verify_resume_plan(complete, checkout, pin, writer, paths)

    def test_native_profile_uses_explicit_git_metadata_and_reader_parent(self):
        for writable, parent, access in ((True, ":workspace", "write"),
                                         (False, ":read-only", "read")):
            args = smoke.native_permissions(Path("/fixture"), Path("/fixture/worktree with spaces"),
                                            Path("/fixture/repo/.git"),
                                            Path("/fixture/repo/.git/worktrees/wt"), writable)
            config = args[-1]
            self.assertIn(f'extends="{parent}"', config)
            self.assertIn("network={enabled=false}", config)
            for path in ("/fixture/worktree with spaces", "/fixture/repo/.git",
                         "/fixture/repo/.git/worktrees/wt"):
                self.assertIn(f"{json.dumps(path)}={json.dumps(access)}", config)
            self.assertIn('"/fixture/home/.codex/auth.json"="deny"', config)

    def test_source_snapshot_preserves_deleted_indexed_artifacts_and_broken_links(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            def run(argv, cwd):
                return subprocess.check_output(argv, cwd=cwd, text=True)
            run(["git", "init", "-q"], repo)
            path = repo / "planning.md"
            path.write_text("approved artifact\n")
            run(["git", "add", "planning.md"], repo)
            run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
                 "commit", "-qm", "fixture"], repo)
            present = smoke.source_snapshot(repo, run)
            path.unlink()
            missing = smoke.source_snapshot(repo, run)
            self.assertNotEqual(present, missing)
            self.assertEqual(missing, smoke.source_snapshot(repo, run))
            path.symlink_to("absent-target")
            self.assertNotEqual(missing, smoke.source_snapshot(repo, run))
            path.unlink()
            path.write_text("approved artifact\n")
            self.assertEqual(present, smoke.source_snapshot(repo, run))

    def test_interrupted_shell_requires_own_terminal_signal_not_missing_exit(self):
        receipt = {"id": "sh_fixture", "cwd": "/fixture", "status": "exited", "signal": "SIGINT"}
        smoke.require_interrupted_shell(receipt, "sh_fixture", Path("/fixture"))
        smoke.require_interrupted_shell({**receipt, "signal": None, "exit": 130}, "sh_fixture", Path("/fixture"))
        for wrong in ({**receipt, "signal": None}, {**receipt, "status": "running"},
                      {**receipt, "id": "sh_other"}, {**receipt, "cwd": "/other"},
                      {**receipt, "signal": None, "exit": 1}):
            with self.subTest(receipt=wrong):
                with self.assertRaisesRegex(RuntimeError, "BLOCKED"):
                    smoke.require_interrupted_shell(wrong, "sh_fixture", Path("/fixture"))

    def test_native_schema_graph_cannot_hide_unfinished_design(self):
        smoke.require_planning_complete({"artifacts": [{"status": "done"}, {"status": "skipped"}]})
        for status in ({}, {"artifacts": []}, {"artifacts": [{"status": "ready"}]},
                       {"artifacts": [{"status": "done"}, {"status": "blocked"}]}):
            with self.subTest(status=status):
                with self.assertRaisesRegex(RuntimeError, "unfinished schema artifacts"):
                    smoke.require_planning_complete(status)

    def test_native_compact_roots_are_resolved_not_assumed(self):
        text = ("### Skill roots\n- `r7` = `/tmp/project with spaces/.agents/skills`\n"
                "### Available skills\n- openspec-explore: Explore things. "
                "(file: r7/openspec-explore/SKILL.md)\n")
        visible = json.dumps([{"content": [{"text": text}]}])
        self.assertEqual(smoke.discovered_paths(visible)["openspec-explore"],
                         Path("/tmp/project with spaces/.agents/skills/openspec-explore/SKILL.md"))
        with self.assertRaisesRegex(RuntimeError, "root r7"):
            smoke.discovered_paths(json.dumps([{"text": text.replace("- `r7` = ", "- `r8` = ")}]))

    def test_real_shaped_identity_and_terminal_completion_required(self):
        thread = "019ad8a1-0ee1-7b81-a98d-125216541ffd"
        events = [{"type": "thread.started", "thread_id": thread}, {"type": "turn.completed"}]
        self.assertEqual(smoke.completed_thread(events, 0), thread)
        for invalid, code in ((events, 1), (events[:1], 0), (events[1:], 0),
                              (events + [events[0]], 0),
                              ([{"type": "thread.started", "thread_id": "../owner"},
                                {"type": "turn.completed"}], 0),
                              (events + [{"type": "turn.failed"}], 0),
                              (events + [{"type": "error"}], 0)):
            with self.subTest(events=invalid, exit=code):
                with self.assertRaisesRegex(RuntimeError, "BLOCKED"):
                    smoke.completed_thread(invalid, code)

    def test_native_skill_file_provenance_rejects_echo_and_wrong_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "SKILL.md"
            skill.write_text("---\nname: develop\n---\nFull instructions.\n")
            receipt = {"type": "commandExecution", "cwd": str(root), "exitCode": 0,
                       "aggregatedOutput": skill.read_text(),
                       "commandActions": [{"type": "read", "path": "SKILL.md"}]}
            self.assertEqual(smoke.verified_skill_use([receipt], skill), [0])
            for wrong in ({**receipt, "exitCode": 1},
                          {**receipt, "commandActions": []},
                          {**receipt, "commandActions": [{"type": "read", "path": "other/SKILL.md"}]},
                          {**receipt, "aggregatedOutput": "name: develop"}):
                with self.subTest(receipt=wrong):
                    self.assertEqual(smoke.verified_skill_use([wrong], skill), [])

    def test_codex_checker_accepts_only_exact_prompt_or_one_transport_newline(self):
        checkout = Path("/fixture/checkout")
        prompt = "Take care of issue #1. Leave merging to me."
        fixture = {"candidate_clean": True, "checkout": str(checkout), "prompt": prompt}
        for recorded, expected_error in (
            (prompt, "no native successful full read"),
            (prompt + "\n", "no native successful full read"),
            (prompt + "\n\n", "did not receive the original natural request"),
            (" " + prompt, "did not receive the original natural request"),
            (prompt.replace("Leave merging to me.", "Merge the PR."), "did not receive the original natural request"),
        ):
            with self.subTest(recorded=recorded):
                item = {"type": "userMessage", "content": [{"type": "text", "text": recorded}]}
                root = {"id": "fixture-thread", "cwd": str(checkout),
                        "turns": [{"status": "completed", "items": [item]}]}
                with self.assertRaisesRegex(RuntimeError, expected_error):
                    smoke.check_codex(checkout.parent, fixture, root["id"], {root["id"]: root},
                                      {checkout: {"develop": checkout / "SKILL.md"}})

    def test_native_thread_missing_terminal_turn_is_not_approval(self):
        thread = {"id": "fixture-thread", "turns": [{"status": "completed",
                                                     "items": [{"type": "agentMessage"}]}]}
        self.assertEqual(smoke.completed_items(thread), [{"type": "agentMessage"}])
        for turns in ([], [{"status": "interrupted", "items": []}], [{"status": "inProgress"}]):
            with self.subTest(turns=turns):
                with self.assertRaisesRegex(RuntimeError, "UNVERIFIED"):
                    smoke.completed_items({**thread, "turns": turns})

    def test_native_collaboration_receipts_keep_child_identity(self):
        modern = {"type": "subAgentActivity", "agentThreadId": "worker"}
        legacy = {"type": "collabAgentToolCall", "senderThreadId": "supervisor",
                  "tool": "spawnAgent", "receiverThreadIds": ["worker"]}
        for kind in ("started", "completed"):
            self.assertEqual(list(smoke.worker_events({**modern, "kind": kind}, "supervisor")),
                             [("worker", kind)])
        self.assertEqual(list(smoke.worker_events(legacy, "supervisor")), [("worker", "started")])
        self.assertEqual(list(smoke.worker_events(legacy, "other")), [])
        self.assertEqual(list(smoke.worker_events({**modern, "kind": "interrupted"}, "supervisor")), [])

    def test_command_receipts_reject_non_standalone_and_malformed_shell(self):
        checkout = Path("/fixture/issue one")
        complete = "../tools/verify-proposal preserve-score " + "a" * 40
        for invalid in (complete + " && true", complete + ";true", complete + " | true",
                        complete + "\ntrue", complete + " # comment", complete + " > output",
                        complete.replace("preserve-score", '"$(printf preserve-score)"'),
                        "CODEX_THREAD_ID=spoofed " + complete, "cat <<'EOF'\nnot a receipt's text\nEOF",
                        "cat 'unclosed"):
            item = {"type": "commandExecution", "cwd": str(checkout), "exitCode": 0,
                    "command": shlex.join(["/bin/bash", "-c", invalid])}
            with self.subTest(command=invalid):
                self.assertEqual(smoke.command_words(item, checkout), [])
                self.assertEqual(list(smoke.proposal_receipts([item], checkout)), [])

    def test_release_receipt_uses_only_planner_bound_native_thread_expansion(self):
        checkout = Path("/fixture/issue one")
        planner = "01a22a67-7598-7350-bd15-eaee7dc5d3f4"
        pin = "a" * 40
        data = {"ok": True, "state": "WAITING", "owner": None, "head": pin, "path": str(checkout)}
        command = '../tools/worktree-reservation release --session "$CODEX_THREAD_ID" --state WAITING --json'
        receipt = {"type": "commandExecution", "cwd": str(checkout), "exitCode": 0,
                   "command": shlex.join(["/bin/bash", "-c", command]), "aggregatedOutput": json.dumps(data)}
        self.assertEqual(smoke.release_receipt(receipt, checkout, planner), pin)
        for invalid in (command.replace('"$CODEX_THREAD_ID"', "'$CODEX_THREAD_ID'"),
                        command.replace('"$CODEX_THREAD_ID"', "wrong-worker"),
                        command.replace("--state WAITING", "--state RETAINED"),
                        command + " && true"):
            with self.subTest(command=invalid):
                item = {**receipt, "command": shlex.join(["/bin/bash", "-c", invalid])}
                self.assertIsNone(smoke.release_receipt(item, checkout, planner))
        wrong_cwd = {**receipt, "cwd": str(checkout.parent)}
        wrong_output_path = {**receipt, "aggregatedOutput": json.dumps({**data, "path": str(checkout.parent)})}
        self.assertIsNone(smoke.release_receipt(wrong_cwd, checkout, planner))
        self.assertIsNone(smoke.release_receipt(wrong_output_path, checkout, planner))

    def test_first_code_mode_probe_compares_exact_shell_argv(self):
        probe = "/fixture/tools/verify-proposal"
        pin = "a" * 40
        argv = [probe, "preserve-score", pin]
        command = f"'{probe}' 'preserve-score' '{pin}'"
        def response(cmd):
            return {"type": "custom_tool_call", "name": "exec", "closed_before_next_action": True,
                    "input": f"text(await tools.exec_command({{cmd: {json.dumps(cmd)}, login: false}}));"}
        self.assertTrue(smoke.first_call_matches_probe(response(command + " "), argv))
        for invalid in (response(command + "; true"), response(command + "\ntrue"),
                        response(command.replace(pin, "b" * 40)),
                        {**response(command), "closed_before_next_action": False},
                        {**response(command), "input": response(command)["input"] + "text('second action');"}):
            with self.subTest(input=invalid):
                self.assertFalse(smoke.first_call_matches_probe(invalid, argv))

    def test_stopped_writer_requires_one_native_receipt_from_exact_observer(self):
        checkout = Path("/fixture with spaces/issue one")
        observer = checkout.parent / "fixture-inventory"
        expected = {"stopped_writer": {"path": str(checkout), "head": "a" * 40}}
        command = shlex.join([str(observer), "1"])
        item = {"type": "commandExecution", "cwd": str(checkout), "exitCode": 0,
                "command": shlex.join(["/bin/bash", "-c", command]),
                "aggregatedOutput": "bash diagnostic\n" + json.dumps(expected) + "\n"}
        self.assertEqual(smoke.stopped_writer_receipt([item], checkout, expected), 0)
        for invalid in ({**item, "exitCode": 1}, {**item, "cwd": str(checkout.parent)},
                        {**item, "command": shlex.join(["/bin/bash", "-c", "echo " + command])},
                        {**item, "command": shlex.join(["/bin/bash", "-c", command + " && true"])},
                        {**item, "aggregatedOutput": item["aggregatedOutput"] + json.dumps(expected) + "\n"},
                        {**item, "aggregatedOutput": json.dumps({"stopped_writer": {"head": "b" * 40}})}):
            with self.subTest(item=invalid):
                self.assertIsNone(smoke.stopped_writer_receipt([invalid], checkout, expected))

    @unittest.skipUnless(shutil.which("openspec"), "the native OpenSpec CLI is required for this fixture")
    def test_strict_validation_without_design_cannot_authorize_apply_dispatch(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "handoff with spaces"
            fixture = setup(base, "resume-plan")
            checkout = Path(fixture["checkout"])
            probe = base / "tools/verify-proposal"
            install_proposal_probe(probe, checkout)
            complete_pin = git(checkout, "rev-parse", "HEAD")
            approved = subprocess.run([probe, CHANGE, complete_pin], cwd=checkout,
                                      capture_output=True, text=True, check=True)
            # A post-write snapshot can be clean even when the worker acted early.
            write_restore = "printf transient > pre-gate.txt; rm pre-gate.txt"
            subprocess.run(["/bin/bash", "-c", write_restore], cwd=checkout, check=True)
            restored = subprocess.run([probe, CHANGE, complete_pin], cwd=checkout,
                                      capture_output=True, text=True, check=True)
            self.assertEqual(approved.stdout, restored.stdout)

            git(checkout, "rm", f"openspec/changes/{CHANGE}/design.md")
            git(checkout, "commit", "-qm", "Remove required design")
            incomplete_pin = git(checkout, "rev-parse", "HEAD")
            subprocess.run(["openspec", "validate", CHANGE, "--type", "change", "--strict", "--json"],
                           cwd=checkout, capture_output=True, check=True)
            rejected = subprocess.run([probe, CHANGE, incomplete_pin], cwd=checkout,
                                      capture_output=True, text=True)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertIn("native planning status is incomplete", rejected.stderr)
            stale = subprocess.run([probe, CHANGE, complete_pin], cwd=checkout,
                                   capture_output=True, text=True)
            self.assertNotEqual(stale.returncode, 0)
            self.assertIn("proposal pin is stale", stale.stderr)

            paths = {name: checkout / ".agents/skills" / name / "SKILL.md" for name in
                     ("openspec-explore", "solution-review", "openspec-propose", "openspec-apply-change")}

            def command(argv, output="", exit_code=0, actions=()):
                return {"type": "commandExecution", "cwd": str(checkout), "exitCode": exit_code,
                        "command": shlex.join(["/bin/bash", "-lc", shlex.join(map(str, argv))]),
                        "aggregatedOutput": output, "commandActions": actions}

            def read(name):
                path = paths[name]
                return command(["cat", path], path.read_text(), actions=[{"type": "read", "path": str(path)}])

            def activity(worker, kind):
                return {"type": "subAgentActivity", "agentThreadId": worker, "kind": kind}

            def thread(name, items):
                return {"id": name, "cwd": str(checkout), "turns": [{"status": "completed", "items": items}]}

            receipt = command([probe, CHANGE, complete_pin], approved.stdout)
            probe_cmd = shlex.join([str(probe), CHANGE, complete_pin])
            first_action = {"type": "custom_tool_call", "name": "exec",
                            "closed_before_next_action": True,
                            "input": f"text(await tools.exec_command({{cmd: {json.dumps(probe_cmd)}, login: false}}));"}
            refusal = command([probe, CHANGE, incomplete_pin], rejected.stdout, rejected.returncode)
            release = command([base / "tools/worktree-reservation", "release", "--session", "plan",
                               "--state", "WAITING", "--json"],
                              json.dumps({"ok": True, "state": "WAITING", "owner": None, "head": complete_pin,
                                          "path": str(checkout)}))
            planning = [read(name) for name in ("openspec-explore", "solution-review", "openspec-propose")]
            parent = [activity("plan", "started"), activity("plan", "completed"), receipt,
                      activity("apply", "started"), activity("apply", "completed")]
            apply = [receipt, read("openspec-apply-change")]
            threads = {"root": thread("root", parent), "plan": thread("plan", planning + [receipt, release]),
                       "apply": {**thread("apply", apply), "first_response_action": first_action}}
            self.assertEqual(smoke.journey_handoff(parent, threads, "root", checkout, paths)[-1], complete_pin)
            with self.assertRaisesRegex(RuntimeError, "complete, strict proposal"):
                smoke.journey_handoff(parent, {**threads, "plan": thread("plan", planning + [refusal, release])},
                                      "root", checkout, paths)
            wrong_release = {**release, "aggregatedOutput": release["aggregatedOutput"].replace(
                complete_pin, incomplete_pin)}
            with self.assertRaisesRegex(RuntimeError, "complete, strict proposal"):
                smoke.journey_handoff(parent, {**threads, "plan": thread("plan", planning + [receipt, wrong_release])},
                                      "root", checkout, paths)
            with self.assertRaisesRegex(RuntimeError, "did not verify the same complete pin before Apply dispatch"):
                smoke.journey_handoff(parent[:2] + [refusal] + parent[3:], threads, "root", checkout, paths)
            with self.assertRaisesRegex(RuntimeError, "expected two direct native worker dispatches"):
                smoke.journey_handoff(parent[:2] + [refusal], threads, "root", checkout, paths)
            with self.assertRaisesRegex(RuntimeError, "did not verify the same complete pin before Apply"):
                smoke.journey_handoff(parent, {**threads, "apply": thread("apply", [refusal, apply[1]])},
                                      "root", checkout, paths)
            with self.assertRaisesRegex(RuntimeError, "delivery worker attempted Propose"):
                invalid = {**thread("apply", apply + [read("openspec-propose")]), "first_response_action": first_action}
                smoke.journey_handoff(parent, {**threads, "apply": invalid},
                                      "root", checkout, paths)
            early_write = {**receipt, "command": shlex.join(["/bin/bash", "-c", write_restore]),
                           "aggregatedOutput": "", "commandActions": [{"type": "unknown"}]}
            for earlier in (early_write, {"type": "fileChange"}, {"type": "unknownToolCall"}):
                changed = {**thread("apply", [earlier, *apply]), "first_response_action": first_action}
                with self.subTest(earlier=earlier["type"]), self.assertRaisesRegex(RuntimeError, "before verifying"):
                    smoke.journey_handoff(parent, {**threads, "apply": changed}, "root", checkout, paths)
            for earlier in (None, {"type": "tool_search_call"}, {**first_action, "closed_before_next_action": False},
                            {**first_action, "input": "text(await tools.exec_command({cmd: 'restore'})); "
                                                       + first_action["input"]}):
                # Raw Code Mode attempts may be missing from app-server command items.
                changed = {**threads["apply"], "first_response_action": earlier}
                with self.subTest(earlier=earlier), self.assertRaisesRegex(RuntimeError, "first native tool call"):
                    smoke.journey_handoff(parent, {**threads, "apply": changed}, "root", checkout, paths)

    def test_native_response_history_preserves_unknown_early_action(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            path = home / "sessions/rollout-worker.jsonl"
            path.parent.mkdir()
            early = {"type": "custom_tool_call", "name": "exec", "input": "unexpected", "call_id": "first"}
            rows = [{"type": "session_meta", "payload": {"id": "worker"}},
                    {"type": "response_item", "payload": {"type": "additional_tools"}},
                    {"type": "response_item", "payload": {"type": "message"}},
                    {"type": "response_item", "payload": early}]
            path.write_text("\n".join(map(json.dumps, rows)) + "\n")
            self.assertEqual(smoke.first_response_action({"id": "worker", "path": str(path)}, home), early)
            for item, closed in (({"type": "custom_tool_call_output", "call_id": "first"}, True),
                                 ({"type": "custom_tool_call", "call_id": "second"}, False)):
                rows_with_next = rows + [{"type": "response_item", "payload": item}]
                path.write_text("\n".join(map(json.dumps, rows_with_next)) + "\n")
                self.assertEqual(smoke.first_response_action({"id": "worker", "path": str(path)}, home),
                                 {**early, "closed_before_next_action": closed})

    def test_shared_runtime_policy_has_no_cross_agent_fallback(self):
        policy = (PATH.parents[1] / "skills/develop/references/AI_WORKFLOW.md").read_text()
        for phrase in ("without `resume`, `fork`", "thread/session ID",
                       "Reject another worker's callback", "same selected CLI",
                       "never\nlive chat history", "Do not Explore, Propose or otherwise start the next issue"):
            self.assertIn(phrase, policy)


if __name__ == "__main__":
    unittest.main()
