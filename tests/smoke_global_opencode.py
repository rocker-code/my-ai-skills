#!/usr/bin/env python3
"""OpenCode V2/OpenSpec native bootstrap in an isolated HOME; no model credentials.

Run: python3 tests/smoke_global_opencode.py
Prints the retained disposable evidence directory. Never writes to the real HOME.
"""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import subprocess
import tempfile
import time
from urllib.parse import urlencode, urlsplit

from smoke_develop import CASES, PACKAGE_SKILLS, capture_opencode, check_opencode, setup

ROOT = Path(__file__).resolve().parents[1]
ACTIONS = {"explore": "openspec-explore", "propose": "openspec-propose",
           "apply": "openspec-apply-change", "verify": "openspec-verify-change",
           "archive": "openspec-archive-change"}


def recovery_probe(api, fixture, helper):
    """Real native identity, interrupted shell and ownership transfer without inference."""
    directory = fixture["checkout"]
    sessions = [api("post", "/api/session", directory,
                    {"location": {"directory": directory}})["data"] for _ in range(2)]
    assert all(session["location"]["directory"] == directory for session in sessions)
    original, fresh = (session["id"] for session in sessions)
    assert original != fresh

    def shell(session_id, tokens):
        command = shlex.join(tokens)
        api("post", f"/api/session/{session_id}/shell", directory, {"command": command})
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline:
            messages = api("get", f"/api/session/{session_id}/message", directory)["data"]
            receipt = next((item for item in messages if item["type"] == "shell"
                            and item["command"] == command), None)
            if receipt and receipt["status"] != "running":
                detail = api("get", f"/api/shell/{receipt['shellID']}", directory)["data"]
                assert detail["id"] == receipt["shellID"] and detail["cwd"] == directory
                return detail
            time.sleep(0.2)
        raise RuntimeError("UNVERIFIED: native shell terminal receipt unavailable")

    def ownership(session, action, *args):
        return shell(session, [str(helper), action, "--path", directory, "--session", session,
                               "--json", *args])

    scope = ["--issue", "https://github.com/fixture/develop/issues/1", "--branch", "issue-1"]
    assert ownership(original, "reserve", *scope, "--run", original, "--stage", "apply")["exit"] == 0
    assert ownership(original, "verify")["exit"] == 0
    assert ownership(fresh, "verify")["exit"] == 3
    interrupted = shell(original, ["python3", "-c", "import os,signal; os.kill(os.getpid(),signal.SIGINT)"])
    assert interrupted["status"] in ("exited", "killed")
    assert interrupted.get("signal") == "SIGINT" or interrupted.get("exit") in (-2, 130)
    assert ownership(original, "release", "--state", "WAITING")["exit"] == 0
    assert ownership(fresh, "reserve", *scope, "--run", fresh, "--stage", "apply")["exit"] == 0
    assert ownership(original, "verify")["exit"] == 3
    assert ownership(fresh, "verify")["exit"] == 0
    assert shell(fresh, ["git", "rev-parse", "--verify", fixture["head"]])["exit"] == 0
    assert shell(fresh, ["openspec", "status", "--change", "preserve-score", "--json"])["exit"] == 0
    assert ownership(fresh, "release", "--state", "WAITING")["exit"] == 0
    return {"old_session": original, "fresh_session": fresh, "checkout": directory,
            "proposal_pin": fixture["head"], "interrupted": {key: interrupted.get(key) for key in
            ("id", "exit", "status", "signal")}, "test_gate": "incomplete", "owner_released": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, help="Run one real native fixture via an authorized provider")
    parser.add_argument("--provider-url", help="Explicit OpenAI-compatible model endpoint for fixture calls")
    parser.add_argument("--model", help="Model ID on the explicit fixture endpoint")
    parser.add_argument("--agent", help="Effective OpenCode profile with authorized fixture worker capability")
    parser.add_argument("--authorized-model", action="store_true", help="Allow calls to the explicit model endpoint")
    args = parser.parse_args()
    if args.case and not (args.authorized_model and args.provider_url and args.model):
        parser.error("fixture case requires --authorized-model, --provider-url and --model")
    if args.case:
        endpoint = urlsplit(args.provider_url)
        if (endpoint.scheme not in ("http", "https") or not endpoint.hostname
                or endpoint.username or endpoint.password or endpoint.query or endpoint.fragment):
            parser.error("use an HTTP(S) endpoint without embedded credentials")
        if endpoint.scheme != "https" and endpoint.hostname not in ("localhost", "127.0.0.1", "::1"):
            parser.error("use HTTPS for non-loopback provider endpoints")
    cli = shutil.which("opencode")
    openspec = shutil.which("openspec")
    if not cli or not openspec:
        raise RuntimeError("Real opencode V2 and openspec CLIs required")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    base = Path(tempfile.mkdtemp(prefix="smoke-global-opencode-"))
    scratch = base / "tmp"
    scratch.mkdir()
    home = base / "home"
    home.mkdir()
    tools = base / "tools"
    tools.mkdir()
    for name in ("git", "gh", "jq", "curl", "python3", "openspec", "opencode"):
        (tools / name).symlink_to(shutil.which(name))
    env = {key: os.environ[key] for key in ("PATH", "LANG", "TERM") if key in os.environ}
    env.update(HOME=str(home), TMPDIR=str(scratch), PATH=f"{home}/.local/bin:{tools}:/usr/bin:/bin",
               CODEX_HOME=str(home / ".codex"), XDG_CONFIG_HOME=str(home / ".config"),
               XDG_DATA_HOME=str(home / ".local/share"), XDG_CACHE_HOME=str(home / ".cache"),
               XDG_STATE_HOME=str(home / ".local/state"), OPENSPEC_TELEMETRY="0",
                PYTHONDONTWRITEBYTECODE="1",
               OPENCODE_PASSWORD=secrets.token_hex(24))
    if args.case:
        token = os.environ.get("MY_AI_SKILLS_SMOKE_API_KEY")
        if token:
            env["MY_AI_SKILLS_SMOKE_API_KEY"] = token
        provider = {"name": "Authorized fixture provider",
                    "package": "@opencode/ai/providers/openai-compatible",
                    "settings": {"baseURL": args.provider_url},
                    "models": {args.model: {"name": args.model}}}
        if token:
            provider["env"] = ["MY_AI_SKILLS_SMOKE_API_KEY"]
        config = home / ".config/opencode/opencode.json"
        config.parent.mkdir(parents=True)
        config.write_text(json.dumps({"providers": {"fixture": provider}}))
    results = {"base": str(base), "installer_revision": revision, "locations": {}, "bootstrap": "FAIL",
               "T1": "BLOCKED: no authorized isolated model execution/effective profile"}
    server = None

    def run(args, cwd=ROOT, timeout=90):
        result = subprocess.run(args, cwd=cwd, env=env, capture_output=True,
                                text=True, timeout=timeout)
        if result.returncode:
            raise RuntimeError(f"{args[:4]} returned {result.returncode}: {result.stderr[:400]}")
        return result.stdout

    try:
        results["opencode"] = run([cli, "--version"]).strip()
        results["openspec"] = run([openspec, "--version"]).strip()
        # Official, isolated enablement preserves any workflows already chosen.
        profile = json.loads(run([openspec, "config", "list", "--json"]))
        workflows = list(dict.fromkeys([*profile.get("workflows", ["explore", "propose", "apply", "archive"]),
                                       "verify"]))
        run([openspec, "config", "set", "workflows", json.dumps(workflows)])
        run([openspec, "config", "set", "profile", "custom"])
        scope = ["--scope", "project"] if "--scope" in run([openspec, "init", "--help"]) else []
        # Isolated smoke injects the local Git transport via the internal API;
        # the published entrypoint never accepts a source override.
        runner = ("import importlib.machinery,sys; "
                  "m=importlib.machinery.SourceFileLoader('installer',sys.argv[1]).load_module(); "
                  "source=sys.argv[2]; sys.argv=[sys.argv[1],*sys.argv[3:]]; "
                  "original=m.install; m.install=lambda args: original(args,source=source); "
                  "sys.exit(m.main())")
        run(["python3", "-c", runner, str(ROOT / "scripts/install-global"), str(ROOT),
             "--agent", "opencode", "--revision", revision])
        active = home / ".local/share/my-ai-skills/active"
        assert json.loads((active / "manifest.json").read_text())["revision"] == revision

        projects = []
        for name in ("project-one", "project-two"):
            repo = base / name
            repo.mkdir()
            run(["git", "init", "-q", str(repo)])
            (repo / "README.md").write_text("Disposable smoke project\n")
            run(["git", "add", "README.md"], cwd=repo)
            run(["git", "-c", "user.name=Smoke", "-c", "user.email=smoke@example.org",
                 "commit", "-qm", "base"], cwd=repo)
            if name == "project-two":
                # Existing root, custom specification and legacy residue must
                # survive the explicitly authorized multi-tool initialization.
                spec = repo / "openspec/specs/personal/spec.md"
                spec.parent.mkdir(parents=True)
                spec.write_text("# personal contract\n")
                config = repo / "openspec/config.yaml"
                config.write_text("schema: spec-driven\n# operator configuration\n")
                legacy = repo / ".opencode/commands/opsx-legacy.md"
                legacy.parent.mkdir(parents=True)
                legacy.write_text("# keep custom command\n")
            run([openspec, "init", "--tools",
                 "claude,codex,opencode" if name == "project-two" else "opencode", *scope, str(repo)])
            if name == "project-two":
                assert spec.read_text() == "# personal contract\n"
                assert config.read_text() == "schema: spec-driven\n# operator configuration\n"
                assert legacy.read_text() == "# keep custom command\n"
            projects.append(repo)
        worktree = base / "worktree with spaces"
        run(["git", "worktree", "add", "-qb", "smoke-worktree", str(worktree)], cwd=projects[0])
        # OpenSpec's generated integration was untracked in the source repo;
        # this independent disposable worktree needs its own authorized init.
        run([openspec, "init", "--tools", "opencode", *scope, str(worktree)])
        locations = (*projects, worktree)
        for location in locations:
            for action, skill in ACTIONS.items():
                assert (location / ".agents/skills" / skill / "SKILL.md").is_file()
                assert not (location / ".opencode/commands" / f"opsx-{action}.md").exists()

        server = subprocess.Popen([cli, "serve", "--hostname", "127.0.0.1", "--port", "0"],
                                  cwd=projects[0], env=env, stdout=subprocess.PIPE,
                                  stderr=(base / "server-stderr.log").open("w"), text=True)
        line = server.stdout.readline()
        match = re.search(r"http://127\.0\.0\.1:\d+", line)
        if not match:
            raise RuntimeError("No private OpenCode server URL")
        url = match.group()

        def api(method, endpoint, cwd, body=None):
            endpoint += ("&" if "?" in endpoint else "?") + urlencode({"location[directory]": str(cwd)})
            args = [cli, "--server", url, "api", method, endpoint]
            if body is not None:
                args += ["--data", json.dumps(body)]
            output = run(args, cwd=cwd, timeout=600 if endpoint.startswith("/api/experimental/session/") else 90)
            return json.loads(output) if output.strip() else None

        for location in locations:
            # Registry loading is asynchronous; the first location-scoped GET
            # often lists only built-ins. Do not use that as negative evidence.
            deadline = time.monotonic() + 25
            while True:
                skills = api("get", "/api/skill", location)
                assert skills["location"]["directory"] == str(location), skills["location"]
                skill_map = {item["id"]: item for item in skills["data"]}
                if all(skill in skill_map for skill in (*ACTIONS.values(), *PACKAGE_SKILLS)):
                    break
                if time.monotonic() > deadline:
                    raise RuntimeError(f"Discovery timeout in {location}: {set(skill_map)}")
                time.sleep(0.5)
            for skill in PACKAGE_SKILLS:
                assert Path(skill_map[skill]["path"]).resolve() == (
                    active / "skills" / skill / "SKILL.md").resolve()
            record = {"directory": str(location),
                      "skills": {skill: skill_map[skill]["path"] for skill in ACTIONS.values()},
                      "global_skills": {skill: skill_map[skill]["path"] for skill in PACKAGE_SKILLS},
                      "invoked": {}}
            for skill in (*ACTIONS.values(), "develop"):
                if skill != "develop":
                    assert Path(skill_map[skill]["path"]).resolve() == (
                        location / ".agents/skills" / skill / "SKILL.md").resolve()
                session = api("post", "/api/session", location,
                              {"location": {"directory": str(location)}})["data"]
                assert session["location"]["directory"] == str(location)
                session_id = session["id"]
                api("post", f"/api/experimental/session/{session_id}/skill", location,
                    {"id": skill, "resume": False})
                messages = api("get", f"/api/session/{session_id}/message", location)["data"]
                assert any(msg.get("type") == "skill" and msg.get("skill") == skill
                           and msg.get("text") for msg in messages)
                record["invoked"][skill] = {"session_id": session_id,
                                              "skill_message": True}
            results["locations"][location.name] = record
        recovery = setup(base / "native-shell-recovery", "resume-plan")
        results["native_shell_recovery"] = recovery_probe(
            api, recovery, active / "scripts/worktree-reservation")
        results["bootstrap"] = "PASS"
        if args.case:
            fixture_dir = base / args.case
            fixture = setup(fixture_dir, args.case)
            trace = capture_opencode(api, fixture, {"providerID": "fixture", "id": args.model},
                                     agent=args.agent)
            (fixture_dir / "opencode-trace.json").write_text(json.dumps(trace, indent=2) + "\n")
            results["native_case"] = check_opencode(fixture_dir, trace)
            if args.case == "journey":
                results["T1"] = "PASS: fixture-only native journey"
        print(f"BOOTSTRAP PASS; T1: {results['T1']}")
    except Exception as exc:
        results["error"] = repr(exc)
        raise
    finally:
        if server is not None:
            server.terminate()
            server.wait(timeout=10)
        (base / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
        print(f"Evidence: {base}/results.json and disposable server log under {home}")


if __name__ == "__main__":
    main()
