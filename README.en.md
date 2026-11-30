# AI Engineering Workflow

[Português (Brasil)](README.md) · English

Skills and tools for issue-driven AI development. GitHub records decisions and delivery; OpenSpec structures planning and implementation.

## Workflow

The workflow starts with the Web agent: describe your need, and the skills inspect context and create/refine the GitHub issue. The CLI agent then receives the issue or milestone and handles planning, implementation and review.

OpenSpec is the required lifecycle: Explore → Propose → Apply → Verify → Archive. [`develop`](skills/develop/SKILL.md) coordinates two distinct native sessions in the same isolated checkout: planning, then implementation and delivery.

The package distributes `create-issue`, `refine-issue`, `develop`, `solution-review`, [`engineering-judgment`](skills/engineering-judgment/SKILL.md), `simplify`, and `update-changelog`. The `develop` skill loads `engineering-judgment` in the implementation session to keep the work proportional to scope and actual risks. Official OpenSpec skills are supplied separately by the project profile.

### Resume after an interruption

In a **new native OpenCode or Codex session**, from the relevant checkout, say **“continue where you left off”** or supply an issue/milestone URL. `develop` reconciles Git/GitHub, OpenSpec, evidence and checkout ownership before resuming. Ambiguous scope or ownership blocks writes; an interrupted test needs conclusive evidence. Switching agents transfers durable artifacts and requires verification that the old writer stopped.

After an updated global installation, `worktree-reservation verify --session <id>` verifies ownership from any checkout subdirectory; pass `--path <checkout>` to select another worktree and `--json` for automation. The caller must provide its own session. Before updating, use `~/.local/share/my-ai-skills/active/scripts/worktree-reservation` with an explicit `--path`.

![AI Engineering Workflow: from an idea to a Web-authored issue, then CLI planning, implementation, validation and merge.](docs/images/fluxo-my-ai-skills.en.svg)

[See the full workflow in the wiki](https://github.com/rocker-code/my-ai-skills/wiki/Workflow-guide).

## Install or update

Linux/macOS prerequisites: Git, Python 3.10+, `curl`, `gh`, `jq`, and only the selected agent on `PATH`: OpenCode V2 or Codex CLI with `exec --json/--cd/--ephemeral/--sandbox`. OpenSpec **2.x** is required **to use the workflow**, but it need not be preinstalled: the installer checks an existing CLI without replacing it, rejects 1.x with directions to update it through its original provider, or installs the official standalone distribution for your user when missing. Authenticate GitHub and the agent separately. Preflight/version/help do not prove authentication, model execution, subagents or independent review.

Run the installer directly from GitHub:

```bash
curl -fsSL https://raw.githubusercontent.com/rocker-code/my-ai-skills/main/scripts/install.sh | sh -s -- --agent opencode
```

The script installs the latest `main` revision. It downloads the **installer** from immutable commit `d1c9f27d757e62e2cab82f156b10fad25dda3574`, verifies SHA-256 `92fbc187da5e71af1ac5380e6be466d061da26f799ca23512ca94ca01608b310`, and then installs the current revision, including the global `worktree-reservation` command.
That commit must remain an ancestor of `main`: integrate this PR with a **merge commit**, never squash/rebase, so the launcher and its pinned object are published together. If `curl` fails, it reports the error, but the pipeline may still report success without installing anything. **This check does not verify the launcher itself when fetched from `main`**: review [its code](scripts/install.sh) before running it, or use the [verified entrypoint](#verified-entrypoint) below for stronger assurance.

To **update to the latest `main` revision**, run this only when you want an update:

```bash
curl -fsSL https://raw.githubusercontent.com/rocker-code/my-ai-skills/main/scripts/update.sh | sh
```

**Both commands install the latest revision when run.** `update.sh` simply makes the intent to update explicit; it trusts current `main` and invokes the same verified installer. Neither updates in the background. Do not use `npx skills update` or the active installation's installer to update the bundle.

For a fresh installation, use `--agent codex` instead of `--agent opencode` for Codex only; repeat `--agent opencode --agent codex` for both. There is no autodetection or implicit default. Updates without flags preserve the verified selection; later explicit selection is **additive**, including at the same revision. Omitting an agent never removes it; a missing retained runtime blocks with a diagnostic.

Codex `config.toml` inspection uses bundled **Tomli 2.5.0** (pure Python, MIT), identical on Python 3.10+ and in the standalone bootstrap, without pip, ambient packages or an extra download. [Provenance, full license and offline inspection](scripts/vendor/TOMLI.md). Equivalent TOML spellings disabling canonical skills require explicit reconciliation; invalid documents, UTF-8/types or size (1 MiB)/parser limits block without exposing values, changing config/auth or partially publishing. This does not resolve the runtime's entire effective configuration/precedence. OpenCode-only does not load the parser.

One canonical snapshot lives at `${XDG_DATA_HOME:-$HOME/.local/share}/my-ai-skills/versions/<SHA>`, with shared `active`. Schema 2 manifests record **available** integrations, files/modes/origin; schema 2 `guidance.json` binds the active revision to **installed** agents, paths and managed-block hashes. Legacy OpenCode schema 1 installations are verified against trusted Git before migration, without rewriting old versions. OpenCode links live at `${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills`; Codex links at `$HOME/.agents/skills` (not relocated by CODEX_HOME), with guidance at `${CODEX_HOME:-$HOME/.codex}/AGENTS.md`. Both point to the same `active/skills`. Inconsistent partial state after interruption blocks the next publication; orphan links aren't adopted merely because they look managed.

Config/auth/hooks stay untouched. Changed CODEX_HOME/XDG, symlink ancestors, uncertain origins, duplicate/disabled skills or `AGENTS.override.md` shadowing guidance require explicit reconciliation. A collision in either agent prevents publication to both; failures roll back only proven own effects. Local diagnosis with `--project` does not authorize edits; `--baseline-revision` and `--reconcile-path` authorize only baseline-identical paths, with backups.

Use the disposable OpenCode and Codex scripts in `tests/smoke_global_*.py` for native bootstrap diagnostics. Discovery and invocation alone are not the full `develop` journey. Full runtime evidence requires an explicitly authorized effective profile and budget, a supervisor handling a natural request, and native evidence from both workers. Fixture GitHub does not prove hosted checks, review or merge.

For an authorized native journey, run the corresponding script with `--case journey --authorized-model --provider-url <endpoint> --model <id>`; `--case resume-plan` exercises recovery. The fixture provider is explicit (OpenAI-compatible for OpenCode, Responses API for Codex); use an isolated approved endpoint and an optional dedicated `MY_AI_SKILLS_SMOKE_API_KEY`. These runners do not reuse a personal login. The supervisor needs native worker capability, and a failed or incomplete native receipt remains unverified.

Python caches (`__pycache__`, `.pyc`, `.pyo`) do not block updates. Extra regular files and directories are preserved in the previous version, with a notice, when switching revisions; they are not migrated. Modified or missing managed files and unexpected symlinks still block updates. The target version retains strict validation of unknown extra entries.

### Verified entrypoint

To avoid executing a mutable launcher, check the provenance of the literal SHA/digest above and use this command after publication. It installs the **pinned revision**, not the latest `main`. Change only `--revision` to another previously reviewed full SHA to select another package; select the agent or both as explained above. Never derive the digest from the downloaded bytes themselves.

```bash
( tmp=$(mktemp) && trap 'rm -f "$tmp"' EXIT &&
  curl -fsSL 'https://raw.githubusercontent.com/rocker-code/my-ai-skills/d1c9f27d757e62e2cab82f156b10fad25dda3574/scripts/install-global' -o "$tmp" &&
  python3 -c 'import hashlib,sys;sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==sys.argv[2] else 1)' "$tmp" '92fbc187da5e71af1ac5380e6be466d061da26f799ca23512ca94ca01608b310' &&
  python3 "$tmp" --revision d1c9f27d757e62e2cab82f156b10fad25dda3574 --agent codex )
```

## Configure the Web agent project

To use both skills in project conversations, make a GitHub connector or equivalent authorized integration available with access to `rocker-code/my-ai-skills` and the target repositories. Copy the block below into the **Web agent's project instructions** (ChatGPT, Claude or equivalent). It directs the agent to current GitHub instructions; it does not automatically install skills or change account settings.

You do not need to attach skill files to every conversation when the connector can read them. Detailed rules live in versioned protocols: updates become available after merging into `main`. Update the project configuration if this routing text itself changes. If source access fails, the agent must report which files it could not read instead of claiming to have applied the latest version.

The same text can be used in ChatGPT, Claude or another agent that accepts persistent project descriptions. Capabilities depend on the environment: reading instructions does not grant GitHub access or permission to create issues. Without a write integration, the agent may prepare a draft while stating that it was not published.

If your Web project is already configured, replace the old instruction block with the one below after merge. The global CLI update cannot change instructions saved in the Web project.

### Instructions to copy

```text
# Rocker Code — Project Instructions

This project uses AI Engineering Workflow, available at
https://github.com/rocker-code/my-ai-skills, as its reference
for software engineering and GitHub issue management.

## Web agent skills (ChatGPT, Claude or equivalent)

Use these instructions in ChatGPT, Claude or another agent with project instructions.
Use the same issue authoring skills as the CLI. Read access is required for the
workflow and target repositories. Issue changes require an authorized GitHub integration.

At the start of each issue creation or review task, use the available GitHub
integration to read the current main version of the relevant skill and shared protocol:

- Creation: skills/create-issue/SKILL.md
- Review/refinement: skills/refine-issue/SKILL.md
- Protocol: protocol/ISSUE_AUTHORING.md
- Visual design, when applicable: protocol/VISUAL_ARTIFACTS.md

For status questions, use current GitHub evidence read-only. Report the blocker
and one next action. Perform local package updates only on explicit request
using the verified CLI instructions in the repository README; a Web agent
cannot update a local installation.

Also read the necessary references linked by these files. Reuse the reads within
the same task; refresh them after relevant changes. If a source is inaccessible,
report the limitation and do not invent its contents.

## Working agreement

- Apply the relevant skill to natural requests without requiring a command.
- Follow the shared authoring standard and the target repository's conventions.
- Ask only about material unresolved decisions, and verify authorized changes in GitHub.
- Hand off implementation to the project's CLI workflow with native OpenSpec.

## Working style

Accept natural requests such as:
- "Create an issue for..."
- "Analyze issue #123."
- "Answer the question in this issue."
- "Review the milestone's issues."
- "Update the specification using the attached design."

Do not require the user to repeat these instructions.
```

## Simplified lifecycle

OpenSpec is the sole lifecycle: Explore → Propose → Apply → Verify → Archive. The package integrates GitHub, project/M2T tests and delivery without separate audit/ready gates. Execute one issue at a time, including planning; subagents stay within the active issue. Reuse valid independent review of the final HEAD. No routine GitHub execution comments are posted. Optional `simplify` addresses concrete maintainability problems while preserving behavior.

Priorities: clear code using existing architecture, effective verification and meaningful untracked improvements. Official Verify is the default when supported and never replaces tests/CI/reviews. A missing skill does not prove incompatibility: inspect `openspec config list`, preserve the union of current workflows plus `verify` in the `custom` profile (`openspec config set workflows '[...]'` and `openspec config set profile custom`), inspect global effects and `openspec update --dry-run --json` before an authorized update. Preserve customization and report real limitations without a custom verifier. OpenSpec generates the official skills locally, including Verify; a fresh clone does not include these files.

## Legacy metrics

The `workflow-event` and `workflow-report` commands were removed. There is no workflow timing collection, analytics or automatic operational commentary. Old comments and archived files remain historical and are not active sources. Progress and recovery use Git/GitHub/OpenSpec, supported runtime, checkout ownership and existing test proofs.

## Use

The installer and updater verify the package, each selected integration, and OpenSpec at the end. Open a new session of the selected agent. On first use in a project, the agent checks OpenSpec 2.x integration and asks for specific authorization before initialization or update; global installation does not modify projects. Check discovery and invocation of the official `openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-verify-change`, and `openspec-archive-change` skills; legacy `/opsx-*` commands are not required. Enable Verify through the official profile, preserving existing workflows; use `--scope project` in fixtures when supported. Preserve configured tools, customized files and config/specs/changes; block conflicts without forcing. Codex uses native skills (`$skill-name`) and verified fresh executions; it neither requires OpenCode nor simulates its API.

Ask **“Take care of this issue: URL”** or **“Take care of this milestone: URL”**; add **“no merge”** for manual integration. The workflow plans with OpenSpec, implements, tests, prepares the PR and reviews; default merge happens only after required checks pass. The agent needs GitHub access and isolated sessions/worktrees to run the full flow.

PR preparation invokes `update-changelog` to record meaningful changes under **Unreleased**, updating the existing file or creating `CHANGELOG.md`. You can also ask “generate the changelog” directly.

[Workflow guide and other resources](https://github.com/rocker-code/my-ai-skills/wiki/Workflow-guide) · [Legacy per-project installation](https://github.com/rocker-code/my-ai-skills/wiki/Legacy-installation) (not needed for global installation) · [Wiki](https://github.com/rocker-code/my-ai-skills/wiki)
