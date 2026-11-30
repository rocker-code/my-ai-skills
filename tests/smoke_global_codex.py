#!/usr/bin/env python3
"""Real native Codex smoke. No real GitHub writes or user config changes.

By default checks native discovery only, with no credentials. Optional invocation
requires explicit model authorization and a dedicated supported CODEX_API_KEY.
The bootstrap does not count as the develop lifecycle.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import shutil
import subprocess
import tempfile
import time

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


def require_planning_complete(status):
    artifacts = status.get("artifacts")
    if (not isinstance(artifacts, list) or not artifacts
            or any(item.get("status") not in ("done", "skipped") for item in artifacts)):
        raise RuntimeError("BLOCKED: native proposal has unfinished schema artifacts")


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


def native_permissions(base, repo, common, gitdir, writable):
    """Per-invocation official profile; never modifies user configuration."""
    access = "write" if writable else "read"
    rules = {":root": "read", str(base): "write", str(repo): access,
             str(common): access, str(gitdir): access,
             str(base / "home/.codex/auth.json"): "deny"}
    filesystem = ", ".join(f"{json.dumps(path)}={json.dumps(mode)}"
                           for path, mode in rules.items())
    parent = ":workspace" if writable else ":read-only"
    return ["-c", 'default_permissions="native_smoke"', "-c",
            f'permissions.native_smoke={{extends="{parent}",filesystem={{{filesystem}}},network={{enabled=false}}}}']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorized-model", action="store_true",
                        help="Allow model calls with a dedicated CODEX_API_KEY for this bootstrap")
    args = parser.parse_args()
    if args.authorized_model and not os.environ.get("CODEX_API_KEY"):
        parser.error("BLOCKED: dedicated CODEX_API_KEY unavailable")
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
    thread_ids = set()
    # Supported per-invocation restrictions: keep all GitHub traffic inside
    # the fixture. ChatGPT apps are otherwise enabled even in an empty HOME.
    native_config = ["--disable", "apps", "--disable", "browser_use",
                     "--disable", "browser_use_external", "--disable", "computer_use",
                     "--disable", "remote_plugin", "-c", 'web_search="disabled"',
                     "-c", "agents.enabled=false"]

    def snapshot(repo):
        return source_snapshot(repo, run)

    def native(label, repo, prompt):
        index = len(results["sessions"])
        before = snapshot(repo)
        common = Path(run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=repo).strip())
        gitdir = Path(run(["git", "rev-parse", "--absolute-git-dir"], cwd=repo).strip())
        permissions = native_permissions(base, repo, common, gitdir, False)
        # Native discovery is inspected, not reconstructed from skill bodies.
        visible = run([cli, *native_config, *permissions, "--cd", repo, "debug", "prompt-input", prompt], cwd=repo)
        (base / f"input-{index}.json").write_text(visible)
        # The official profile permits fixture metadata capture and explicitly
        # grants Git metadata writes only to writers. Readers inherit read-only,
        # not :workspace (whose inherited root write rule would win a tie).
        command = [cli, "exec", *native_config, "--json", "--ephemeral", "--ignore-user-config",
                   "--ignore-rules", *permissions, "--cd", str(repo)]
        full_prompt = prompt + ("\nRead-only bootstrap: no network, GitHub or connector calls; "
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
        for location in (*projects, worktree):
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
            assert discovered["develop"].resolve() == (active / "skills/develop/SKILL.md").resolve()
            results["locations"][location.name] = {"directory": str(location),
                "discovered": {skill: str(discovered[skill]) for skill in skills}}
        results["discovery"] = "PASS"
        if not args.authorized_model:
            print("DISCOVERY PASS: native develop/OpenSpec paths. Native invocation and T1 BLOCKED.")
            return
        env["CODEX_API_KEY"] = os.environ["CODEX_API_KEY"]
        for location in (*projects, worktree):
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
            results["locations"][location.name]["invoked"] = list(skills)
        results["bootstrap"] = "PASS"
        print("BOOTSTRAP PASS: native develop/OpenSpec discovery and invocation. T1 BLOCKED.")
    except Exception as exc:
        results["error"] = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        (base / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
        print(f"Evidence: {base}/results.json")


if __name__ == "__main__":
    main()
