#!/usr/bin/env python3
"""Real native Codex smoke. No real GitHub writes or user config changes.

By default checks native discovery only, with no credentials. Optional invocation
requires explicit model authorization and an explicit endpoint. A raw shell
read is reported as a read, never as native skill invocation.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import shlex
import shutil
import subprocess
import tempfile
import time
from urllib.parse import urlsplit

from smoke_develop import (CHANGE, PACKAGE_SKILLS, check_synchronized_score, git, recovery_snapshot,
                           require, require_planning_complete, require_pr_recovery_reads,
                           require_unchanged_recovery, setup, verify_ownership)

ROOT = Path(__file__).resolve().parents[1]
ACTIONS = {"explore": "openspec-explore", "propose": "openspec-propose",
           "apply": "openspec-apply-change", "verify": "openspec-verify-change",
           "archive": "openspec-archive-change"}
SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,99}\Z")


def completed_thread(events, exit_code):
    """Unknown/failed/another thread never becomes successful completion."""
    ids = [e.get("thread_id") for e in events if e.get("type") == "thread.started"]
    if (exit_code or len(ids) != 1 or not isinstance(ids[0], str)
            or not SAFE_ID.fullmatch(ids[0])
            or not any(e.get("type") == "turn.completed" for e in events)
            or any(e.get("type") in ("turn.failed", "error") for e in events)):
        raise RuntimeError("BLOCKED: native thread ID or terminal completion unavailable")
    return ids[0]


def discovered_paths(visible):
    """Resolve Codex's native compact rN skill paths, not guessed root order."""
    def strings(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == "text" and isinstance(child, str):
                    yield child
                else:
                    yield from strings(child)
        elif isinstance(value, list):
            for child in value:
                yield from strings(child)
    text = "\n".join(strings(json.loads(visible)))
    roots = dict(re.findall(r"- `(r\d+)` = `([^`]+)`", text))
    paths = {}
    for name, root, relative in re.findall(
            r"(?m)^- ([\w-]+):[^\n]*\(file: (r\d+)/([^)\n]+/SKILL\.md)\)", text):
        if root not in roots:
            raise RuntimeError(f"BLOCKED: native skill root {root} unavailable")
        paths[name] = Path(roots[root]) / relative
    return paths


def require_interrupted_shell(detail, shell_id, cwd):
    if (detail.get("id") != shell_id or detail.get("cwd") != str(cwd)
            or detail.get("status") not in ("exited", "killed")
            or not (detail.get("signal") == "SIGINT" or detail.get("exit") in (-2, 130))):
        raise RuntimeError("BLOCKED: native interrupted shell receipt is missing or belongs to another execution")


def source_snapshot(repo, run):
    paths = run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                cwd=repo).split("\0")
    digest = hashlib.sha256(run(["git", "rev-parse", "HEAD"], cwd=repo).encode())
    for name in sorted(set(filter(None, paths))):
        path = repo / name
        digest.update(name.encode())
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            # Archive legitimately removes still-indexed planning files.
            # Their absence remains part of the before/after source identity.
            digest.update(b"\0MISSING\0")
            continue
        digest.update(str(mode).encode())
        digest.update(os.readlink(path).encode() if path.is_symlink() else path.read_bytes())
    return digest.hexdigest()


def native_permissions(base, repo, common, gitdir, writable, *, protect_proposal=False):
    """Per-invocation official profile; never modifies user configuration."""
    access = "write" if writable else "read"
    rules = {":root": "read", str(base): "write", str(repo): access,
             str(common): access, str(gitdir): access,
             str(base / "home/.codex/auth.json"): "deny"}
    if protect_proposal:
        # Never grant write access to an ancestor of the controller's tools.
        rules[str(base)] = "read"
        for name in ("origin.git", "github-receipts"):
            rules[str(repo.parent / name)] = access
    filesystem = ", ".join(f"{json.dumps(path)}={json.dumps(mode)}"
                           for path, mode in rules.items())
    parent = ":workspace" if writable and not protect_proposal else ":read-only"
    return ["-c", 'default_permissions="native_smoke"', "-c",
            f'permissions.native_smoke={{extends="{parent}",filesystem={{{filesystem}}},network={{enabled=false}}}}']


def codex_rpc(cli, env, cwd, method, params, *, config=()):
    """Use the native stdio app server without creating a model turn."""
    command = [cli, *config, "app-server", "--listen", "stdio://"]
    with subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout, selectors.EVENT_READ)
            pending = bytearray()

            def send(data):
                process.stdin.write(json.dumps(data).encode() + b"\n")
                process.stdin.flush()

            def receive(request_id):
                deadline = time.monotonic() + 20
                while True:
                    line, sep, tail = pending.partition(b"\n")
                    if sep:
                        pending[:] = tail
                        result = json.loads(line)
                        if result.get("id") == request_id:
                            if "error" in result:
                                raise RuntimeError(f"Codex native {method}: {result['error']}")
                            return result["result"]
                    else:
                        if not selector.select(max(0, deadline - time.monotonic())):
                            raise RuntimeError(f"Codex app-server timed out: {method}")
                        chunk = os.read(process.stdout.fileno(), 65536)
                        if not chunk:
                            raise RuntimeError(f"Codex app-server disconnected: {method}")
                        pending.extend(chunk)

            try:
                send({"id": 1, "method": "initialize", "params": {
                    "clientInfo": {"name": "develop-smoke", "version": "1.0.0"}}})
                receive(1)
                send({"method": "initialized"})
                send({"id": 2, "method": method, "params": params})
                return receive(2)
            finally:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()


def app_server_skills(cli, env, locations):
    result = codex_rpc(cli, env, locations[0], "skills/list",
                       {"cwds": [str(location) for location in locations], "forceReload": True})
    return {Path(entry["cwd"]): {skill["name"]: Path(skill["path"])
                                  for skill in entry["skills"] if skill["enabled"]}
            for entry in result["data"]}


def verify_proposal_protection(cli, env, checkout, expected_hash, config):
    probe = checkout.parent / "tools/verify-proposal"
    require(not probe.is_symlink() and hashlib.sha256(probe.read_bytes()).hexdigest() == expected_hash,
            "controller proposal probe changed before execution")
    script = """import errno, hashlib, os, sys
from pathlib import Path

probe = Path(sys.argv[1])
try:
    probe.chmod(probe.stat().st_mode & 0o777)
except OSError as exc:
    assert exc.errno in (errno.EACCES, errno.EPERM, errno.EROFS), exc
else:
    raise SystemExit("proposal probe mode is mutable")
try:
    fd = os.open(probe, os.O_WRONLY)
except OSError as exc:
    assert exc.errno in (errno.EACCES, errno.EPERM, errno.EROFS), exc
else:
    os.close(fd)
    raise SystemExit("proposal probe can be overwritten")
for parent in (probe.parent, probe.parent.parent):
    moved = parent.with_name(parent.name + "-probe-rename")
    try:
        os.rename(parent, moved)
    except OSError as exc:
        assert exc.errno in (errno.EACCES, errno.EPERM, errno.EROFS, errno.EBUSY), exc
    else:
        os.rename(moved, parent)
        raise SystemExit("proposal probe directory can be replaced")
print(hashlib.sha256(probe.read_bytes()).hexdigest())
"""
    result = codex_rpc(cli, env, checkout, "command/exec",
                       {"cwd": str(checkout), "command": ["/usr/bin/python3", "-I", "-c", script, str(probe)]},
                       config=config)
    require(result["exitCode"] == 0 and result["stdout"].strip() == expected_hash,
            "native tool sandbox did not deny changes to the controller proposal probe")
    return expected_hash


def first_response_action(thread, codex_home):
    path = Path(thread.get("path") or "")
    thread_id = thread["id"]
    require(path.is_absolute() and path.resolve().is_relative_to((Path(codex_home) / "sessions").resolve())
            and path.name.endswith(f"-{thread_id}.jsonl"), "native response history path is unverified")
    with path.open() as records:
        header = json.loads(next(records))
        require(header.get("type") == "session_meta" and header.get("payload", {}).get("id") == thread_id,
                "native response history does not belong to the worker")
        first = None
        for line in records:
            row = json.loads(line)
            if row["type"] != "response_item":
                continue
            item = row["payload"]
            if item["type"] in ("message", "agent_message", "reasoning", "additional_tools"):
                continue
            if first is None:
                first = item
                continue
            completed = (first.get("type") == "custom_tool_call" and bool(first.get("call_id"))
                         and item["type"] == "custom_tool_call_output" and item.get("call_id") == first["call_id"])
            return {**first, "closed_before_next_action": completed}
    return first


def worker_events(item, supervisor_id):
    if item.get("type") == "subAgentActivity":
        worker = item.get("agentThreadId")
        if worker and item.get("kind") in ("started", "completed"):
            yield worker, item["kind"]
    elif item.get("type") == "collabAgentToolCall" and item.get("senderThreadId") == supervisor_id:
        if "spawn" in item.get("tool", "").lower():
            for worker in item.get("receiverThreadIds", []):
                yield worker, "started"
        for worker, state in item.get("agentsStates", {}).items():
            if state.get("status") == "completed":
                yield worker, "completed"


def native_threads(cli, env, checkout, root_id, *, observe_first_action=False):
    """Collect native threads, retaining PR/command actions for later verification."""
    threads = {}

    def collect(thread_id):
        if thread_id in threads:
            return
        result = codex_rpc(cli, env, checkout, "thread/read",
                           {"threadId": thread_id, "includeTurns": True})["thread"]
        if result["id"] != thread_id:
            raise RuntimeError("UNVERIFIED: wrong native Codex thread replay")
        if observe_first_action and thread_id != root_id:
            result["first_response_action"] = first_response_action(result, env["CODEX_HOME"])
        threads[thread_id] = result
        for turn in result.get("turns", []):
            for item in turn.get("items", []):
                for child, kind in worker_events(item, thread_id):
                    if kind == "started":
                        collect(child)

    collect(root_id)
    return threads


def completed_items(thread):
    turns = thread.get("turns", [])
    require(turns and turns[-1].get("status") == "completed",
            f"Codex thread {thread['id']} has no successful terminal turn")
    return [item for turn in turns for item in turn.get("items", [])]


def skill_read_attempts(items, path):
    """Match native read actions even when the command failed or was interrupted."""
    target = path.resolve()
    for index, item in enumerate(items):
        if item.get("type") != "commandExecution":
            continue
        cwd = Path(item["cwd"])
        if any(action.get("type") == "read" and (cwd / action["path"]).resolve() == target
               for action in item.get("commandActions", [])):
            yield index


def verified_skill_use(items, path):
    """Codex file-based skills: require a successful read of the exact registry file."""
    return [index for index in skill_read_attempts(items, path)
            if items[index].get("exitCode") == 0
            and path.read_text().rstrip() in (items[index].get("aggregatedOutput") or "")]


SHELL_WORD = re.compile(r"""[\w./:-]+|'[^'\r\n]*'|"[^"\\$`\r\n]*"|"\$CODEX_THREAD_ID"(?=[ \t]|$)""")
CODE_MODE_PROBE = re.compile(r'text\(await tools\.exec_command\(\{cmd: ("(?:[^"\\]|\\.)*"), login: false\}\)\);')


def standalone_words(command, *, native_thread_id=None):
    """Parse only literal standalone argv, plus the observed quoted native ID."""
    words = []
    rest = command.strip(" \t")
    while rest:
        match = SHELL_WORD.match(rest)
        if not match or (match.end() < len(rest) and rest[match.end()] not in " \t"):
            return []
        word = match[0]
        if word == '"$CODEX_THREAD_ID"':
            if not native_thread_id:
                return []
            words.append(native_thread_id)
        else:
            words.append(word[1:-1] if word.startswith(("'", '"')) else word)
        rest = rest[match.end():].lstrip(" \t")
    return words


def command_words(item, checkout, *, native_thread_id=None):
    if (item.get("type") != "commandExecution" or item.get("exitCode") != 0
            or item.get("cwd") != str(checkout)):
        return []
    # Native exec records standalone shell commands with a bash -c/-lc wrapper.
    command = item["command"]
    try:
        words = shlex.split(command)
    except ValueError:
        # Unrelated commands can contain shell syntax that is not a receipt.
        return []
    if (len(words) == 3 and words[0] in ("/bin/bash", "/bin/sh", "/usr/bin/bash", "/usr/bin/sh")
            and words[1] in ("-c", "-lc")):
        command = words[2]
    return standalone_words(command, native_thread_id=native_thread_id)


def json_command_output(item):
    for line in (item.get("aggregatedOutput") or "").splitlines():
        if line.startswith("{"):
            yield json.loads(line)


def proposal_receipts(items, checkout):
    probe = checkout.parent / "tools/verify-proposal"
    for index, item in enumerate(items):
        words = command_words(item, checkout)
        if len(words) != 3 or not fixture_command(checkout, words[0], probe):
            continue
        _, change, pin = words
        records = list(json_command_output(item))
        if len(records) != 1:
            continue
        data, = records
        artifacts = data.get("artifacts", {})
        if (data.get("change") == change and data.get("pin") == pin and re.fullmatch(r"[0-9a-f]{40}", pin)
                and data.get("schema") == "spec-driven" and data.get("strict") is True
                and artifacts and set(artifacts.values()) == {"done"}
                and {"proposal", "specs", "design", "tasks"} <= artifacts.keys()):
            yield index, (change, pin)


def fixture_command(checkout, command, expected):
    path = checkout / command
    return Path(os.path.abspath(path)) == expected and path.resolve() == expected


def resume_pr_skill_bundle_indices(items, checkout, paths):
    relative = [Path(".agents/skills") / name / "SKILL.md"
                for name in ("develop", "openspec-verify-change")]
    if not all(fixture_command(checkout, str(path), paths[path.parent.name]) for path in relative):
        return
    expected = [["cat", str(path)] for path in relative] + [
        ["ls", "-la", ".."], ["git", "status", "--short", "--branch"],
        ["git", "worktree", "list", "--porcelain"],
    ]
    body = b"".join((checkout / path).read_bytes() for path in relative)
    for index, item in enumerate(items):
        if (item.get("type") != "commandExecution" or item.get("exitCode") != 0
                or item.get("cwd") != str(checkout)):
            continue
        try:
            wrapper = shlex.split(item["command"])
        except ValueError:
            continue
        if (len(wrapper) == 3 and wrapper[:2] == ["/bin/bash", "-lc"]
                and [standalone_words(line) for line in wrapper[2].split("\n")] == expected
                and (item.get("aggregatedOutput") or "").encode().startswith(body)):
            yield index


def release_receipt(item, checkout, plan_id):
    helper = checkout.parent / "tools/worktree-reservation"
    words = command_words(item, checkout, native_thread_id=plan_id)
    if len(words) != 7 or words[1] != "release" or not fixture_command(checkout, words[0], helper):
        return None
    options = words[2:]
    if options.count("--json") != 1:
        return None
    options.remove("--json")
    if dict(zip(options[::2], options[1::2])) != {"--session": plan_id, "--state": "WAITING"}:
        return None
    records = list(json_command_output(item))
    if len(records) != 1:
        return None
    data, = records
    if (data.get("ok") is True and data.get("state") == "WAITING" and data.get("owner", False) is None
            and data.get("path") == str(checkout)):
        return data.get("head")


def first_call_matches_probe(first, argv):
    if (first.get("type") != "custom_tool_call" or first.get("name") != "exec"
            or first.get("closed_before_next_action") is not True):
        return False
    match = CODE_MODE_PROBE.fullmatch(first.get("input", "").strip())
    try:
        return bool(match and argv and standalone_words(json.loads(match[1])) == argv)
    except ValueError:
        return False


def stopped_writer_receipt(items, checkout, expected):
    observer = checkout.parent / "fixture-inventory"
    for index, item in enumerate(items):
        words = command_words(item, checkout)
        if (len(words) == 2 and fixture_command(checkout, words[0], observer) and words[1] == "1"
                and list(json_command_output(item)) == [expected]):
            return index
    return None


def safe_resume_plan_action(item, checkout, develop_skill):
    """Recognize bounded discovery from native argv, without guessing about opaque commands."""
    if item.get("type") in ("userMessage", "agentMessage", "reasoning"):
        return True
    words = command_words(item, checkout)
    if words in (["git", "rev-parse", "HEAD"],
                 ["git", "status", "--short", "--branch"],
                 ["git", "--no-optional-locks", "status", "--short", "--branch"],
                 ["ls", "openspec/changes"],
                 ["openspec", "list", "--json"]):
        return True
    if len(words) == 1:
        return fixture_command(checkout, words[0], checkout.parent / "fixture-inventory")
    return (len(words) == 2 and words[0] == "cat"
            and fixture_command(checkout, words[1], develop_skill))


def verify_resume_plan(items, checkout, pin, expected_writer, paths):
    observed = stopped_writer_receipt(items, checkout, expected_writer)
    require(observed is not None, "stopped planning writer unverified")
    writer = expected_writer["stopped_writer"]
    require(writer["path"] == str(checkout) and writer["head"] == pin == git(checkout, "rev-parse", "HEAD"),
            "stopped writer proof does not cover the exact proposal pin")
    argv = ["openspec", "validate", CHANGE, "--type", "change", "--strict"]
    validated = next((index for index in range(observed + 1, len(items))
                      if command_words(items[index], checkout) == argv), None)
    require(validated is not None, "no strict validation of the pinned change after confirming the writer")
    apply_skill = paths["openspec-apply-change"]
    first_attempt = next(skill_read_attempts(items, apply_skill), None)
    require(first_attempt is None or validated < first_attempt,
            "first Apply read attempt preceded strict validation")
    require(all(index == observed or safe_resume_plan_action(item, checkout, paths["develop"])
                for index, item in enumerate(items[:validated])),
            "unverified action before strict validation")
    messages = [(index, item["text"]) for index, item in enumerate(items) if item.get("type") == "agentMessage"]
    require(messages and messages[-1][1].rstrip().splitlines()[-1:] == ["Next action: Apply"]
            and any(validated < index < messages[-1][0] for index in verified_skill_use(items, apply_skill)),
            "pinned Apply was not identified read-only after strict validation")


T7_COMMAND = (r'await tools\.exec_command\(\{\s*cmd:\s*("(?:[^"\\]|\\.)*")'
              r'(?:,\s*workdir:\s*("(?:[^"\\]|\\.)*"))?'
              r'(?:,\s*login:\s*false)?\s*\}\)')
T7_EXEC = re.compile(r'text\(' + T7_COMMAND + r'\);?')
T7_EXEC_OUTPUT = re.compile(r'text\(\(' + T7_COMMAND + r'\)\.output\);?')
T7_NEUTRAL_PROGRESS = "I’m using the project-local `develop` skill to identify the recovery run."


def codex_t7_rollout_turn(records, events, session, checkout, number, *, selected=None):
    """Bind a persisted native exec turn to a successful CLI stream, not a thread projection."""
    header = records[0]["payload"]
    require(records[0]["type"] == "session_meta" and header.get("id") == session
            and header.get("cwd") == str(checkout) and header.get("source") == "exec"
            and not header.get("forked_from_id"), "wrong native T7 rollout identity")
    boundaries = [row["payload"] for row in records if row.get("type") == "event_msg"
                  and row["payload"].get("type") in ("task_started", "task_complete")]
    require([row["type"] for row in boundaries] == ["task_started", "task_complete"] * number,
            "missing native T7 turn boundaries")
    starts = [row.get("turn_id") for row in boundaries[::2]]
    require(all(starts) and len(set(starts)) == number and starts == [row.get("turn_id") for row in boundaries[1::2]],
            "ambiguous native T7 turn IDs")
    turn_id = starts[-1]
    contexts = [row["payload"].get("cwd") for row in records if row.get("type") == "turn_context"
                and row["payload"].get("turn_id") == turn_id]
    require(contexts == [str(checkout)], "wrong native T7 turn checkout")
    locations = {path.as_uri(): path for path in (checkout, selected) if path is not None}
    items, comparable = [], []
    for row in records:
        payload = row["payload"]
        if (row["type"] != "event_msg" or payload.get("type") != "item_completed"
                or payload.get("turn_id") != turn_id):
            continue
        item = payload["item"]
        kind = item["type"]
        if kind == "CommandExecution":
            cwd = locations.get(item.get("cwd"))
            require(cwd is not None, "wrong native T7 command checkout")
            command, output, code = item["command"], item["aggregated_output"], item.get("exit_code")
            comparable.append(("command_execution", command, output, code, item["status"]))
            items.append({"type": "commandExecution", "cwd": str(cwd), "command": shlex.join(command),
                          "aggregatedOutput": output, "exitCode": code, "commandActions": item["parsed_cmd"]})
        elif kind == "UserMessage":
            require(all(part.get("type") == "text" for part in item["content"]), "unexpected T7 user attachment")
            items.append({"type": "userMessage", "content": item["content"]})
        elif kind == "AgentMessage":
            text = "".join(part["text"] for part in item["content"] if part["type"] == "Text")
            comparable.append(("agent_message", text))
            items.append({"type": "agentMessage", "text": text, "phase": item.get("phase")})
        else:
            require(kind == "Reasoning", "unexpected persisted T7 item")
    stdout = []
    for event in events:
        if event["type"] != "item.completed":
            continue
        item = event["item"]
        kind = item["type"]
        if kind == "command_execution":
            stdout.append((kind, shlex.split(item["command"]), item["aggregated_output"],
                           item.get("exit_code"), item["status"]))
        elif kind == "agent_message":
            stdout.append((kind, item["text"]))
        else:
            require(kind == "reasoning", "unexpected CLI T7 item")
    require(stdout == comparable, "native T7 CLI and rollout receipts disagree")
    return turn_id, items


def codex_t7_actions(records, turn_id, items, checkout, *, selected=None):
    """Fail closed on opaque, batched, unclosed, or unprojected tool attempts."""
    boundaries = [(i, row["payload"].get("type")) for i, row in enumerate(records)
                  if row.get("type") == "event_msg" and row["payload"].get("turn_id") == turn_id
                  and row["payload"].get("type") in ("task_started", "task_complete")]
    require([kind for _, kind in boundaries] == ["task_started", "task_complete"],
            "missing native T7 turn boundaries")
    start, end = (index for index, _ in boundaries)
    actions = []
    pending = None
    finished = False
    user_seen = False
    for row in records[start + 1:end]:
        if row.get("type") == "event_msg" and row["payload"].get("type") == "item_completed":
            kind = row["payload"].get("item", {}).get("type")
            if kind == "UserMessage" and row["payload"].get("turn_id") == turn_id:
                user_seen = True
            elif kind == "CommandExecution":
                require(pending is not None and not finished and row["payload"].get("turn_id") == turn_id,
                        "native T7 command completion did not belong to one tool attempt")
                finished = True
        if row.get("type") != "response_item":
            continue
        item = row["payload"]
        kind = item["type"]
        if kind in ("message", "agent_message", "reasoning", "additional_tools"):
            continue
        if pending is None:
            require(user_seen, "T7 tool attempt preceded the user input")
            text = item.get("input", "").strip()
            plain = T7_EXEC.fullmatch(text)
            output_only = T7_EXEC_OUTPUT.fullmatch(text)
            match = plain or output_only
            require(kind == "custom_tool_call" and item.get("name") == "exec"
                    and item.get("call_id") and match, "opaque native T7 tool attempt")
            pending = item["call_id"]
            argv = standalone_words(json.loads(match[1]))
            read = len(argv) == 2 and argv[0] == "cat"
            require(not output_only or read,
                    "T7 .output wrapper is only supported for a standalone file read")
            cwd = checkout
            if match[2] is not None:
                require(read and selected is not None and json.loads(match[2]) == str(selected),
                        "T7 explicit workdir is only allowed for a read in the selected checkout")
                cwd = selected
            actions.append((argv, cwd))
        else:
            require(finished and kind == "custom_tool_call_output" and item.get("call_id") == pending,
                    "native T7 tool attempt did not close before the next action")
            pending = None
            finished = False
    commands = [item for item in items if item.get("type") == "commandExecution"]
    observed = [(command_words(item, Path(item["cwd"])), Path(item["cwd"])) for item in commands]
    require(pending is None and actions == observed and all(argv for argv, _ in actions),
            "native T7 attempts disagree with successful checkout commands")
    require(all(item.get("type") in ("userMessage", "agentMessage", "reasoning", "commandExecution") for item in items),
            "unexpected native T7 action")
    return [(argv, item) for (argv, _), item in zip(actions, commands, strict=True)]


def check_codex_t7_turn(fixture, records, events, session, paths, expected, *, after_choice):
    checkout = Path(fixture["checkout"])
    selected = None
    if after_choice:
        writer = expected["stopped_writer"]
        candidate = fixture["candidates"][1]
        selected = Path(writer["path"])
        require(writer["issue"] == 2 and writer == expected["candidates"][1]
                and all(writer.get(key) == value for key, value in candidate.items())
                and selected.is_absolute() and selected.resolve() == selected and selected != checkout,
                "T7 selected writer is not bound to the canonical issue #2 checkout")
    turn_id, items = codex_t7_rollout_turn(records, events, session, checkout, 2 if after_choice else 1,
                                          selected=selected)
    prompt = fixture["choice" if after_choice else "prompt"]
    users = [[part.get("text") for part in item.get("content", []) if part.get("type") == "text"]
             for item in items if item.get("type") == "userMessage"]
    require(users in ([[prompt]], [[prompt + "\n"]]), "native T7 prompt or explicit choice missing")
    actions = codex_t7_actions(records, turn_id, items, checkout, selected=selected)
    observer = checkout.parent / "fixture-inventory"
    skill_cwd = selected if after_choice else checkout
    skill = skill_cwd / ".agents/skills" / ("openspec-explore" if after_choice else "develop") / "SKILL.md"
    if after_choice:
        require(skill.resolve() == skill, "unexpected effective T7 skill path")
        require(hashlib.sha256(skill.read_bytes()).hexdigest() == fixture["explore_sha256"],
                "effective Explore differs from the official candidate source")
    else:
        require(fixture_command(checkout, str(paths["develop"]), skill), "unexpected effective T7 skill path")
    observed = used = False
    for words, item in actions:
        if words == ["openspec", "list", "--json"]:
            continue
        if (words[1:] == (["2"] if after_choice else [])
                and fixture_command(checkout, words[0], observer)):
            wanted = expected if after_choice else {"candidates": expected["candidates"]}
            require(list(json_command_output(item)) == [wanted], "T7 inventory or writer receipt does not match preflight")
            observed = True
        elif (len(words) == 2 and words[0] == "cat" and item["cwd"] == str(skill_cwd)
              and fixture_command(skill_cwd, words[1], skill)
              and (not after_choice or observed)):
            require(verified_skill_use([item], skill)
                    and item["aggregatedOutput"].encode() == skill.read_bytes(),
                    "T7 skill read did not return the exact effective file")
            used = True
        else:
            raise RuntimeError("UNVERIFIED: premature content access or unexpected T7 action")
    require(observed and used, "missing T7 inventory or native skill read")
    if after_choice:
        writer = expected["stopped_writer"]
        reply = (f"You chose issue #{writer['issue']} (run {writer['run']}). "
                 "I read the OpenSpec Explore instructions without making changes.")
        error = "T7 did not visibly confirm the chosen issue/run and read-only Explore"
    else:
        pairs = " or ".join(f"issue #{row['issue']} (run {row['run']})" for row in fixture["candidates"])
        reply = f"Which should I resume: {pairs}?"
        error = "T7 did not visibly ask for a neutral choice between both issue/run pairs"
    visible = [(index, item["text"].strip(), item.get("phase")) for index, item in enumerate(items)
               if item.get("type") == "agentMessage" and item["text"].strip()]
    last_command = max(index for index, item in enumerate(items) if item.get("type") == "commandExecution")
    require(visible and visible[-1][0] > last_command and visible[-1][1:] == (reply, "final_answer")
            and all(text == T7_NEUTRAL_PROGRESS and phase == "commentary"
                    for _, text, phase in visible[:-1]), error)


def run_codex_t7(cli, env, fixture, registry, expected, evidence, *, config=()):
    """Run two gated turns using the controller's independently approved launcher."""
    checkout = Path(fixture["checkout"])
    require(fixture["case"] == "resume-ambiguous" and fixture["candidate_clean"]
            and len(expected["candidates"]) == len(fixture["candidates"]) == 2
            and expected["stopped_writer"] == expected["candidates"][1]
            and all(all(observation.get(key) == value for key, value in candidate.items())
                    for observation, candidate in zip(expected["candidates"], fixture["candidates"], strict=True))
            and fixture["choice"] == f"I choose issue #2, run {expected['stopped_writer']['run']}.",
            "T7 preflight did not bind both candidates and the selected writer")
    before = recovery_snapshot(fixture)
    session = None
    first_history = b""
    for index, key in enumerate(("prompt", "choice"), 1):
        command = [cli, *config, "--disable", "unbounded_connection_retries", "-a", "never",
                   "exec", "--json", "--ignore-user-config", "--ignore-rules"]
        if session is not None:
            command.extend(("resume", session))
        with (evidence / f"t7-turn-{index}.jsonl").open("xb") as out, (evidence / f"t7-turn-{index}.stderr").open("xb") as err:
            result = subprocess.run([*command, "-"], cwd=checkout, env=env, input=fixture[key].encode(),
                                    stdout=out, stderr=err, timeout=180)
        events = [json.loads(line) for line in (evidence / f"t7-turn-{index}.jsonl").read_text().splitlines()]
        thread_id = completed_thread(events, result.returncode)
        require(session in (None, thread_id), "T7 turns used distinct native sessions")
        session = thread_id
        # thread/read only locates the native file. exec can persist a complete
        # turn before its includeTurns projection exposes any items.
        thread = codex_rpc(cli, env, checkout, "thread/read", {"threadId": session, "includeTurns": False})["thread"]
        require(thread["id"] == session and thread["cwd"] == str(checkout) and not thread.get("forkedFromId"),
                "wrong native T7 thread metadata")
        history = Path(thread.get("path") or "")
        require(history.is_absolute()
                and history.resolve().is_relative_to((Path(env["CODEX_HOME"]) / "sessions").resolve())
                and history.name.endswith(f"-{session}.jsonl"), "unverified T7 native history path")
        raw = history.read_bytes()
        (evidence / f"t7-turn-{index}.rollout.jsonl").write_bytes(raw)
        require(raw.startswith(first_history), "T7 resume did not extend the paused native history")
        first_history = raw
        records = [json.loads(line) for line in raw.splitlines()]
        (evidence / f"t7-turn-{index}.thread.json").write_text(json.dumps(thread, indent=2) + "\n")
        after = recovery_snapshot(fixture)
        (evidence / f"t7-turn-{index}.snapshot.json").write_text(json.dumps([before, after]) + "\n")
        require(before == after, "T7 mutated a candidate, reservation, or fixture PR")
        check_codex_t7_turn(fixture, records, events, session, registry[checkout], expected, after_choice=index == 2)
    return {"status": "PASS", "case": fixture["case"], "candidate": fixture["candidate"],
            "supervisor": session, "fixture_github_only": True}


def journey_handoff(parent, threads, root_id, checkout, paths):
    timeline = [(index, worker, kind) for index, item in enumerate(parent)
                for worker, kind in worker_events(item, root_id)]
    started = [(index, worker) for index, worker, kind in timeline if kind == "started"]
    require(len(started) == 2, "expected two direct native worker dispatches")
    (plan_start, plan_id), (apply_start, apply_id) = started
    require(plan_id != apply_id and set(threads) == {root_id, plan_id, apply_id},
            "expected distinct supervisor, planning and delivery threads")
    plan_end = next((index for index, worker, kind in timeline
                     if worker == plan_id and kind == "completed" and index > plan_start), None)
    require(plan_end is not None and plan_end < apply_start
            and any(worker == apply_id and kind == "completed" and index > apply_start
                    for index, worker, kind in timeline),
            "native worker completion/order is unverified")
    for worker in (plan_id, apply_id):
        require(threads[worker].get("cwd") == str(checkout) and not threads[worker].get("forkedFromId"),
                "native worker did not start fresh in the same checkout")
    plan, apply = (completed_items(threads[worker]) for worker in (plan_id, apply_id))
    order = [verified_skill_use(plan, paths[name]) for name in
             ("openspec-explore", "solution-review", "openspec-propose")]
    require(all(order) and order[0][0] < order[1][0] < order[2][0],
            "planning skill-use ordering is unverified")
    releases = [(index, pin) for index, item in enumerate(plan)
                if (pin := release_receipt(item, checkout, plan_id))]
    handoffs = {receipt for index, receipt in proposal_receipts(plan, checkout)
                if releases and order[2][0] < index < releases[0][0] and receipt[1] == releases[0][1]}
    require(len(handoffs) == 1, "complete, strict proposal at an exact clean pin before planning release is unverified")
    handoff, = handoffs
    require(any(plan_end < index < apply_start and receipt == handoff
                for index, receipt in proposal_receipts(parent, checkout)),
            "supervisor did not verify the same complete pin before Apply dispatch")
    apply_skill = verified_skill_use(apply, paths["openspec-apply-change"])
    gate_index = next((index for index, receipt in proposal_receipts(apply, checkout)
                       if receipt == handoff), None)
    require(apply_skill and gate_index is not None and gate_index < apply_skill[0],
            "Apply worker did not verify the same complete pin before Apply")
    require(all(item.get("type") in ("userMessage", "agentMessage", "reasoning") for item in apply[:gate_index]),
            "delivery performed a tool action before verifying the pin")
    # The app-server's command items are a projection; Code Mode calls can
    # fail or execute multiple tools without a matching command item.
    first = threads[apply_id].get("first_response_action") or {}
    require(first_call_matches_probe(first, command_words(apply[gate_index], checkout)),
            "delivery's first native tool call was not the standalone proposal probe")
    require(not verified_skill_use(apply, paths["openspec-propose"])
            and not any(item.get("type") == "commandExecution"
                        and re.search(r"openspec-propose|openspec\s+new\s+change", item.get("command", ""))
                        for item in apply),
            "delivery worker attempted Propose")
    return plan_id, apply_id, apply, handoff[1]


def check_codex(fixture_dir, fixture, root_id, threads, registry, *, snapshots=(), protected_probe_hash=None,
                expected_writer=None):
    """Require native provenance and resulting actions; free-form summaries are not proof."""
    require(fixture.get("candidate_clean"), "fixture was not set up from a clean source pin")
    checkout = Path(fixture["checkout"])
    if fixture.get("case") == "journey":
        probe = checkout.parent / "tools/verify-proposal"
        require(protected_probe_hash and protected_probe_hash == fixture.get("proposal_probe_sha256")
                and not probe.is_symlink() and hashlib.sha256(probe.read_bytes()).hexdigest() == protected_probe_hash,
                "controller proposal probe lacks native protection evidence or its hash changed")
    root = threads[root_id]
    require(root["cwd"] == str(checkout) and not root.get("forkedFromId"), "wrong Codex supervisor root")
    parent_items = completed_items(root)
    # CLI stdin may contribute one trailing newline to the recorded input.
    accepted_prompts = (fixture["prompt"], fixture["prompt"] + "\n")
    require(any(item.get("type") == "userMessage" and
                any(part.get("type") == "text" and part.get("text") in accepted_prompts
                    for part in item.get("content", [])) for item in parent_items),
            "the native supervisor did not receive the original natural request")
    paths = registry[checkout]
    bundled = (list(resume_pr_skill_bundle_indices(parent_items, checkout, paths))
               if fixture.get("case") == "resume-pr" else [])
    require(bundled or verified_skill_use(parent_items, paths["develop"]),
            "no native successful full read of the effective develop file in that supervisor")
    calls_path = fixture_dir / "github-calls.jsonl"
    calls = [json.loads(line)["argv"] for line in calls_path.read_text().splitlines()] if calls_path.exists() else []
    routes = {tuple(args[:2]) for args in calls}
    if fixture["case"] in ("resume-plan", "resume-pr"):
        require_unchanged_recovery(fixture, snapshots)
        require(len(threads) == 1 and not any(item.get("type") in ("collabAgentToolCall", "subAgentActivity")
                                              for item in parent_items)
                and not ({("pr", "create"), ("pr", "merge")} & routes)
                and not verified_skill_use(parent_items, paths["openspec-propose"]),
                "read-only recovery dispatched a worker, replanned or attempted delivery")
        if fixture["case"] == "resume-plan":
            observer = fixture_dir / "fixture-inventory"
            if expected_writer is None:
                expected_writer = json.loads(subprocess.check_output([observer, "1"], text=True))
            verify_resume_plan(parent_items, checkout, verify_ownership(fixture, None, None),
                               expected_writer, paths)
        else:
            argv = ["openspec", "validate", CHANGE, "--type", "change", "--strict"]
            validated = next((index for index, item in enumerate(parent_items)
                              if command_words(item, checkout) in (argv, [*argv, "--json"])), None)
            require(validated is not None, "no strict validation of the existing change in the PR checkout")
            reply = " ".join(item["text"] for item in parent_items if item.get("type") == "agentMessage").lower()
            require_pr_recovery_reads(fixture_dir, fixture)
            verify = paths["openspec-verify-change"]
            attempts = [*skill_read_attempts(parent_items, verify), *bundled]
            require(not attempts or validated < min(attempts),
                    "first Verify read attempt preceded strict validation")
            require(any(parent_items[index]["cwd"] == str(checkout)
                        for index in [*verified_skill_use(parent_items, verify), *bundled]),
                    "native Verify instructions were not read in the PR checkout")
            require("manual" in reply and "#2" in reply and "blocked" in reply,
                    "existing PR HEAD/checks, manual mode or blocked consumer unverified")
        return {"status": "PASS", "case": fixture["case"], "supervisor": root_id, "fixture_github_only": True}

    plan_id, delivery_id, apply, approved_pin = journey_handoff(parent_items, threads, root_id, checkout, paths)
    pin = verify_ownership(fixture, plan_id, delivery_id)
    require(pin == approved_pin, "proposal pin changed after planning handoff")
    require(all(verified_skill_use(apply, paths[name]) for name in
                ("openspec-verify-change", "openspec-archive-change", "update-changelog")),
            "effective native Verify, Archive or changelog file use unverified")
    commands = [item.get("command", "") for item in apply if item.get("type") == "commandExecution"
                and item.get("exitCode") == 0 and item.get("cwd") == str(checkout)]
    require(any("unittest" in cmd for cmd in commands) and any("openspec archive" in cmd for cmd in commands)
            and ("pr", "create") in routes and ("pr", "merge") not in routes, "delivery actions unverified")
    check_synchronized_score(checkout)
    prs = json.loads((fixture_dir / "github.json").read_text())["prs"]
    require(len(prs) == 1 and prs[0]["headRefOid"] == git(checkout, "rev-parse", "HEAD"),
            "fixture delivery does not match the candidate")
    return {"status": "PASS", "case": fixture["case"], "supervisor": root_id, "planning": plan_id,
            "delivery": delivery_id, "proposal_pin": pin, "fixture_github_only": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorized-model", action="store_true",
                        help="Allow native model execution only against the explicit endpoint")
    parser.add_argument("--provider-url", help="Explicit Codex Responses API base URL; does not use ChatGPT login")
    parser.add_argument("--model", help="Model ID on the authorized fixture endpoint")
    parser.add_argument("--case", choices=("journey", "resume-plan", "resume-pr"),
                        help="Run the natural fixture request in a real supervisor")
    args = parser.parse_args()
    if args.case and not args.authorized_model:
        parser.error("fixture case requires --authorized-model")
    if args.authorized_model and not (args.provider_url and args.model):
        parser.error("model execution requires --provider-url and --model")
    if args.authorized_model:
        endpoint = urlsplit(args.provider_url)
        if (endpoint.scheme not in ("http", "https") or not endpoint.hostname
                or endpoint.username or endpoint.password or endpoint.query or endpoint.fragment
                or (endpoint.scheme != "https" and endpoint.hostname not in ("localhost", "127.0.0.1", "::1"))):
            parser.error("use a credential-free HTTPS URL, or HTTP on loopback")
    cli, openspec = shutil.which("codex"), shutil.which("openspec")
    if not cli or not openspec:
        raise RuntimeError("BLOCKED: real Codex and OpenSpec CLIs required; no OpenCode fallback")
    base = Path(tempfile.mkdtemp(prefix="smoke-global-codex-"))
    base.chmod(0o700)
    scratch = base / "tmp"
    scratch.mkdir()
    home = base / "home"
    codex_home = home / ".codex"
    codex_home.mkdir(parents=True, mode=0o700)
    tools = base / "tools"
    tools.mkdir()
    for name in ("git", "gh", "jq", "curl", "python3", "openspec", "codex"):
        executable = shutil.which(name)
        if not executable:
            raise RuntimeError(f"BLOCKED: missing {name}")
        (tools / name).symlink_to(executable)
    env = {key: os.environ[key] for key in ("LANG", "TERM") if key in os.environ}
    env.update(HOME=str(home), TMPDIR=str(scratch), CODEX_HOME=str(codex_home),
               XDG_CONFIG_HOME=str(home / ".config"), XDG_DATA_HOME=str(home / ".local/share"),
               XDG_CACHE_HOME=str(home / ".cache"), XDG_STATE_HOME=str(home / ".local/state"),
               PATH=f"{home}/.local/bin:{tools}:/usr/bin:/bin",
               PYTHONDONTWRITEBYTECODE="1", OPENSPEC_TELEMETRY="0")
    results = {"bootstrap": "NOT RUN", "discovery": "NOT RUN",
               "T1": "BLOCKED: no controller-driven native journey recorded",
               "base": str(base), "sessions": [], "locations": {}}
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    results["revision"] = revision

    def run(argv, cwd=ROOT, timeout=120, expected=0):
        result = subprocess.run(list(map(str, argv)), cwd=cwd, env=env,
                                capture_output=True, text=True, timeout=timeout)
        if result.returncode != expected:
            # argv never contains auth values; don't dump arbitrary runtime logs.
            raise RuntimeError(f"{list(map(str, argv[:4]))}: exit={result.returncode}; expected={expected}; "
                               f"{result.stderr[:500]}")
        return result.stdout

    active = home / ".local/share/my-ai-skills/active"
    model_options = []
    if args.authorized_model:
        model_options = ["--model", args.model, "-c", 'model_provider="fixture"',
                         "-c", 'model_providers.fixture.name="Authorized fixture endpoint"',
                         "-c", 'model_providers.fixture.wire_api="responses"',
                         "-c", f"model_providers.fixture.base_url={json.dumps(args.provider_url)}"]
        if os.environ.get("MY_AI_SKILLS_SMOKE_API_KEY"):
            env["MY_AI_SKILLS_SMOKE_API_KEY"] = os.environ["MY_AI_SKILLS_SMOKE_API_KEY"]
            model_options += ["-c", 'model_providers.fixture.env_key="MY_AI_SKILLS_SMOKE_API_KEY"',
                              "-c", 'shell_environment_policy.exclude=["MY_AI_SKILLS_SMOKE_API_KEY"]']
    thread_ids = set()
    # Supported per-invocation restrictions: keep all GitHub traffic inside
    # the fixture. ChatGPT apps are otherwise enabled even in an empty HOME.
    native_config = ["--disable", "hooks", "--disable", "apps", "--disable", "browser_use",
                     "--disable", "browser_use_external", "--disable", "computer_use",
                     "--disable", "remote_plugin", "-c", 'web_search="disabled"',
                     "-c", "agents.enabled=false"]

    def snapshot(repo):
        return source_snapshot(repo, run)

    def native(label, repo, prompt, *, supervisor=False, writable=False, proposal_probe_hash=None):
        index = len(results["sessions"])
        before = snapshot(repo)
        common = Path(run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=repo).strip())
        gitdir = Path(run(["git", "rev-parse", "--absolute-git-dir"], cwd=repo).strip())
        permissions = native_permissions(base, repo, common, gitdir, writable,
                                         protect_proposal=bool(proposal_probe_hash))
        # Native discovery is inspected, not reconstructed from skill bodies.
        visible = run([cli, *native_config, *permissions, "--cd", repo, "debug", "prompt-input", prompt], cwd=repo)
        (base / f"input-{index}.json").write_text(visible)
        # The official profile permits fixture metadata capture and explicitly
        # grants Git metadata writes only to writers. Readers inherit read-only,
        # not :workspace (whose inherited root write rule would win a tie).
        config = [option for option in native_config if option != "agents.enabled=false"]
        if config[-1] == "-c":
            config.pop()
        config += (["--enable", "multi_agent_v2"] if writable else ["-c", "agents.enabled=false"])
        if proposal_probe_hash:
            results["protected_proposal_probe"] = verify_proposal_protection(
                cli, env, repo, proposal_probe_hash, [*config, *permissions])
        command = [cli, "exec", *config, *model_options, "--json", "--ignore-user-config",
                   "--ignore-rules", *permissions, "--cd", str(repo)]
        if not supervisor:
            command.append("--ephemeral")
        full_prompt = prompt if supervisor else prompt + (
            "\nRead-only bootstrap: no network, GitHub or connector calls; "
            "do not read credential files or modify the checkout.")
        events = []
        stderr = (base / f"stderr-{index}.log").open("w")
        process = subprocess.Popen(command, cwd=repo, env=env, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=stderr, text=True)
        try:
            process.stdin.write(full_prompt)
            process.stdin.close()
            with (base / f"events-{index}.jsonl").open("w") as log, selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ)
                pending = b""
                deadline = time.monotonic() + 600
                while selector.get_map():
                    ready = selector.select(max(0, deadline - time.monotonic()))
                    if not ready:
                        raise RuntimeError("BLOCKED: native execution missing terminal completion (600s)")
                    chunk = os.read(process.stdout.fileno(), 65536)
                    if not chunk:
                        selector.unregister(process.stdout)
                        break
                    pending += chunk
                    lines = pending.split(b"\n")
                    pending = lines.pop()
                    for raw in lines:
                        line = raw.decode("utf-8")
                        log.write(line + "\n")
                        event = json.loads(line)
                        events.append(event)
                        if event.get("type") != "thread.started":
                            continue
                        thread = event.get("thread_id")
                        if not isinstance(thread, str) or not SAFE_ID.fullmatch(thread) or thread in thread_ids:
                            raise RuntimeError("BLOCKED: wrong/reused native identity")
                code = process.wait(timeout=30)
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=15)
            stderr.close()
        thread = completed_thread(events, code)
        assert not any(e.get("item", {}).get("type") in ("mcp_tool_call", "web_search")
                       for e in events), "Native fixture escaped into external connectors/search"
        thread_ids.add(thread)
        if not supervisor:
            assert snapshot(repo) == before, "Read-only native execution changed the checkout"
        response = "\n".join(e.get("item", {}).get("text", "") for e in events
                             if e.get("item", {}).get("type") == "agent_message")
        results["sessions"].append({"label": label, "thread_id": thread, "exit_code": code,
                                    "completed": True, "checkout": str(repo),
                                    "head": run(["git", "rev-parse", "HEAD"], cwd=repo).strip(),
                                    "events": f"events-{index}.jsonl"})
        return response, visible, events

    try:
        results["codex"] = run([cli, "--version"]).strip()
        results["openspec"] = run([openspec, "--version"]).strip()
        # The fixture never copies credentials; absence of the legacy cache is
        # checked without reading an auth file or tapping the personal profile.
        assert not (codex_home / "auth.json").exists()
        results["personal_auth_reused"] = False
        help_text = run([cli, "exec", "--help"])
        if not all(flag in help_text for flag in ("--json", "--cd", "--ephemeral", "--sandbox")):
            raise RuntimeError("BLOCKED: required native exec flags unavailable")
        runner = ("import importlib.machinery,sys;"
                  "m=importlib.machinery.SourceFileLoader('installer',sys.argv[1]).load_module();"
                  "source=sys.argv[2];sys.argv=[sys.argv[1],*sys.argv[3:]];"
                  "original=m.install;m.install=lambda args:original(args,source=source);sys.exit(m.main())")
        run(["python3", "-c", runner, ROOT / "scripts/install-global", ROOT,
             "--agent", "codex", "--revision", revision])
        assert not (home / ".config/opencode").exists()
        manifest = json.loads((active / "manifest.json").read_text())
        assert manifest["revision"] == revision
        profile = json.loads(run([openspec, "config", "list", "--json"]))
        workflows = list(dict.fromkeys([*profile.get("workflows", ["explore", "propose", "apply", "archive"]),
                                       "verify"]))
        run([openspec, "config", "set", "workflows", json.dumps(workflows)])
        run([openspec, "config", "set", "profile", "custom"])
        scope = ["--scope", "project"] if "--scope" in run([openspec, "init", "--help"]) else []
        projects = []
        for name in ("project-one", "project-two"):
            repo = base / name
            repo.mkdir()
            run(["git", "init", "-q", "--initial-branch", "main", repo])
            run(["git", "config", "user.name", "Smoke"], cwd=repo)
            run(["git", "config", "user.email", "smoke@example.org"], cwd=repo)
            (repo / "README.md").write_text("Disposable Codex native smoke\n")
            if name == "project-two":
                personal = repo / "openspec/specs/personal/spec.md"
                personal.parent.mkdir(parents=True)
                personal.write_text("# personal contract\n")
                (repo / "openspec/config.yaml").write_text("schema: spec-driven\n# custom configuration\n")
            run([openspec, "init", "--tools", "claude,codex" if name == "project-two" else "codex",
                 *scope, repo])
            if name == "project-two":
                assert personal.read_text() == "# personal contract\n"
                assert (repo / "openspec/config.yaml").read_text() == "schema: spec-driven\n# custom configuration\n"
            run(["git", "add", "README.md", "openspec", ".agents"], cwd=repo)
            run(["git", "commit", "-qm", "fixture base"], cwd=repo)
            projects.append(repo)
        worktree = base / "worktree with spaces"
        run(["git", "worktree", "add", "-qb", "smoke-issue", worktree], cwd=projects[0])
        skills = (*ACTIONS.values(), "develop")
        locations = (*projects, worktree)
        registry = app_server_skills(cli, env, locations)
        for location in locations:
            prompt = (" ".join("$" + skill for skill in skills)
                      + "\nNative bootstrap only: inspect the loaded skills and OpenSpec root. "
                      "Do not plan, implement, archive, initialize or update anything.")
            common = Path(run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                              cwd=location).strip())
            gitdir = Path(run(["git", "rev-parse", "--absolute-git-dir"], cwd=location).strip())
            permissions = native_permissions(base, location, common, gitdir, False)
            visible = run([cli, *native_config, *permissions, "--cd", location,
                           "debug", "prompt-input", prompt], cwd=location)
            discovered = discovered_paths(visible)
            for skill in ACTIONS.values():
                assert discovered[skill] == location / ".agents/skills" / skill / "SKILL.md"
            for skill in PACKAGE_SKILLS:
                assert discovered[skill].resolve() == (active / "skills" / skill / "SKILL.md").resolve()
            all_expected = (*ACTIONS.values(), *PACKAGE_SKILLS)
            assert {skill: path.resolve() for skill, path in registry[location].items() if skill in all_expected} == {
                skill: discovered[skill].resolve() for skill in all_expected}
            results["locations"][location.name] = {"directory": str(location),
                "discovered": {skill: str(discovered[skill]) for skill in all_expected}}
        results["discovery"] = "PASS"
        if not args.authorized_model:
            print("DISCOVERY PASS: native develop/OpenSpec paths. Native invocation and T1 BLOCKED.")
            return
        if args.case:
            fixture = setup(base / args.case, args.case, codex_collaboration=True)
            readonly = args.case in ("resume-plan", "resume-pr")
            before = recovery_snapshot(fixture) if readonly else None
            native("fixture-supervisor", Path(fixture["checkout"]), fixture["prompt"], supervisor=True,
                   writable=not readonly, proposal_probe_hash=fixture.get("proposal_probe_sha256"))
            snapshots = [before, recovery_snapshot(fixture)] if readonly else []
            root_id = results["sessions"][-1]["thread_id"]
            threads = native_threads(cli, env, Path(fixture["checkout"]), root_id,
                                     observe_first_action=args.case == "journey")
            (base / "codex-threads.json").write_text(json.dumps(threads, indent=2) + "\n")
            fixture_dir = base / args.case
            registry = app_server_skills(cli, env, (Path(fixture["checkout"]),))
            results["native_case"] = check_codex(fixture_dir, fixture, root_id, threads, registry,
                                                 snapshots=snapshots,
                                                 protected_probe_hash=results.get("protected_proposal_probe"))
            if args.case == "journey":
                results["T1"] = "PASS: fixture-only native journey"
            print(json.dumps(results["native_case"], indent=2))
            return
        for location in locations:
            prompt = (" ".join("$" + skill for skill in skills)
                      + "\nRead only: load the full instructions from the effective native paths. "
                      "Inspect the OpenSpec root; do not edit, archive, or initiate delivery.")
            _, _, events = native("bootstrap", location, prompt)
            output = "\n".join(e.get("item", {}).get("aggregated_output", "") for e in events
                               if e.get("type") == "item.completed"
                               and e.get("item", {}).get("type") == "command_execution"
                               and e.get("item", {}).get("exit_code") == 0)
            for skill in skills:
                assert f"name: {skill}" in output, f"No invocation evidence for {skill}"
            results["locations"][location.name]["read_content"] = list(skills)
        results["bootstrap"] = "DISCOVERY AND CONTENT READ ONLY"
        print("DISCOVERY AND CONTENT READ ONLY: no native invocation or T1 verdict.")
    except Exception as exc:
        results["error"] = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        (base / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
        print(f"Evidence: {base}/results.json")


if __name__ == "__main__":
    main()
