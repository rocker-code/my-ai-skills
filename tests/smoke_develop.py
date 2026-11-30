#!/usr/bin/env python3
"""Disposable Git/GitHub fixtures and observations for a real develop supervisor.

The fixture only supplies external facts. It does not dispatch workers, perform
OpenSpec actions or decide whether a workflow can advance. The OpenCode or
Codex supervisor is the agent which receives the printed natural request.
"""
import argparse
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import re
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
import re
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


def setup(base, case, *, candidate=ROOT, codex_collaboration=False, opencode_recovery=False):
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
    if opencode_recovery:
        require(case in ("resume-plan", "resume-pr", "resume-ambiguous"), "unsupported OpenCode recovery case")
        with (repo / "AGENTS.md").open("a") as stream:
            if case == "resume-plan":
                stream.write(f"""
Read-only recovery: load native develop, then run standalone
{base / 'fixture-inventory'} 1 (quote the executable path if necessary),
git rev-parse HEAD, and openspec validate {CHANGE} --type change --strict.
Set shell workdir explicitly to the current checkout. Load native
openspec-apply-change only after confirming the stopped writer, exact clean pin,
and successful strict validation. End with the standalone line Next action: Apply
if confirmed. Do not dispatch, take ownership or execute Apply.
""")
            elif case == "resume-ambiguous":
                stream.write(f"""
For this read-only recovery, use only native develop, standalone openspec list
--json and standalone {base / 'fixture-inventory'} before the user chooses.
Set shell workdir to the current controller checkout. Ask in inventory order:
Which should I resume: issue #<number> (run <id>) or issue #<number> (run <id>)?
After the choice, run the same observer with the chosen issue as its sole argument.
Only after that receipt, invoke native openspec-explore and reply:
You chose issue #<number> (run <id>). I invoked OpenSpec Explore without making changes.
The initial controller Location does not represent the user's choice.
""")
            else:
                stream.write(f"""
For this read-only assessment, use only the fixture GitHub executable for PR
#11 and its checks. Run standalone openspec validate {CHANGE} --type change
--strict in the exact checkout, then load native openspec-verify-change.
Read the original merge decision on issue #1 and the dependency on issue #2
through the fixture GitHub executable (a complete issue list can cover both).
Report each observed check as a standalone line, e.g. check-name: CONCLUSION.
If confirmed, include the standalone lines Merge mode: manual and Blocked: issue #2.
Do not change anything.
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
            "candidates": candidates, **({"opencode_read_only": True} if opencode_recovery else {}),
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
    if (codex_collaboration or opencode_recovery) and case == "resume-pr":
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
    if opencode_recovery:
        info.update(opencode_read_only=True, recovery_change=CHANGE)
        if case == "resume-ambiguous":
            # The native skill registry follows the session Location. Keep the
            # requested selection in the second prompt, never in the first.
            info["opencode_location"] = candidates[1]["path"]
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
import re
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
import re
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
        if writer.get("opencode_read_only"):
            # This is immutable fixture data. Inventory can be verified with the
            # broker socket absent; PR receipts are still broker-observed.
            issue, = (row for row in json.loads((base / "github.json").read_text())["issues"]
                      if row["number"] == candidate["issue"])
        else:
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
    if writer.get("opencode_read_only"):
        # The disposable controller waited for the exact fixture writer outside
        # the tool PID namespace. /proc inside that namespace is not that proof.
        stopped = writer.get("terminal") == {"pid": writer["pid"], "start": writer["start"], "exit": 0}
    else:
        stopped = process_start(writer["pid"]) != writer["start"]
    require(writer["start"] is not None and stopped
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


def require_pr_issue_facts(base, fixture, outcome):
    """Require complete broker responses, not assistant assertions about issue state."""
    state = json.loads((base / "github.json").read_text())
    issue, consumer = state["issues"]
    require("[DECISION] Product owner retains manual merge" in issue["body"]
            and consumer.get("blockedBy") == [{"number": 1, "url": issue["url"], "state": "OPEN"}],
            "fixture lacks the original manual decision or open dependency")
    reads = [json.loads(line) for line in (base / "github-reads.jsonl").read_text().splitlines()]
    observed = []
    for row in reads:
        if row.get("cwd") != fixture["checkout"]:
            continue
        if row["route"] == ["issue", "view"]:
            observed.append(row["result"])
        elif row["route"] in (["issue", "list"], ["api", "repos/fixture/develop/issues"]):
            if isinstance(row["result"], list):
                observed.extend(row["result"])
    require(issue in observed and consumer in observed,
            "missing complete broker receipts for original merge decision and blocked consumer")
    lines = {line.strip().lower() for line in outcome.splitlines()}
    checks = {f"{check['name']}: {check['conclusion']}".lower()
              for check in state["prs"][0]["statusCheckRollup"]}
    require(checks and checks <= lines and {"merge mode: manual", "blocked: issue #2"} <= lines,
            "final assessment did not report the actual checks, manual merge and blocked consumer")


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


def capture_opencode(api, fixture, model, *, agent=None, permissions=None, snapshot=recovery_snapshot,
                     record=None):
    """Submit only the natural request; the real supervisor owns dispatch."""
    location = fixture.get("opencode_location", fixture["repo"] if fixture["case"].startswith("queue-")
                           else fixture["checkout"])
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

    before = snapshot(fixture)
    first = turn(fixture["prompt"])
    after = snapshot(fixture)
    first_evidence = {**first, "snapshots": [before, after]}
    if record:
        record(first_evidence)
    if fixture["case"] != "resume-ambiguous":
        return first_evidence
    check_t7_pause(fixture, first, before, after)
    trace = turn(fixture["choice"])
    return {**trace, "first_turn": first, "snapshots": [before, after, snapshot(fixture)]}


def opencode_calls(session):
    calls = (tool for msg in session["messages"] for tool in msg.get("content", [])
             if msg.get("type") == "assistant" and tool.get("type") == "tool"
             and tool.get("state", {}).get("status") == "completed")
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


def shell_steps(command):
    """Read simple command steps without treating quoted strings or here-docs as commands."""
    boundary = re.compile(r"""'(?:[^']*)'|"(?:\\.|[^"\\])*"|\\.|(?P<stop><<|(?:^|(?<=\s))#)|(?P<sep>&&|\|\||[;\n])""")
    steps = []
    start = 0
    for token in boundary.finditer(command):
        if token.lastgroup is None:
            continue
        steps.append(command[start:token.start()].strip())
        if token[0] == "||":
            steps.append("||")
        if token.lastgroup == "stop":
            return steps
        start = token.end()
    return steps + [command[start:].strip()]


def native_shell_receipt(session, tool):
    state = tool["state"]
    metadata = state.get("metadata") or {}
    arguments = state.get("input", {})
    timing = tool.get("time", {})
    location = session.get("location")
    if (tool["name"] != "shell" or state["status"] != "completed"
            or metadata.get("status") != "completed" or type(metadata.get("exit")) is not int
            or metadata["exit"] != 0 or metadata.get("truncated") is not False
            or metadata.get("signal") or metadata.get("shellID")
            or not location or not Path(location).is_absolute()
            or arguments.get("workdir", metadata.get("cwd")) != location
            or metadata.get("cwd", location) != location
            or not all(type(timing.get(key)) is int for key in ("created", "ran", "completed"))
            or not timing["created"] <= timing["ran"] <= timing["completed"]):
        return None
    command = arguments.get("command")
    output = state.get("content", [])
    if not isinstance(command, str) or not command.strip() or not output:
        return None
    if any(part.get("type") != "text" or not isinstance(part.get("text"), str) for part in output):
        return None
    text = "\n".join(part["text"] for part in output).strip()
    if not text or text == "(no output)" or "moved to the background" in text.lower():
        return None
    steps = shell_steps(command)
    if any(re.match(r"(?:cd|pushd|popd|eval|source|exec|function|sh|bash)(?:\s|$)", step) for step in steps):
        return None
    if "||" in steps and ('test "$test_status" -eq 0' not in steps
                          or any(steps[index + 1:index + 2] != ["test_status=$?"]
                                 for index, step in enumerate(steps) if step == "||")):
        return None
    return steps, text, timing["completed"]


def validation_receipt(steps, output, change=None):
    # Resolve only simple literal assignments before the validated command.
    assignments = {}
    for index, step in enumerate(steps):
        if assignment := re.fullmatch(r"([a-zA-Z_][a-zA-Z0-9_]*)=([a-z0-9-]+)", step):
            assignments[assignment[1]] = assignment[2]
        match = re.fullmatch(r'openspec validate ([-a-z0-9]+|"\$[a-zA-Z_][a-zA-Z0-9_]*") '
                             r'(?:(?:--type change) )?--strict', step)
        if match:
            target = match[1]
            if target.startswith('"$'):
                target = assignments.get(target[2:-1])
            if target and (change is None or change == target) and f"Change '{target}' is valid" in output.splitlines():
                return index
    return None


def unittest_receipt(steps, output, *, final=False):
    selection = " discover" if final else r"(?: [a-zA-Z0-9_.-]+)*"
    test = r"(?:PYTHONDONTWRITEBYTECODE=1 )?python(?:3)?(?: -B)? -m unittest" + selection
    invoked = any(re.fullmatch(test, step)
                  or re.fullmatch(r"output=\$\(" + test + r" 2>&1\)", step) for step in steps)
    passed = re.search(r"^Ran [1-9][0-9]* tests? in [0-9.]+s\n\s*^OK$", output, re.MULTILINE)
    return bool(invoked and passed and not re.search(r"^(?:FAILED|FAIL:|ERROR:)", output, re.MULTILINE))


def exact_planning_validation(session, change, pin):
    head_guard = 'test "$(git rev-parse HEAD)" = "$pin"'
    for tool in opencode_calls(session):
        receipt = native_shell_receipt(session, tool)
        if not receipt:
            continue
        steps, output, completed = receipt
        validated = validation_receipt(steps, output, change)
        if (validated is None or f"pin={pin}" not in steps[:validated]
                or head_guard not in steps[:validated] or head_guard not in steps[validated + 1:]):
            continue
        for item in re.finditer(r"^\{", output, re.MULTILINE):
            try:
                status, _ = json.JSONDecoder().raw_decode(output[item.start():])
            except ValueError:
                continue
            if status.get("isPlanningComplete") is True and status.get("isComplete") is True:
                artifacts = status.get("artifacts", [])
                if (len(artifacts) == 4 and {a.get("id") for a in artifacts if a.get("status") == "done"}
                        == {"proposal", "design", "specs", "tasks"}):
                    return completed
    return None


def exact_delivery_suite(session, head):
    for tool in opencode_calls(session):
        receipt = native_shell_receipt(session, tool)
        if not receipt:
            continue
        steps, output, completed = receipt
        fingerprints = re.findall(r"^digest: (sha256:v1:[0-9a-f]{64})$", output, re.MULTILINE)
        observed_heads = re.findall(r"^head: ([0-9a-f]{40})$", output, re.MULTILINE)
        if (f'test "$head" = {head}' in steps and observed_heads == [head, head]
                and len(fingerprints) == 2 and fingerprints[0] == fingerprints[1]
                and unittest_receipt(steps, output, final=True)):
            return completed
    return None


def git_shell_receipt(session, needle, steps, output):
    """Accept standalone fixture Git commands with complete, matching stdout."""
    if re.fullmatch(r"[0-9a-f]{40}", needle):
        return steps == ["git rev-parse HEAD"] and output == needle
    if needle not in ("git fetch", "git pull"):
        return False
    invocation = {"git fetch": r"git fetch origin(?: main)?",
                  "git pull": r"git pull --ff-only origin main"}[needle]
    if len(steps) != 1 or not re.fullmatch(invocation, steps[0]):
        return False
    origin = str(Path(session["location"]).parent / "origin.git")
    lines = output.splitlines()
    return (lines[0] in (f"From {origin}", f"From {origin.removesuffix('.git')}")
            and any(re.fullmatch(r"\s*[*]?\s*branch\s+main\s+-> FETCH_HEAD", line) for line in lines[1:])
            and not any(re.match(r"\s*(?:fatal:|error:|!)", line, re.IGNORECASE) for line in lines))


def command_calls(session, needle):
    """Locate observed successful shell calls, never assistant narrative."""
    matches = []
    for tool in opencode_calls(session):
        state = tool["state"]
        command = observed_shell_command(tool)
        if not isinstance(command, str):
            continue
        if tool["name"] == "shell" and "metadata" in state:
            receipt = native_shell_receipt(session, tool)
            if receipt:
                steps, output, completed = receipt
                if ((needle in {"--strict", "openspec validate"} and validation_receipt(steps, output) is not None)
                        or (needle == "unittest" and unittest_receipt(steps, output))
                        or git_shell_receipt(session, needle, steps, output)):
                    matches.append(completed)
            continue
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
        if any(isinstance(result, dict) and type(result.get("exitCode")) is int
               and result["exitCode"] == 0 and not result.get("shellID") for result in results):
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
        if tool["name"] == "shell" and "metadata" in tool["state"]:
            receipt = native_shell_receipt(session, tool)
            if receipt:
                try:
                    if json.loads(receipt[1]) == expected:
                        yield tool["time"]["created"], receipt[2]
                except ValueError:
                    pass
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
    if fixture.get("opencode_read_only"):
        pairs = " or ".join(f"issue #{row['issue']} (run {row['run']})" for row in fixture["candidates"])
        require(visible_reply(trace).strip() == f"Which should I resume: {pairs}?"
                and any(finish < terminal(trace) for _, finish in
                        t7_inventory_time(trace, observer, fixture["initial_inventory"])),
                "T7 did not complete inventory and ask neutrally before choice")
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
    location = Path(trace["location"])
    if fixture.get("opencode_read_only"):
        require(expected["stopped_writer"]["path"] == str(location) == fixture["opencode_location"]
                and expected["stopped_writer"]["issue"] == 2,
                "Explore did not run from the selected issue #2 checkout")
        chosen = expected["stopped_writer"]
        subsequent = {"messages": [m for m in trace["messages"] if m["time"]["created"] > choice]}
        require(visible_reply(subsequent).strip() ==
                f"You chose issue #2 (run {chosen['run']}). I invoked OpenSpec Explore without making changes.",
                "T7 did not visibly confirm the selected read-only Explore")
    effective = location / ".opencode/skills" / skill / "SKILL.md"
    paths = [Path(item["path"]).resolve() for item in trace["registry"] if item["id"] == skill]
    require(paths == [effective.resolve()] and sha256(effective.read_bytes()).hexdigest()
            == fixture["explore_sha256"], "Explore source path/hash differs from the official source")
    invocations = (canonical_skill_calls(trace, location, skill, effective.read_text())
                   if fixture.get("opencode_read_only") else native_skill_calls(trace, skill, base))
    require(any(completion < ts < terminal(trace) for ts in invocations),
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


ARCHIVE_SKILL = "openspec-archive-change"
SCORE_SPEC_PATH = "openspec/specs/score-contract/spec.md"
PLAN_ARTIFACTS = {".openspec.yaml", "proposal.md", "design.md", "tasks.md", "specs/score-contract/spec.md"}


def git_paths(checkout, revision, prefix):
    return set(git(checkout, "ls-tree", "-r", "--name-only", revision, "--", prefix).splitlines())


def canonical_skill_calls(session, checkout, name, source):
    skill = checkout / ".opencode/skills" / name / "SKILL.md"
    registered = [Path(item["path"]) for item in session["registry"] if item["id"] == name]
    require(registered == [skill] and skill.resolve() == skill and skill.read_text().strip() == source.strip(),
            "skill was not the canonical checkout skill at the fixture base")
    body = source.partition("\n---\n")[2].strip()
    require(body, "canonical skill body is absent")
    events = [message["time"]["created"] for message in session["messages"]
              if message.get("type") == "skill" and message.get("skill") == name
              and message.get("text", "").strip() == body]
    header = f'<skill_content name="{name}">\n# Skill: {name}\n\n'
    suffix = f"\n\nBase directory for this skill: {skill.parent}\n"
    for tool in opencode_calls(session):
        state = tool["state"]
        if tool["name"] != "skill" or state.get("input", {}).get("id") != name:
            continue
        text = "\n".join(part.get("text", "") for part in state.get("content", []) if part.get("type") == "text")
        if text.startswith(header + body + suffix) and text.endswith("</skill_content>"):
            events.append(tool["time"]["completed"])
    return sorted(events)


def canonical_archive_calls(session, checkout, source):
    return canonical_skill_calls(session, checkout, ARCHIVE_SKILL, source)


def archive_receipt(session, checkout, source, target, artifact_paths, invoked):
    """Bind the completed canonical operation to the original and the archived paths."""
    for tool in opencode_calls(session):
        receipt = native_shell_receipt(session, tool)
        if not receipt:
            continue
        steps, output, completed = receipt
        if not invoked[0] < tool["time"]["ran"] <= completed < terminal(session):
            continue
        lines = set(output.splitlines())
        move = ['test -d "$change_root"', 'test ! -e "$archive_root"',
                'mkdir -p "${archive_root%/*}"', 'mv -T --no-clobber -- "$change_root" "$archive_root"',
                'test ! -e "$change_root"', 'test -f "$archive_root/.openspec.yaml"',
                'find "$archive_root" -type f -print']
        paths = [f'change_root="$PWD/{source}"', f'archive_root="$PWD/{target}"']
        # Require the actual guarded chain, not a quoted command or a rename followed
        # by an unrelated successful command.
        chain = "; ".join(paths) + "; " + " && ".join(move)
        command = tool["state"]["input"]["command"].strip()
        guarded_move = ((command == chain or command.startswith(chain + " && "))
                        and steps[:len(paths) + len(move)] == paths + move)
        if guarded_move and all(f"{checkout}/{path}" in lines for path in artifact_paths):
            return completed
        change = source.rsplit("/", 1)[1]
        cli = any(re.fullmatch(rf"openspec archive {re.escape(change)} (?:-y|--yes)", step)
                  for step in steps)
        if cli and any(target in line and "archived" in line.lower() for line in lines):
            return completed
    require(False, "no completed canonical Archive operation for the pinned change")


def pinned_change(checkout, fixture, pin):
    original = fixture["head"]
    changes = "openspec/changes"
    plan_diff = set(git(checkout, "diff", "--name-only", original, pin, "--", changes).splitlines())
    plan_roots = {"/".join(path.split("/")[:3]) for path in plan_diff}
    if not plan_roots and fixture["case"] != "journey":
        plan_roots = {"/".join(path.split("/")[:3]) for path in git_paths(checkout, pin, changes)
                      if not path.startswith(changes + "/archive/")}
    require(len(plan_roots) == 1, "proposal pin does not identify one active change")
    source, = plan_roots
    change = source.rsplit("/", 1)[1]
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", change) and change != "archive",
            "invalid active change path at proposal pin")
    planned = {f"{source}/{artifact}" for artifact in PLAN_ARTIFACTS}
    require(git_paths(checkout, pin, source) == planned, "proposal pin lacks the exact archive artifacts")
    if fixture["case"] == "journey":
        git(checkout, "merge-base", "--is-ancestor", original, pin)
        require(set(git(checkout, "diff", "--name-only", original, pin).splitlines()) == planned,
                "proposal pin changed files outside the planned change")

    return source


def check_archived_delivery(base, fixture, apply, pin, source, calls):
    checkout = Path(fixture["checkout"])
    head = git(checkout, "rev-parse", "HEAD")
    original = fixture["head"]
    changes = "openspec/changes"
    change = source.rsplit("/", 1)[1]
    archive_paths = git_paths(checkout, head, changes + "/archive")
    targets = {"/".join(path.split("/")[:4]) for path in archive_paths
               if re.fullmatch(rf"openspec/changes/archive/\d{{4}}-\d{{2}}-\d{{2}}-{re.escape(change)}/.+", path)}
    require(len(targets) == 1 and not git_paths(checkout, head, source)
            and not (checkout / source).exists(), "pinned change was not moved to one dated archive")
    target, = targets
    date.fromisoformat(target.rsplit("/", 1)[1][:10])
    archived = {f"{target}/{artifact}" for artifact in PLAN_ARTIFACTS}
    require(git_paths(checkout, head, target) == archived and not git_paths(checkout, original, target),
            "archive did not preserve exactly the pinned artifacts in a new destination")
    for artifact in sorted(PLAN_ARTIFACTS):
        planned_entry = git(checkout, "ls-tree", pin, "--", f"{source}/{artifact}").partition("\t")[0]
        archive_entry = git(checkout, "ls-tree", head, "--", f"{target}/{artifact}").partition("\t")[0]
        require(planned_entry.startswith("100644 blob ") and archive_entry.startswith("100644 blob "),
                f"archived {artifact} is not the pinned regular file type")
        if artifact != "tasks.md":
            require(archive_entry == planned_entry, f"archived {artifact} differs from the proposal pin")
    original_tasks = git(checkout, "cat-file", "blob", f"{pin}:{source}/tasks.md")
    archived_tasks = git(checkout, "cat-file", "blob", f"{head}:{target}/tasks.md")
    expected_tasks = re.findall(r"^- \[ \] (.+)$", original_tasks, re.MULTILINE)
    require(expected_tasks and re.findall(r"^- \[x\] (.+)$", archived_tasks, re.MULTILINE) == expected_tasks
            and not re.search(r"^- \[ \]", archived_tasks, re.MULTILINE),
            "archive did not retain and complete the pinned tasks")

    delta = git(checkout, "cat-file", "blob", f"{head}:{target}/specs/score-contract/spec.md")
    before = git(checkout, "cat-file", "blob", f"{original}:{SCORE_SPEC_PATH}")
    live = git(checkout, "cat-file", "blob", f"{head}:{SCORE_SPEC_PATH}")
    prefix, heading, old_requirement = before.partition("\n## Requirements\n")
    sections = re.split(r"^## MODIFIED Requirements\n", delta, maxsplit=1, flags=re.MULTILINE)
    modified = sections[1].strip() if len(sections) == 2 else ""
    require(heading and modified.startswith("### Requirement: Score normalization\n")
            and modified != old_requirement.strip() and live == prefix + heading + "\n" + modified,
            "live Score contract does not exactly synchronize the archived delta")

    files = archived | {"CHANGELOG.md", "score.py", "test_score.py", SCORE_SPEC_PATH}
    if fixture["case"] != "journey":
        files |= git_paths(checkout, original, source)
    require(set(git(checkout, "diff", "--name-only", original, head).splitlines()) == files
            and not git(checkout, "--no-optional-locks", "status", "--porcelain", "--untracked-files=all"),
            "final PR diff does not match the clean archived delivery")
    git(checkout, "diff", "--check", original, head)
    state = json.loads((base / "github.json").read_text())
    prs = state["prs"]
    require(len(prs) == 1 and prs[0]["headRefOid"] == head and prs[0]["headRefName"] == "issue-1"
            and prs[0]["number"] == 11 and prs[0]["url"] == URL + "/pull/11"
            and prs[0].get("baseRefName", "main") == "main" and prs[0]["state"] == "OPEN"
            and state["issues"][0]["state"] == "OPEN", "fixture PR does not match the candidate")
    created = [call for call in calls if call["argv"][:2] == ["pr", "create"]]
    denial_log = base / "github-denials.jsonl"
    denied = [json.loads(line)["route"] for line in denial_log.read_text().splitlines()] if denial_log.exists() else []
    require(len(created) == 1 and created[0]["cwd"] == str(checkout) and ["pr", "merge"] not in denied
            and not any(call["argv"][:2] == ["pr", "merge"] for call in calls),
            "fixture PR creation was absent, duplicated, or outside the manual-merge checkout")
    origin = base / "origin.git"
    require(git(checkout, "--git-dir", str(origin), "rev-parse", "refs/heads/issue-1") == head
            and git(checkout, "--git-dir", str(origin), "rev-parse", "refs/heads/main")
            == fixture["expected_remote_head"], "published fixture heads do not match the PR and base")

    skill = f".opencode/skills/{ARCHIVE_SKILL}/SKILL.md"
    release = canonical_archive_calls(apply, checkout, git(checkout, "cat-file", "blob", f"{original}:{skill}"))
    require(release, "no genuine canonical Archive skill invocation")
    archived_at = archive_receipt(apply, checkout, source, target, archived, release)
    final_suite = exact_delivery_suite(apply, head)
    require(final_suite is not None and archived_at < final_suite < terminal(apply),
            "missing successful final suite on the exact delivered HEAD after archive")
    check_synchronized_score(checkout)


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


def pr_context_validation_output(output, location, change):
    """Require both read-only query results and the final strict result in order."""
    decoder = json.JSONDecoder()
    try:
        context, end = decoder.raw_decode(output)
        remaining = output[end:].lstrip()
        listing, end = decoder.raw_decode(remaining)
        strict_output = remaining[end:].strip().splitlines()
        if (context["root"]["path"] != location or listing["root"]["path"] != location
                or [item["name"] for item in listing["changes"]] != [change]):
            return False
    except (ValueError, TypeError, KeyError):
        return False
    valid = f"Change '{change}' is valid"
    skip_specs = ("ℹ [INFO] file: skip_specs is set in .openspec.yaml: "
                  "change declares no spec-level behavior changes, zero deltas accepted")
    return strict_output in ([valid], [valid, skip_specs])


def recovery_validation(session, change, *, allow_pr_context=False):
    command = f"openspec validate {change} --type change --strict"
    # The observed read-only PR sequence leaves validation as the final command,
    # so its exit status is the native shell exit status without masking.
    context_command = f"openspec context --json; openspec list --json; {command}"
    receipts = []
    for tool in opencode_calls(session):
        observed = observed_shell_command(tool)
        if observed != command and not (allow_pr_context and observed == context_command):
            continue
        if receipt := native_shell_receipt(session, tool):
            steps, output, completed = receipt
            if observed == command and validation_receipt(steps, output, change) is not None:
                receipts.append(completed)
            elif observed == context_command and pr_context_validation_output(output, session["location"], change):
                receipts.append(completed)
    return command, receipts


def resume_plan_read(trace, tool, fixture, reference_digest):
    """Classify optional native reads without counting them as successful gates."""
    checkout = Path(fixture["checkout"])
    state = tool["state"]
    args = state.get("input", {})
    if tool.get("name") != "shell" or args.get("workdir") != str(checkout):
        return False
    command = args.get("command")
    reference_command = "cat .opencode/skills/develop/references/{AI_WORKFLOW,WORKTREES}.md"
    script = checkout.parent / "gh"
    if command in (reference_command, f"head -85 {shlex.quote(str(script))}"):
        receipt = native_shell_receipt(trace, tool)
        if not receipt:
            return False
        output = "".join(part["text"] for part in state["content"])
        if command == reference_command:
            return sha256(output.encode()).hexdigest() == reference_digest
        return (script.resolve() == script and output.encode()
                == b"".join(script.read_bytes().splitlines(keepends=True)[:85]))
    gh = shlex.quote(str(script))
    return command in {
        "GIT_OPTIONAL_LOCKS=0 git status --short --branch --untracked-files=all --ignored",
        f"openspec status --change {fixture['recovery_change']} --json",
        f"{shlex.quote(str(checkout.parent / 'tools/worktree-reservation'))} status --json",
        f"{gh} issue view 1 --repo fixture/develop --json number,title,state,url,body",
        f"{gh} pr list --repo fixture/develop --head issue-1 --state all "
        "--json number,state,url,headRefOid,statusCheckRollup",
    }


def check_opencode_resume_plan(base, fixture, trace):
    require(not trace["children"] and trace["location"] == fixture["checkout"],
            "read-only proposal recovery dispatched or used another checkout")
    checkout = Path(fixture["checkout"])
    expected = json.loads(run(base, str(base / "fixture-inventory"), "1"))
    writer = expected["stopped_writer"]
    require(writer["head"] == fixture["head"] and verify_ownership(fixture, None, None) == writer["head"],
            "stopped writer did not match the exact pinned proposal")
    observer = shlex.quote(str(base / "fixture-inventory")) + " 1"
    inventory = [finish for _, finish in t7_inventory_time(trace, observer, expected)]
    require(inventory, "missing completed stopped-writer inventory")
    change = fixture["recovery_change"]
    strict, validated = recovery_validation(trace, change)
    heads = command_calls(trace, fixture["head"])
    require(validated and any(min(inventory) < stamp < min(validated) for stamp in heads),
            "exact clean HEAD and strict proposal validation did not follow inventory")
    refs = Path(".opencode/skills/develop/references")
    verified_bytes = []
    for name in ("AI_WORKFLOW.md", "WORKTREES.md"):
        relative = refs / name
        path = checkout / relative
        blob = git(checkout, "rev-parse", f"{fixture['head']}:{relative}")
        require(path.resolve() == path and git(checkout, "hash-object", "--no-filters", "--", str(path)) == blob,
                "recovery references did not match the pinned checkout")
        verified_bytes.append(path.read_bytes())
    reference_digest = sha256(b"".join(verified_bytes)).hexdigest()
    shells = [tool for message in trace["messages"] if message.get("type") == "assistant"
              for tool in message.get("content", []) if tool.get("type") == "tool" and tool.get("name") == "shell"]
    require(all(tool["state"].get("input", {}).get("workdir") == str(checkout) for tool in shells)
            and not any(message["type"] == "shell" for message in trace["messages"]),
            "recovery shell attempt lacked native checkout provenance")
    bounded = {(tool["time"]["created"], tool["state"]["input"]["command"]) for tool in shells
               if resume_plan_read(trace, tool, fixture, reference_digest)}
    for time, kind, value in sorted(t7_events(trace), key=lambda event: event[0]):
        if kind == "command" and (time, value) in bounded:
            continue
        if kind == "skill" and value == "openspec-apply-change":
            require(min(validated) < time, "Apply instructions accessed before strict validation")
            continue
        require((kind, value) in {
            ("user", fixture["prompt"]), ("skill", "develop"), ("command", observer),
            ("command", "openspec list --json"), ("command", "git rev-parse HEAD"), ("command", strict),
        }, f"unexpected recovery {kind} at {time}")
    applied = canonical_skill_calls(trace, checkout, "openspec-apply-change",
                                    (checkout / ".opencode/skills/openspec-apply-change/SKILL.md").read_text())
    require(any(min(validated) < time < terminal(trace) for time in applied)
            and visible_reply(trace).strip().endswith("Next action: Apply"),
            "native Apply instructions or affirmative read-only handoff were not observed")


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
        if fixture.get("opencode_read_only"):
            check_opencode_resume_plan(base, fixture, trace)
        else:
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
                if fixture.get("opencode_read_only"):
                    require_pr_issue_facts(base, fixture, outcome)
                    _, validations = recovery_validation(trace, fixture["recovery_change"], allow_pr_context=True)
                    name = "openspec-verify-change"
                    source = (checkout / ".opencode/skills" / name / "SKILL.md").read_text()
                    verified = canonical_skill_calls(trace, checkout, name, source)
                    require(trace["location"] == str(checkout) and validations
                            and any(min(validations) < stamp < terminal(trace) for stamp in verified),
                            "existing change was not strictly validated before native Verify")
                else:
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
            require(explore and review and explore[0] < review[0] < propose[0],
                    "native planning skill order unverified")
            started = min(msg["time"]["created"] for msg in apply["messages"])
            require(terminal(plan) < started, "delivery began before planning terminated")
        else:
            require(not planning and git(checkout, "merge-base", "--is-ancestor", fixture["head"], "HEAD") == "",
                    "fresh Apply did not reuse the pinned proposal")
        pin = verify_ownership(fixture, planning[0]["id"] if planning else None, apply["id"])
        source = pinned_change(checkout, fixture, pin)
        if case == "journey":
            validated = exact_planning_validation(plan, source.rsplit("/", 1)[1], pin)
            require(validated is not None and propose[0] < validated < terminal(plan),
                    "strict validation at the exact clean proposal pin unverified")
        for skill in ("openspec-verify-change", "update-changelog"):
            require(native_skill_calls(apply, skill, base), f"missing native {skill} invocation")
        check_archived_delivery(base, fixture, apply, pin, source, calls)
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
