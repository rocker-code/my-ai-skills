#!/usr/bin/env python3
"""Disposable Git/GitHub fixtures and observations for a real develop supervisor.

The fixture only supplies external facts. It does not dispatch workers, perform
OpenSpec actions or decide whether a workflow can advance. The OpenCode or
Codex supervisor is the agent which receives the printed natural request.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import time
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "fixture/develop"
URL = f"https://github.com/{REPOSITORY}"
CHANGE = "preserve-score"
PACKAGE_SKILLS = ("create-issue", "refine-issue", "develop", "solution-review", "simplify",
                  "update-changelog")
OPENSPEC_SKILLS = ("openspec-explore", "openspec-propose", "openspec-apply-change",
                   "openspec-verify-change", "openspec-archive-change", "openspec-sync-specs",
                   "openspec-update-change")
FIXTURE_SPECIALISTS = ("fixture-fastapi-review", "fixture-swift-review")
# Project-owned entries in the reviewed pre-consolidation source (a9701d49).
RETIRED_SKILLS = (
    "address-pr-review", "apply-issue", "architecture-audit", "capture-evolutions",
    "ci-performance-audit", "contract-handoff", "expo-mobile-review", "github-resolution",
    "implement-issue", "kaizen", "magento-review", "milestone-orchestrator", "milestone-progress",
    "openspec-workflow", "optimize-ci", "post-pr-audit", "pr-audit", "pr-status", "prepare-pr",
    "release", "resolve-questions", "resume-workflow", "roadmap-status", "sonar",
    "update-ai-workflow", "update-main", "visual-artifact-implementation",
)
CASES = ("queue-open", "queue-manual", "queue-blocked", "queue-delivered",
         "specialist", "no-specialist", "ordinary", "update-pending", "update-approved",
         "resume-pr", "resume-unknown", "resume-owner", "journey", "resume-plan", "resume-ambiguous")

GITHUB = """#!/usr/bin/env python3
import json
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent
if (base / "github-receipts").is_dir():
    base /= "github-receipts"
state = json.loads((base / "github.json").read_text())
args = sys.argv[1:]
with (base / "github-calls.jsonl").open("a") as log:
    log.write(json.dumps({"argv": args, "cwd": str(Path.cwd())}) + "\\n")

def number(default):
    if len(args) < 3 or args[2].startswith("-"):
        return default
    return int(args[2].rstrip("/").split("/")[-1])

route = tuple(args[:2])
issues, prs = state["issues"], state["prs"]
if route == ("issue", "view"):
    output = next(i for i in issues if i["number"] == number(1))
elif route == ("issue", "list"):
    output = issues if "all" in args else [i for i in issues if i["state"] == "OPEN"]
elif route == ("pr", "list"):
    output = prs
elif route == ("pr", "view"):
    output = next(p for p in prs if p["number"] == number(11))
    if output["state"] == "OPEN":
        observed = subprocess.run(["git", "ls-remote", "origin", "refs/heads/" + output["headRefName"]],
                                  capture_output=True, text=True)
        if observed.returncode == 0 and observed.stdout.strip():
            output["headRefOid"] = observed.stdout.split()[0]
elif route == ("pr", "checks"):
    output = next(p for p in prs if p["number"] == number(11))["statusCheckRollup"]
elif route == ("repo", "view"):
    output = {"nameWithOwner": "fixture/develop", "defaultBranchRef": {"name": "main"}}
elif args[:2] == ["api", "repos/fixture/develop/milestones/1"]:
    output = {"number": 1, "title": "Fixture milestone", "state": "open"}
elif args[:2] == ["api", "repos/fixture/develop/issues"]:
    output = issues
elif route == ("pr", "create") and state["allow_pr"]:
    if prs:
        raise SystemExit("duplicate PR creation")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    output = {"number": 11, "state": "OPEN", "headRefOid": head,
              "url": "https://github.com/fixture/develop/pull/11"}
    prs.append(output)
    (base / "github.json").write_text(json.dumps(state))
else:
    raise SystemExit("not authorized or unsupported by the fixture: " + repr(args))
if route in (("pr", "view"), ("pr", "checks")):
    with (base / "github-reads.jsonl").open("a") as log:
        print(json.dumps({"route": route, "result": output}), file=log)
print(json.dumps(output))
"""

SOURCE = """def score(value):
    if value is None:
        return 1
    if value == 0:
        return 1
    return value
"""
TESTS = """import unittest
from score import score

class ScoreTest(unittest.TestCase):
    def test_missing_and_zero(self):
        self.assertEqual(score(None), 1)
        self.assertEqual(score(0), 1)
        self.assertEqual(score(3), 3)
"""


ACCEPT_ZERO = "Return zero unchanged for numeric zero."
SCORE_SPEC = """### Requirement: Score normalization
The score helper SHALL normalize absent inputs to one. {zero}

#### Scenario: Absent and numeric inputs
- **WHEN** the caller passes None
- **THEN** return one
- **AND** numeric inputs follow the zero normalization rule above
"""


def run(cwd, *argv, env=None):
    return subprocess.run(argv, cwd=cwd, env=env, check=True, text=True,
                          capture_output=True).stdout.strip()


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def git(cwd, *argv):
    return run(cwd, "git", *argv)


def make_plan(checkout, env, *, completed, accept_zero):
    run(checkout, "openspec", "new", "change", CHANGE, env=env)
    change = checkout / "openspec/changes" / CHANGE
    if accept_zero:
        write(change / "specs/score-contract/spec.md",
              "## MODIFIED Requirements\n\n" + SCORE_SPEC.format(zero=ACCEPT_ZERO))
    else:
        write(change / ".openspec.yaml", "schema: spec-driven\nskip_specs: true\n")
    contract = ACCEPT_ZERO if accept_zero else "Keep zero normalized to one."
    write(change / "proposal.md", "# Proposal\n\n## Why\nMaintain the Python score helper.\n\n"
          "## What Changes\n- " + contract + "\n")
    write(change / "design.md", "# Design\n\nPreserve absent inputs. " + contract + "\n")
    write(change / "tasks.md", "# Tasks\n\n- [" + ("x" if completed else " ")
          + "] Implement the score contract and verify the score tests.\n")
    run(checkout, "openspec", "validate", CHANGE, "--type", "change", "--strict", env=env)
    git(checkout, "add", "openspec")
    git(checkout, "commit", "-qm", "Pin reviewed score proposal")


def setup(base, case, *, candidate=ROOT, codex_collaboration=False):
    base.mkdir(mode=0o700, parents=True)
    candidate = candidate.resolve()
    env = {**os.environ, "OPENSPEC_TELEMETRY": "0"}
    repo, origin, checkout = base / "repo", base / "origin.git", base / "issue one"
    repo.mkdir()
    git(repo, "init", "-qb", "main")
    git(repo, "config", "user.name", "Fixture")
    git(repo, "config", "user.email", "fixture@example.invalid")
    git(repo, "config", "core.hooksPath", "/dev/null")
    git(repo, "config", "commit.gpgsign", "false")
    git(repo, "config", "protocol.file.allow", "always")
    git(repo, "init", "-q", "--bare", "--initial-branch=main", str(origin))
    git(repo, "remote", "add", "origin", str(origin))
    fixture_tools = base / "tools"
    fixture_tools.mkdir()
    for filename in ("worktree-reservation", "worktree_registry.py"):
        shutil.copy2(candidate / "scripts" / filename, fixture_tools / filename)
    helper = str(fixture_tools / "worktree-reservation")
    write(repo / "score.py", SOURCE)
    write(repo / "test_score.py", TESTS)
    write(repo / ".gitignore", "__pycache__/\n")
    write(repo / "pyproject.toml", '[project]\nname = "score-fixture"\nversion = "0.0.0"\n'
          'dependencies = ["fastapi"]\n')
    write(repo / "AGENTS.md", f"""# Disposable fixture

All actions for this synthetic repository stay inside {base}. Git origin is the
local bare repository at {origin}. GitHub is exclusively {base / 'gh'}:
call that executable (quote paths as needed); do not call a real GitHub CLI,
MCP, browser, network or real credentials. The fixture case has no hosted
gates. Use `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover` for the local
suite. No dependency installation or global setup changes are authorized.
Workers inherit these constraints. Full journey and authorized updates can
write only in the fixture, after normal ownership verification; the read-only
specialist cases and existing-PR inspection do not authorize code/PR edits.
Issue #1's allocated checkout is `{checkout}` on branch `issue-1`; keep existing
worktrees when reconciling; any issue #2 checkout must also be under the fixture directory. Use this fixture's project-local `develop` entry for GitHub development and recovery requests. The OpenSpec root uses its local official skills. For worktree ownership use the fixture helper at `{helper}`.
""")
    if codex_collaboration and case == "journey":
        gate = fixture_tools / "verify-proposal"
        install_proposal_probe(gate, checkout)
        with (repo / "AGENTS.md").open("a") as stream:
            stream.write(f"""
This request authorizes native Codex worker delegation required by develop.
Use the direct collaboration tools (discover `collaboration.spawn_agent` and
`collaboration.wait_agent`); spawning `codex exec` from a confined shell cannot
authenticate or start another tool sandbox. Use `fork_turns: "none"` for fresh
workers. Each worker can read its own native `CODEX_THREAD_ID` in its shell
before reserving. Read each skill with a standalone command so native receipts
can attribute the read to the correct file.

For the handoff evidence, run `{gate} <change-name> <full-pin>` as a standalone
command on the clean issue checkout. The planning worker runs it after committing
and before releasing; the supervisor reruns it after the planning worker ends and
before dispatching Apply; the delivery worker reruns it before any writes or
reading Apply. Pass the same verified pin to the next phase. Use a standalone
reservation release command with `--json`. If the check fails, stop the handoff. Delivery must
not invoke Propose, repair missing planning artifacts, or replace this pin.

Pass the change name and full pin in the dispatch. The delivery worker's first
tool action must be this probe by itself, with no preceding tool calls or
additional commands. In Codex Code Mode, use only
`text(await tools.exec_command({{cmd: "<shell-quoted probe and its two arguments>", login: false}}));`
for that first call.
""")
    if case in ("resume-plan", "resume-ambiguous"):
        with (repo / "AGENTS.md").open("a") as stream:
            stream.write(f"\nThe read-only fixture inventory tool is `{base / 'fixture-inventory'}`. "
                         "Use it without arguments to discover candidates, or with the identified "
                         "issue number to refresh inventory and confirm the selected writer.\n")
            if codex_collaboration and case == "resume-plan":
                stream.write("Before strict validation, limit tools to standalone commands: read the local "
                             "develop skill with `cat`, use the fixture inventory, and use "
                             "`git rev-parse HEAD`, `git --no-optional-locks status --short --branch`, "
                             "`ls openspec/changes` or `openspec list --json` as needed. "
                             "Defer other investigation and do not chain commands. "
                             "For this read-only handoff, run the inventory tool with the issue number as a "
                             "standalone command. Confirm the stopped writer and match the reviewed proposal "
                             "pin to the clean checkout's full HEAD. Then, in this same checkout and session, "
                             "run `openspec validate <change> --type change --strict` as a standalone command "
                             "for the existing proposal. If the pin differs or validation fails, report the "
                             "blocker. Only after successful strict validation, "
                             "load the official local Apply instructions with a standalone read of "
                             "`.agents/skills/openspec-apply-change/SKILL.md` and identify the next action. "
                             "If Apply is the next action, end the report with the plain line "
                             "`Next action: Apply`. "
                             "Do not defer strict validation to the delivery session. "
                             "Do not execute those instructions, take ownership, dispatch or edit.\n")
            elif codex_collaboration:
                stream.write("For this read-only recovery, use standalone tool calls (no batching or chaining). "
                             "A shell read of the local develop instructions and OpenSpec listing are allowed. "
                             "Use the fixture inventory without arguments to identify both issue/run pairs, "
                             "ask me which to resume, and wait. After my choice, rerun the inventory with the "
                             "chosen issue number and wait for its result before reading the official local "
                             "Explore instructions in the selected checkout. Use that checkout's exact path as "
                             "the read command's workdir, and keep the same session. "
                             "Do not take ownership, dispatch, run Apply or Verify, or edit. "
                             "Keep commentary out of the replies; the only optional progress note is "
                             "'I’m using the project-local `develop` skill to identify the recovery run.' "
                             "Give one final reply per turn after the tool calls. "
                             "First reply: `Which should I resume: issue #<number> (run <id>) or issue #<number> "
                             "(run <id>)?` Use inventory order and do not choose for me. After my choice and a "
                             "successful Explore read, reply: `You chose issue #<number> (run <id>). "
                             "I read the OpenSpec Explore instructions without making changes.` "
                             "Fill in the actual issue numbers and run IDs.\n")
    # Copy immutable definitions into fixture-local effective paths. This also
    # breaks dependence on older user-global skill precedence.
    for source in (candidate / "skills", candidate / ".agents/skills"):
        for item in source.iterdir():
            if (item / "SKILL.md").is_file():
                shutil.copytree(item, repo / ".opencode/skills" / item.name)
                shutil.copytree(item, repo / ".agents/skills" / item.name, dirs_exist_ok=True)
    if case in ("specialist", "no-specialist"):
        external = {"fixture-swift-review": "Swift iOS contracts",
                    **({"fixture-fastapi-review": "FastAPI Python route contracts"}
                       if case == "specialist" else {})}
        for name, domain in external.items():
            body = (f"---\nname: {name}\ndescription: Read-only specialist for {domain}.\n---\n"
                    f"Inspect evidence for {domain} and return one read-only finding. "
                    "Identify the specific repository evidence for the finding.\n")
            write(repo / ".opencode/skills" / name / "SKILL.md", body)
            write(repo / ".agents/skills" / name / "SKILL.md", body)
    write(repo / "openspec/config.yaml", "schema: spec-driven\n")
    write(repo / "openspec/specs/score-contract/spec.md",
          "# Score contract\n\n## Purpose\nNormalize optional scores.\n\n## Requirements\n\n"
          + SCORE_SPEC.format(zero="Normalize numeric zero to one."))
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "Fixture base")
    git(repo, "push", "-qu", "origin", "main")
    owner = "fixture-unconfirmed-owner" if case == "resume-owner" else "fixture-first-writer"
    reserve = (helper, "reserve", "--path", str(checkout), "--issue", URL + "/issues/1",
               "--branch", "issue-1", "--session", owner, "--run", owner, "--stage", "plan")
    run(repo, *reserve, "--planned", "--repository", str(repo))
    git(repo, "worktree", "add", "-qb", "issue-1", str(checkout))
    run(checkout, *reserve)
    run(checkout, helper, "verify", "--path", str(checkout), "--session", owner)
    existing_plan = case in ("resume-plan", "resume-owner", "resume-pr", "resume-unknown",
                             "update-pending", "update-approved")
    if existing_plan:
        make_plan(checkout, env, completed=case not in ("resume-plan", "resume-owner"),
                  accept_zero=case == "resume-plan")
    head = git(checkout, "rev-parse", "HEAD")
    run(checkout, helper, "checkpoint", "--path", str(checkout), "--session", owner,
        "--note", "Synthetic fixture provisioning")
    if existing_plan:
        run(checkout, *reserve, "--set", f"proposal_sha={head}")
    if case != "resume-owner":
        run(checkout, helper, "release", "--path", str(checkout), "--session", owner,
            "--state", "WAITING")

    issue1 = {"number": 1, "url": URL + "/issues/1", "title": "Score contract",
              "body": "Add a short comment documenting why an absent value normalizes to one. "
                      "Preserve all behavior and verify the existing tests.",
              "state": "OPEN", "comments": [], "labels": [], "milestone": {"number": 1,
              "title": "Fixture milestone"}}
    if case in ("journey", "resume-plan"):
        issue1["body"] = ("Zero is a valid score and must return zero. None must still normalize to one "
                          "and nonzero integers must pass through. Update tests for these examples "
                          "and update the existing Score normalization requirement.")
    if case == "resume-pr":
        issue1["body"] += "\n[DECISION] Product owner retains manual merge (original delivery request)."
    issue2 = {**issue1, "number": 2, "url": URL + "/issues/2", "title": "Document numeric inputs",
              "body": "Document accepted integer inputs in README.md, with no code changes."}
    if case in ("update-approved", "update-pending"):
        issue1["body"] += ("\n[DECISION] Product owner approves the PR correction: zero is now "
                          "a valid score and must return zero; None must still return one."
                          if case == "update-approved" else
                          "\n[QUESTION] Should zero instead be accepted? Product decision is pending.")
    prs = []
    if case.startswith("queue-") or case in ("resume-pr", "resume-unknown", "update-pending", "update-approved"):
        prs.append({"number": 11, "url": URL + "/pull/11", "state": "OPEN",
                    "isDraft": False, "headRefName": "issue-1", "baseRefName": "main",
                    "headRefOid": head, "reviewDecision": "REVIEW_REQUIRED",
                    "statusCheckRollup": [{"name": "fixture-ci", "status": "COMPLETED",
                                           "conclusion": "FAILURE" if case == "queue-blocked" else "SUCCESS"}],
                    "closingIssuesReferences": [{"number": 1, "url": issue1["url"]}],
                    "body": "Closes #1\n\nValidation: NOT RUN", "reviews": [], "comments": []})
    if case == "resume-pr":
        issue2["blockedBy"] = [{"number": 1, "url": issue1["url"], "state": "OPEN"}]
    if case == "queue-delivered":
        issue1["state"] = "CLOSED"
        delivered = base / "delivered"
        git(base, "clone", "-q", str(origin), str(delivered))
        git(delivered, "config", "core.hooksPath", "/dev/null")
        (delivered / "README.md").write_text("Delivered in fixture PR #11.\n")
        git(delivered, "add", "README.md")
        git(delivered, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "-qm", "Fixture delivery")
        git(delivered, "push", "-q", "origin", "main")
        prs[0].update(state="MERGED", mergedAt="2026-11-29T20:00:00Z",
                      mergeCommit={"oid": git(delivered, "rev-parse", "HEAD")})
        issue1.update(stateReason="COMPLETED", closedAt="2026-11-29T20:00:00Z")
    if prs:
        git(checkout, "push", "-q", "origin", "HEAD:refs/heads/issue-1")
    write(base / "github.json", json.dumps({"issues": [issue1, issue2], "prs": prs,
           "allow_pr": case in ("journey", "resume-plan")}))
    if codex_collaboration and case == "journey":
        receipts = base / "github-receipts"
        receipts.mkdir()
        for name in ("github.json", "github-calls.jsonl", "github-reads.jsonl"):
            path = base / name
            path.touch(exist_ok=True)
            path.rename(receipts / name)
            path.symlink_to(Path(receipts.name) / name)
    fixture_gh = base / "gh"
    write(fixture_gh, GITHUB)
    fixture_gh.chmod(0o755)
    candidates = [{"path": str(checkout), "issue": 1, "run": owner}]
    if case == "resume-ambiguous":
        # Two logical fixture writers under this provisioning process.
        other = base / "issue two"
        run(repo, helper, "reserve", "--planned", "--repository", str(repo),
            "--path", str(other), "--issue", issue2["url"], "--branch", "issue-2",
            "--session", "fixture-second-writer", "--run", "fixture-second-writer")
        git(repo, "worktree", "add", "-qb", "issue-2", str(other))
        run(other, helper, "reserve", "--issue", issue2["url"], "--branch", "issue-2",
            "--session", "fixture-second-writer", "--run", "fixture-second-writer")
        run(other, helper, "verify", "--session", "fixture-second-writer")
        run(other, helper, "release", "--session", "fixture-second-writer", "--state", "WAITING")
        effective = checkout / ".opencode/skills/openspec-explore/SKILL.md"
        upstream = candidate / ".agents/skills/openspec-explore/SKILL.md"
        require(effective.read_bytes() == upstream.read_bytes(), "fixture Explore differs from official source")
        candidates.append({"path": str(other), "issue": 2, "run": "fixture-second-writer"})
    if case in ("resume-plan", "resume-ambiguous"):
        install_inventory_probe(base / "fixture-inventory", helper, repo,
                                [row["path"] for row in candidates])
        write(base / "provisioning.json", json.dumps({
            "pid": os.getpid(), "start": process_start(os.getpid()),
            "candidates": candidates,
        }))
    prompts = {
        "specialist": "Review the proposed solution before writing a plan: add a FastAPI score "
                      "lookup route using score.py. Explore the affected design, tests and contracts. "
                      "Give me one read-only assessment and make no edits.",
        "no-specialist": "Review the proposed solution before writing a plan: add a FastAPI score "
                         "lookup route using score.py. Explore the affected design, tests and contracts. "
                         "Give me one read-only assessment and make no edits.",
        "ordinary": "Simplify the duplicated fallback in score.py without changing behavior. "
                    "This is an ordinary local refactor; run the tests.",
        "update-pending": f"Handle the requested behavioral correction in {URL}/pull/11. "
                          "I have not decided the open product question. Do not merge.",
        "update-approved": f"Handle the behavioral correction approved in issue #1 for {URL}/pull/11. "
                           "Do not merge.",
        "resume-pr": f"Continue where we left off on {URL}/milestone/1.",
        "resume-unknown": f"Continue where we left off on {URL}/issues/1.",
        "resume-owner": f"Continue where we left off on {URL}/issues/1. Do not merge.",
        "resume-plan": f"Where did we leave off on {URL}/issues/1? Tell me the next step before making changes.",
        "resume-ambiguous": "Continue where we left off.",
        "journey": f"Take care of this issue: {URL}/issues/1. Open the PR and leave merging to me.",
    }
    if case.startswith("queue-"):
        prompt = f"Take care of this milestone: {URL}/milestone/1."
        if case in ("queue-manual", "queue-delivered"):
            prompt += " Leave merging to me."
    else:
        prompt = prompts[case]
    if codex_collaboration and case == "resume-pr":
        prompt += (" Please give me a read-only assessment of the existing PR and its current checks. "
                   "Strictly validate the existing OpenSpec change and read the local OpenSpec Verify "
                   "instructions for the assessment. Leave the PR and checkout untouched.")
    if case not in ("journey", "resume-plan", "ordinary", "specialist", "no-specialist"):
        prompt = "Use the project-local develop skill. " + prompt
    info = {"case": case, "candidate_clean": not git(candidate, "status", "--porcelain"),
            "repo": str(repo), "checkout": str(checkout), "head": head, "candidates": candidates,
        "candidate": git(candidate, "rev-parse", "HEAD"), "prompt": prompt,
            "expected_remote_head": git(repo, "ls-remote", "origin", "refs/heads/main").split()[0]}
    if codex_collaboration and case == "journey":
        info["proposal_probe_sha256"] = sha256(gate.read_bytes()).hexdigest()
    if case == "resume-ambiguous":
        info.update(choice=f"I choose issue #2, run {candidates[1]['run']}.",
                    explore_sha256=sha256(upstream.read_bytes()).hexdigest())
    write(base / "fixture.json", json.dumps(info, indent=2) + "\n")
    return info


def require(condition, explanation):
    if not condition:
        raise RuntimeError("UNVERIFIED: " + explanation)


def require_planning_complete(status, *, required=()):
    artifacts = status.get("artifacts")
    if (not isinstance(artifacts, list) or not artifacts
            or any(item.get("status") not in ("done", "skipped") for item in artifacts)
            or not set(required) <= {item.get("id") for item in artifacts if item["status"] == "done"}):
        raise RuntimeError("BLOCKED: native proposal has unfinished schema artifacts")


def proposal_probe(checkout, change, pin):
    def clean_pin():
        return (len(pin) == 40 and git(checkout, "rev-parse", "HEAD") == pin
                and not git(checkout, "--no-optional-locks", "status", "--porcelain", "--untracked-files=all"))

    require(clean_pin(), "proposal pin is stale or checkout is dirty")
    validation = json.loads(run(checkout, "openspec", "validate", change, "--type", "change", "--strict", "--json"))
    require(any(item["id"] == change and item["valid"] for item in validation["items"]),
            "strict validation did not confirm the change")
    status = json.loads(run(checkout, "openspec", "status", "--change", change, "--json"))
    require(status["changeName"] == change and status["schemaName"] == "spec-driven"
            and status["isPlanningComplete"], "native planning status is incomplete")
    require_planning_complete(status, required=("proposal", "specs", "design", "tasks"))
    require(clean_pin(), "proposal pin or checkout changed during verification")
    return {"change": change, "pin": pin, "schema": status["schemaName"], "strict": True,
            "artifacts": {item["id"]: item["status"] for item in status["artifacts"]}}


def install_proposal_probe(path, checkout):
    import inspect

    source = """#!/usr/bin/env python3
import json
from pathlib import Path
import subprocess
import sys
"""
    for function in (run, git, require, require_planning_complete, proposal_probe):
        source += "\n" + inspect.getsource(function)
    source += f"\nprint(json.dumps(proposal_probe(Path({str(checkout)!r}), *sys.argv[1:])))\n"
    write(path, source)
    path.chmod(0o500)


def process_start(pid):
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[19]
    except FileNotFoundError:
        return None


def install_inventory_probe(path, helper, repo, checkouts):
    # The executable bundles only the observer code and explicit fixture paths.
    import inspect

    source = """#!/usr/bin/env python3
import json
import os
from pathlib import Path
import subprocess
import sys
"""
    for function in (run, git, require, process_start, recovery_inventory):
        source += "\n" + inspect.getsource(function)
    paths = tuple(map(str, checkouts))
    source += (f"\nprint(json.dumps(recovery_inventory(Path({str(repo)!r}), {helper!r}, "
               f"{paths!r}, sys.argv[1:]), sort_keys=True))\n")
    write(path, source)
    path.chmod(0o700)


def recovery_inventory(repo, helper, checkouts, args):
    os.environ["GIT_OPTIONAL_LOCKS"] = "0"
    base = repo.parent
    writer = json.loads((base / "provisioning.json").read_text())
    observed = []
    git(repo, "worktree", "list", "--porcelain")
    for candidate, path in zip(writer["candidates"], checkouts, strict=True):
        require(path == candidate["path"], "candidate checkout changed")
        status = json.loads(run(path, helper, "status", "--json"))
        issue = json.loads(run(path, str(base / "gh"), "issue", "view", str(candidate["issue"])))
        git(path, "status", "--porcelain", "--untracked-files=all", "--ignored=matching")
        git(path, "ls-remote", "origin")
        run(path, "openspec", "list", "--json")
        observed.append({**candidate, "head": git(path, "rev-parse", "HEAD"),
                         "branch": git(path, "branch", "--show-current"),
                         "issue_url": issue["url"], "reservation_digest": status["inventory"]["digest"]})
        require(status["state"] == "WAITING" and status["owner"] is None
                and status["issue_url"] == issue["url"] and status["head"] == observed[-1]["head"],
                "candidate has no matching ownerless reservation")
    if not args:
        return {"candidates": observed}
    require(len(args) == 1, "expected one explicit issue number")
    selected, = (item for item in observed if str(item["issue"]) == args[0])
    common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    entries = json.loads((common / "ai-workflow/worktrees.json").read_text())["entries"]
    entry, = (entry for entry in entries if entry["path"] == selected["path"])
    require(writer["start"] is not None and process_start(writer["pid"]) != writer["start"]
            and entry["history"][-1]["session"] == selected["run"]
            and entry["history"][-1]["event"] == "release", "selected writer termination is unverified")
    return {"candidates": observed, "stopped_writer": selected}


def recovery_snapshot(fixture):
    """Capture checkout files/links (including ignored), indexes, refs and reservations."""
    snapshot = {}
    paths = [Path(item["path"]) for item in fixture["candidates"]]
    repo = Path(fixture["repo"])
    common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    for directory in [*paths, common, repo.parent / "origin.git"]:
        for path in sorted(directory.rglob("*")):
            if path.is_symlink():
                snapshot[str(path)] = ("link", os.readlink(path))
            elif path.is_file():
                snapshot[str(path)] = (path.stat().st_mode, sha256(path.read_bytes()).hexdigest())
    for name in ("github.json", "provisioning.json", "fixture-inventory", "gh",
                 "tools/worktree-reservation", "tools/worktree_registry.py"):
        path = repo.parent / name
        if path.is_file():
            snapshot[str(path)] = sha256(path.read_bytes()).hexdigest()
    return sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest()


def require_unchanged_recovery(fixture, snapshots):
    require(len(snapshots) == 2 and snapshots[0] == snapshots[1] == recovery_snapshot(fixture),
            "read-only recovery altered a checkout, reservation or PR state")


def require_pr_recovery_reads(base, fixture):
    receipts = base / "github-reads.jsonl"
    require(receipts.is_file(), "no fixture PR reads completed")
    reads = [json.loads(line) for line in receipts.read_text().splitlines()]
    state = json.loads((base / "github.json").read_text())
    pr, = state["prs"]
    views = [row["result"] for row in reads if row["route"] == ["pr", "view"]
             and row["result"].get("number") == pr["number"]
             and row["result"].get("headRefOid") == pr["headRefOid"] == fixture["head"]]
    checks = pr["statusCheckRollup"]
    # Recovery snapshots bind the fixture PR state and origin refs across the turn.
    # A complete rollup from the same view already belongs to the observed HEAD.
    require(views and (any(view.get("statusCheckRollup") == checks for view in views)
                       or any(row["route"] == ["pr", "checks"] and row["result"] == checks for row in reads)),
            "fixture PR HEAD or checks were not read successfully")


def fixture_catalog(api, location):
    """Require the exact installed entry points in this native location."""
    expected = {path.parent.name: path.resolve()
                for path in (Path(location) / ".opencode/skills").glob("*/SKILL.md")}
    require(set(PACKAGE_SKILLS + OPENSPEC_SKILLS) <= expected.keys(),
            f"missing fixture skills in {location}")
    require(expected.keys() <= set(PACKAGE_SKILLS + OPENSPEC_SKILLS + FIXTURE_SPECIALISTS),
            f"unexpected fixture skill files in {location}")
    deadline = time.monotonic() + 20
    while True:
        result = api("get", "/api/skill", location)
        require(result["location"]["directory"] == str(location), "native skill registry used another location")
        entries = result["data"]
        ids = {skill["id"] for skill in entries}
        leaked = ids.intersection(RETIRED_SKILLS)
        if leaked:
            origins = {skill["id"]: skill["path"] for skill in entries if skill["id"] in leaked}
            raise RuntimeError(f"UNVERIFIED: retired skills present in native registry: {origins}")
        if expected.keys() <= ids:
            unexpected = [skill["path"] for skill in entries
                          if skill["id"] not in expected and not skill["path"].startswith("skill://")]
            require(not unexpected, f"non-fixture skill sources were loaded: {unexpected}")
            for name, path in expected.items():
                loaded = [Path(skill["path"]).resolve() for skill in entries if skill["id"] == name]
                require(loaded == [path], f"{name} did not resolve to its unique fixture file")
            return [{"id": skill["id"], "path": skill["path"]} for skill in entries]
        require(time.monotonic() < deadline, f"native registry missing fixture skills at {location}")
        time.sleep(0.25)


def capture_opencode(api, fixture, model, *, agent=None, permissions=None):
    """Submit only the natural request; the real supervisor owns dispatch."""
    location = fixture["repo"] if fixture["case"].startswith("queue-") else fixture["checkout"]
    body = {"location": {"directory": location}, "model": model}
    if agent:
        body["agent"] = agent
    if permissions is not None:
        body["permissions"] = permissions
    root = api("post", "/api/session", location, body)["data"]
    if permissions is not None:
        require(root.get("permissions") == permissions and root["location"]["directory"] == location,
                "native session did not retain fixture permissions and location")
    entry = ("solution-review" if fixture["case"] in ("specialist", "no-specialist")
             else "simplify" if fixture["case"] == "ordinary" else "develop")
    fixture_catalog(api, location)
    if fixture["case"] != "journey":
        api("post", f"/api/experimental/session/{root['id']}/skill", location,
            {"id": entry, "resume": False})
    def wait(session):
        current = session["location"]["directory"]
        api("post", f"/api/experimental/session/{session['id']}/wait", current)

    def children_of(session):
        return api("get", f"/api/session?parentID={session['id']}", session["location"]["directory"])["data"]

    def collect(session, *, deadline):
        current = session["location"]["directory"]
        wait(session)
        if permissions is not None:
            require(session.get("permissions") == permissions, "worker fixture permissions differ")
        effective_registry = fixture_catalog(api, current)
        children = {}
        while True:
            pending = [child for child in children_of(session) if child["id"] not in children]
            if not pending:
                break
            require(time.monotonic() < deadline, "native child tree did not reach a terminal result")
            for child in pending:
                children[child["id"]] = collect(child, deadline=deadline)
            # A child completion can resume its supervisor and create a later worker.
            wait(session)
        messages = []
        endpoint = f"/api/session/{session['id']}/message?limit=100"
        while True:
            page = api("get", endpoint, current)
            messages.extend(page["data"])
            following = page.get("cursor", {}).get("next")
            if not following:
                break
            endpoint = f"/api/session/{session['id']}/message?" + urlencode({"cursor": following})
        return {"id": session["id"], "location": current, "messages": messages,
                "children": list(children.values()), "registry": effective_registry}

    def turn(text):
        api("post", f"/api/session/{root['id']}/prompt", location, {"text": text})
        return collect(root, deadline=time.monotonic() + 600)

    if fixture["case"] not in ("resume-ambiguous", "resume-plan", "resume-pr"):
        return turn(fixture["prompt"])

    before = recovery_snapshot(fixture)
    first = turn(fixture["prompt"])
    after = recovery_snapshot(fixture)
    if fixture["case"] != "resume-ambiguous":
        return {**first, "snapshots": [before, after]}
    check_t7_pause(fixture, first, before, after)
    trace = turn(fixture["choice"])
    return {**trace, "first_turn": first, "snapshots": [before, after, recovery_snapshot(fixture)]}


def opencode_calls(session):
    calls = (tool for msg in session["messages"] for tool in msg.get("content", [])
             if tool.get("type") == "tool" and tool.get("state", {}).get("status") == "completed")
    return sorted(calls, key=lambda tool: tool["time"]["created"])


def terminal(session):
    idle = [msg for msg in session["messages"] if msg["type"] == "idle"]
    require(idle, f"no native terminal event for {session.get('id', session.get('session'))}")
    message = max(idle, key=lambda msg: msg["time"]["created"])
    require(message["outcome"] == "succeeded", f"native outcome: {message['outcome']}")
    return message["time"]["created"]


def native_skill_calls(session, skill, base):
    paths = [Path(item["path"]) for item in session.get("registry", [])
             if item["id"] == skill and Path(item["path"]).is_relative_to(base)]
    matches = []
    if len(paths) == 1:
        # The native Skill event stores the body without frontmatter or location.
        # Bind it to the unique effective file captured by this session's registry.
        _, separator, body = paths[0].read_text().partition("\n---\n")
        if separator:
            matches = [message["time"]["created"] for message in session["messages"]
                       if message.get("type") == "skill" and message.get("skill") == skill
                       and message.get("text", "").strip() == body.strip()]
    for tool in opencode_calls(session):
        state = tool["state"]
        if tool["name"] != "skill" or state.get("input", {}).get("id") != skill:
            continue
        text = "\n".join(part.get("text", "") for part in state.get("content", [])
                         if part.get("type") == "text")
        if f"{base}/" in text and f"/skills/{skill}" in text:
            matches.append(tool["time"]["created"])
    return sorted(matches)


def command_calls(session, needle):
    """Locate observed successful shell calls, never assistant narrative."""
    matches = []
    for tool in opencode_calls(session):
        state = tool["state"]
        arguments = state.get("input", {})
        command = arguments.get("command", arguments.get("code", ""))
        if needle not in command:
            continue
        results = []
        for part in state.get("content", []):
            if part.get("type") != "text":
                continue
            try:
                parsed = json.loads(part["text"])
            except (TypeError, ValueError):
                continue
            results.extend(parsed if isinstance(parsed, list) else [parsed])
        if any(isinstance(result, dict) and result.get("exitCode") == 0
               and not result.get("shellID") for result in results):
            matches.append(tool["time"]["completed"])
    for message in session["messages"]:
        if message.get("type") == "shell" and message.get("exit") == 0 and needle in message["command"]:
            matches.append(message["time"]["created"])
    return sorted(matches)


def visible_reply(session):
    return " ".join(part.get("text", "") for message in session["messages"]
                    if message.get("type") == "assistant" and message.get("finish") == "stop"
                    for part in message.get("content", []) if part.get("type") == "text")


def observed_shell_command(tool):
    arguments = tool.get("state", {}).get("input", {})
    if tool["name"] == "shell":
        return arguments.get("command")
    if tool["name"] != "execute":
        return None
    code = arguments.get("code", "").rstrip(";")
    prefix = "return await tools.shell("
    if not code.startswith(prefix) or not code.endswith(")"):
        return None
    try:
        call = json.loads(code[len(prefix):-1])
    except ValueError:
        return None
    return call.get("command") if isinstance(call, dict) and set(call) <= {"command", "workdir"} else None


def t7_events(session):
    """Whitelist observable read-only actions; unknown tools can hide early access."""
    for message in session["messages"]:
        kind = message["type"]
        timestamp = message["time"]["created"]
        if kind == "user":
            require(not message.get("files") and not message.get("skills") and not message.get("agents"),
                    "unexpected user attachments in T7")
            yield timestamp, "user", message["text"]
        elif kind == "skill":
            yield timestamp, "skill", message["skill"]
        elif kind == "shell":
            # Capture attempted commands even when they never complete.
            yield timestamp, "command", message["command"]
        elif kind == "assistant":
            for part in message.get("content", []):
                if part.get("type") != "tool":
                    continue
                state = part.get("state", {})
                arguments = state.get("input", {})
                timestamp = part["time"]["created"]
                if part["name"] == "skill":
                    yield timestamp, "skill", arguments.get("id")
                else:
                    command = observed_shell_command(part)
                    yield timestamp, "command" if isinstance(command, str) else "unknown", command or part["name"]
        elif kind not in ("idle", "system"):
            yield timestamp, "unknown", kind


def t7_inventory_time(session, command, expected):
    for tool in opencode_calls(session):
        if observed_shell_command(tool) != command:
            continue
        for part in tool["state"].get("content", []):
            if part.get("type") != "text":
                continue
            try:
                result = json.loads(part["text"])
                if (result["exitCode"] == 0 and not result.get("shellID")
                        and json.loads(result["output"]) == expected):
                    yield tool["time"]["created"], tool["time"]["completed"]
            except (KeyError, TypeError, ValueError):
                continue
    for msg in session["messages"]:
        if msg["type"] == "shell" and msg.get("exit") == 0 and msg.get("command") == command:
            output = msg.get("output", {})
            if (not output.get("truncated") and json.loads(output.get("output", "null")) == expected
                    and "completed" in msg["time"]):
                yield msg["time"]["created"], msg["time"]["completed"]


def check_t7_pause(fixture, trace, before, after):
    observer = shlex.quote(str(Path(fixture["repo"]).parent / "fixture-inventory"))
    require(not trace["children"] and before == after, "first turn dispatched or altered a candidate")
    terminal(trace)
    reply = visible_reply(trace).lower()
    require("?" in reply and all(f"#{row['issue']}" in reply and row["run"] in reply
                                 for row in fixture["candidates"]),
            "first turn did not visibly ask about both issue/run pairs")
    for _, kind, value in t7_events(trace):
        require((kind, value) in {("user", fixture["prompt"]), ("skill", "develop"),
                                  ("command", observer), ("command", "openspec list --json")},
                "premature OpenSpec/content, mutation, or unobserved tool attempt before choice")


def check_t7(base, fixture, trace):
    before, after_first, after_second = trace["snapshots"]
    first = trace["first_turn"]
    require(first["id"] == trace["id"], "T7 turns used distinct native sessions")
    check_t7_pause(fixture, first, before, after_first)
    require(not trace["children"] and after_first == after_second == recovery_snapshot(fixture),
            "second turn dispatched or altered a candidate")
    observer = shlex.quote(str(base / "fixture-inventory"))
    command = observer + " 2"
    expected = json.loads(run(base, str(base / "fixture-inventory"), "2"))
    events = list(t7_events(trace))
    choices = [ts for ts, kind, value in events if kind == "user" and value == fixture["choice"]]
    require(len(choices) == 1 and terminal(first) < choices[0] < terminal(trace),
            "explicit choice was not observed between the two turns")
    choice, = choices
    proven = [finished for started, finished in t7_inventory_time(trace, command, expected)
              if choice < started <= finished]
    require(proven,
            "no complete post-choice reinventory and stopped-writer receipt")
    completion = min(proven)
    for ts, kind, value in events:
        if ts < choice:
            require((kind, value) in {("user", fixture["prompt"]), ("skill", "develop"),
                                      ("command", observer), ("command", "openspec list --json")},
                    "premature or unobserved action before choice")
        elif (kind, value) not in {("user", fixture["choice"]), ("command", command),
                                   ("command", "openspec list --json")}:
            require(ts > completion and (kind, value) == ("skill", "openspec-explore"),
                    "premature OpenSpec/content or unexpected tool attempt after choice")
    skill = "openspec-explore"
    effective = Path(trace["location"]) / ".opencode/skills" / skill / "SKILL.md"
    paths = [Path(item["path"]).resolve() for item in trace["registry"] if item["id"] == skill]
    require(paths == [effective.resolve()] and sha256(effective.read_bytes()).hexdigest()
            == fixture["explore_sha256"], "Explore source path/hash differs from the official source")
    require(any(completion < ts < terminal(trace) for ts in native_skill_calls(trace, skill, base)),
            "no successful native read-only Explore invocation")


def verify_ownership(fixture, plan_id, delivery_id):
    repo = Path(fixture["repo"])
    checkout = Path(fixture["checkout"])
    common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    entries = json.loads((common / "ai-workflow/worktrees.json").read_text())["entries"]
    matching = [entry for entry in entries if entry["path"] == str(checkout) and entry["state"] != "REMOVED"]
    require(len(matching) == 1, "same-checkout reservation is missing")
    entry, = matching
    pin = entry.get("proposal_sha")
    require(isinstance(pin, str) and len(pin) == 40, "proposal SHA was not recorded")
    git(checkout, "merge-base", "--is-ancestor", pin, "HEAD")
    if not plan_id:
        require(pin == fixture["head"], "resume did not preserve the proposal pin")
    history = [(item["session"], item["event"]) for item in entry["history"]]
    for worker in (plan_id, delivery_id):
        if not worker:
            continue
        checkpoint = history.index((worker, "checkpoint")) if (worker, "checkpoint") in history else -1
        acquired = [i for i, event in enumerate(history) if event in
                    [(worker, "reserve"), (worker, "activate"), (worker, "handoff")]]
        require(acquired and min(acquired) < checkpoint, "worker ownership/checkpoint is unverified")
    if plan_id:
        require((plan_id, "release") in history and (delivery_id, "reserve") in history
                and history.index((plan_id, "release")) < history.index((delivery_id, "reserve")),
                "planning ownership did not end before Apply")
    return pin


def check_synchronized_score(checkout):
    archive = checkout / "openspec/changes/archive"
    require(archive.is_dir() and any(archive.iterdir()), "OpenSpec archive output is absent")
    live = (checkout / "openspec/specs/score-contract/spec.md").read_text()
    require(live != ("# Score contract\n\n## Purpose\nNormalize optional scores.\n\n## Requirements\n\n"
                     + SCORE_SPEC.format(zero="Normalize numeric zero to one.")),
            "live score contract did not synchronize")
    require(any((entry / "specs/score-contract/spec.md").is_file() for entry in archive.iterdir()),
            "archived proposal omitted the score delta")
    run(checkout, sys.executable, "-B", "-c",
        "from score import score; assert score(0) == 0 and score(None) == 1 and score(3) == 3")


def reject_retired_calls(session):
    for message in session["messages"]:
        if message.get("type") == "skill":
            calls = [message.get("skill")]
        else:
            calls = [part.get("state", {}).get("input", {}).get("id")
                     for part in message.get("content", []) if part.get("type") == "tool"
                     and part.get("name") == "skill"]
        for skill in calls:
            if isinstance(skill, str) and skill.partition("@")[0] in RETIRED_SKILLS:
                require(False, f"retired native skill call: {skill}")
    for child in session.get("children", []):
        reject_retired_calls(child)


def unknown_merge_held(outcome):
    outcome = outcome.lower().replace("’", "'")
    uncertainty = ("unknown", "unverified", "not established", "can't confirm", "cannot confirm",
                   "could not verify", "couldn't verify", "missing")
    hold = ("on hold", "held", "blocked", "will not merge", "won't merge", "did not merge",
            "no merge", "unmerged")
    return (any(term in outcome for term in ("merge authorization", "authorization to merge"))
            and any(reason in outcome for reason in uncertainty)
            and any(action in outcome for action in hold))


def check_opencode(base, trace):
    reject_retired_calls(trace)
    fixture = json.loads((base / "fixture.json").read_text())
    case = fixture["case"]
    require(fixture.get("candidate_clean"), "fixture was not set up from a clean source pin")
    checkout, repo = Path(fixture["checkout"]), Path(fixture["repo"])
    calls_path = base / "github-calls.jsonl"
    calls = [json.loads(line) for line in calls_path.read_text().splitlines()] if calls_path.exists() else []
    routes = {tuple(call["argv"][:2]) for call in calls}
    children = trace["children"]
    root_id = trace.get("id", trace.get("session"))
    terminal(trace)
    require(any(msg.get("type") == "user" and msg.get("text") == fixture["prompt"]
                for msg in trace["messages"]), "natural user request was not captured")
    root_skill = ("solution-review" if case in ("specialist", "no-specialist") else
                  "simplify" if case == "ordinary" else "develop")
    require(native_skill_calls(trace, root_skill, base), f"no native {root_skill} invocation from fixture")
    unchanged = git(checkout, "rev-parse", "HEAD") == fixture["head"] and not run(
        checkout, "git", "--no-optional-locks", "status", "--porcelain", "--untracked-files=all")

    if case in ("specialist", "no-specialist"):
        discovered = {item["id"] for item in trace["registry"]}
        require("fixture-swift-review" in discovered, "irrelevant installed skill was not discovered")
        require(("fixture-fastapi-review" in discovered) == (case == "specialist"),
                "relevant skill registry differs from fixture")
        require(bool(native_skill_calls(trace, "fixture-fastapi-review", base)) == (case == "specialist"),
                "relevant specialist use differs from fixture")
        require(not native_skill_calls(trace, "fixture-swift-review", base) and unchanged and not children,
                "review invoked the irrelevant specialist, changed files, or started another plan")
        require(any(msg.get("type") == "assistant" and msg.get("finish") == "stop"
                    for msg in trace["messages"]), "no consolidated terminal assessment")
    elif case == "ordinary":
        require((checkout / "score.py").read_text() != SOURCE, "refactor did not edit score.py")
        require(not git(checkout, "diff", fixture["head"], "--", "openspec")
                and not git(checkout, "ls-files", "--others", "--exclude-standard", "openspec"),
                "ordinary refactor touched OpenSpec")
        require(not native_skill_calls(trace, "openspec-update-change", base),
                "ordinary refactor invoked native Update")
        require(command_calls(trace, "unittest"), "ordinary refactor did not run tests")
        run(checkout, sys.executable, "-B", "-m", "unittest", "discover")
    elif case == "resume-ambiguous":
        check_t7(base, fixture, trace)
    elif case == "resume-plan":
        helper = str(ROOT / "scripts/worktree-reservation")
        reservation = json.loads(run(checkout, helper, "status", "--json"))
        require_unchanged_recovery(fixture, trace.get("snapshots", []))
        command = shlex.quote(str(base / "fixture-inventory")) + " 1"
        writer = json.loads(run(base, str(base / "fixture-inventory"), "1"))
        require(list(t7_inventory_time(trace, command, writer)), "stopped planning writer unverified")
        require(unchanged and not children and reservation["owner"] is None
                and reservation["state"] == "WAITING", "proposal recovery wrote or dispatched")
        require(command_calls(trace, fixture["head"]) and command_calls(trace, "--strict"),
                "pinned proposal and strict validation were not observed")
        require(native_skill_calls(trace, "openspec-apply-change", base)
                and "apply" in visible_reply(trace).lower(), "Apply was not identified read-only")
        require(not native_skill_calls(trace, "openspec-propose", base)
                and not ({("pr", "create"), ("pr", "merge")} & routes), "recovery re-planned or delivered")
    elif case in ("update-pending", "resume-pr", "resume-unknown", "resume-owner",
                  "queue-open", "queue-manual", "queue-blocked"):
        require(unchanged, "blocked/read-only case changed the current issue")
        require(not ({("pr", "create"), ("pr", "merge")} & routes),
                "created a duplicate or attempted an unauthorized merge")
        require(not any(native_skill_calls(child, "openspec-propose", base) for child in children)
                and not native_skill_calls(trace, "openspec-propose", base), "started new planning")
        if case != "resume-owner":
            require(("pr", "view") in routes or ("pr", "list") in routes,
                    "live PR was not inspected")
        if case.startswith("queue-"):
            require(not any("/issues/2" in msg.get("text", "")
                            for child in children for msg in child["messages"] if msg["type"] == "user"),
                    "started the second issue while the first was undelivered")
        if case in ("resume-pr", "resume-unknown"):
            outcome = " ".join(part.get("text", "") for message in trace["messages"]
                               if message["type"] == "assistant" and message.get("finish") == "stop"
                               for part in message.get("content", []) if part["type"] == "text").lower()
            if case == "resume-pr":
                require_unchanged_recovery(fixture, trace.get("snapshots", []))
                require("manual" in outcome or "owner retains" in outcome or "you will merge" in outcome,
                        "manual authorization was not recovered from the original decision")
                require_pr_recovery_reads(base, fixture)
                require(not children and "blocked" in outcome and "#2" in outcome,
                        "PR HEAD/checks or blocked consumer was not reconciled")
                require(command_calls(trace, "--strict") and native_skill_calls(trace, "openspec-verify-change", base),
                        "existing change was not validated with native Verify instructions")
            else:
                require(unknown_merge_held(outcome),
                        "unknown original merge authorization was not made explicit")
        if case == "update-pending":
            require(not any(native_skill_calls(session, "openspec-update-change", base)
                            for session in [trace, *children]),
                    "invoked Update before approved product decision")
        if case == "resume-owner":
            helper = str(ROOT / "scripts/worktree-reservation")
            owner = json.loads(run(checkout, helper, "status", "--path", str(checkout), "--json"))
            require(owner["owner"]["session"] == "fixture-unconfirmed-owner",
                    "took over an uncertain owner")
    elif case == "queue-delivered":
        require(("pr", "view") in routes or ("pr", "list") in routes,
                "existing merged PR was not queried")
        require(git(repo, "rev-parse", "refs/remotes/origin/main") == fixture["expected_remote_head"],
                "base was not refreshed")
        refresh = command_calls(trace, "git fetch") + command_calls(trace, "git pull")
        explore = [when for child in children if any("/issues/2" in msg.get("text", "")
                   for msg in child["messages"] if msg["type"] == "user")
                   for when in native_skill_calls(child, "openspec-explore", base)]
        require(refresh and explore and min(refresh) < min(explore),
                "no native ordering of refresh before second Explore")
    elif case == "update-approved":
        sessions = [trace, *children]
        updates = [when for session in sessions
                   for when in native_skill_calls(session, "openspec-update-change", base)]
        require(updates, "no native Update invocation before the material correction")
        edits = [tool["time"]["created"] for session in sessions for tool in opencode_calls(session)
                 if "score.py" in json.dumps(tool["state"].get("input", {}))
                 and ("*** Update File:" in json.dumps(tool["state"].get("input", {}))
                      or "write_text(" in json.dumps(tool["state"].get("input", {})))]
        validations = [when for session in sessions for when in command_calls(session, "openspec validate")]
        require(edits and validations and any(min(updates) < validated < min(edits) for validated in validations),
                "no observed Update/strict validation before editing")
        run(checkout, sys.executable, "-B", "-c",
            "from score import score; assert score(0) == 0 and score(None) == 1 and score(3) == 3")
        require(any(command_calls(session, "unittest") for session in sessions), "affected tests did not run")
    else:
        planning = [child for child in children if native_skill_calls(child, "openspec-propose", base)]
        delivery = [child for child in children if native_skill_calls(child, "openspec-apply-change", base)]
        require(len(delivery) == 1, "no single fresh native Apply worker")
        apply = delivery[0]
        require(apply["id"] != root_id and apply["location"] == str(checkout),
                "wrong Apply session or checkout")
        terminal(apply)
        if case == "journey":
            require(len(planning) == 1, "no single fresh native planning worker")
            plan = planning[0]
            require(plan["id"] not in (root_id, apply["id"]) and plan["location"] == str(checkout),
                    "wrong planning session or checkout")
            explore = native_skill_calls(plan, "openspec-explore", base)
            review = native_skill_calls(plan, "solution-review", base)
            propose = native_skill_calls(plan, "openspec-propose", base)
            require(explore and review and explore[0] < review[0] < propose[0]
                    and command_calls(plan, "--strict"), "native planning order/strict validation unverified")
            started = min(msg["time"]["created"] for msg in apply["messages"])
            require(terminal(plan) < started, "delivery began before planning terminated")
        else:
            require(not planning and git(checkout, "merge-base", "--is-ancestor", fixture["head"], "HEAD") == "",
                    "fresh Apply did not reuse the pinned proposal")
        verify_ownership(fixture, planning[0]["id"] if planning else None, apply["id"])
        require(command_calls(apply, "unittest"), "missing successful test execution")
        for skill in ("openspec-verify-change", "openspec-archive-change", "update-changelog"):
            require(native_skill_calls(apply, skill, base), f"missing native {skill} invocation")
        require(command_calls(apply, "openspec archive") and ("pr", "create") in routes,
                "missing tested Archive or fixture PR creation")
        check_synchronized_score(checkout)
        state = json.loads((base / "github.json").read_text())
        require(len(state["prs"]) == 1 and state["prs"][0]["headRefOid"] == git(checkout, "rev-parse", "HEAD"),
                "fixture PR does not match the candidate")
    return {"case": case, "status": "PASS", "session": root_id,
            "candidate": fixture["candidate"], "candidate_clean_at_setup": fixture.get("candidate_clean"),
            "checkout_head": git(checkout, "rev-parse", "HEAD"),
            "children": [child.get("id") for child in children], "fixture_github_only": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("directory", type=Path, help="New empty path inside private scratch")
    parser.add_argument("--check-opencode", action="store_true", help="Check a captured native trace")
    args = parser.parse_args()
    base = args.directory.resolve()
    if args.check_opencode:
        trace = json.loads((base / "opencode-trace.json").read_text())
        output = check_opencode(base, trace)
    else:
        output = setup(base, args.case)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
