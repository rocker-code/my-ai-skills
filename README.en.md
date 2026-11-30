# AI Engineering Workflow

[Português (Brasil)](README.md) · English

Skills and tools for issue-driven AI development. GitHub records decisions and delivery; OpenSpec structures planning and implementation.

## Workflow

The workflow starts with the Web agent: describe your need, and the skills inspect context and create/refine the GitHub issue. The CLI agent then receives the issue or milestone and handles planning, implementation and review.

OpenSpec is the required lifecycle: Explore → Propose → Apply → Verify → Archive. [`develop`](skills/develop/SKILL.md) coordinates two distinct native sessions in the same isolated checkout: planning, then implementation and delivery.

The package distributes `create-issue`, `refine-issue`, `develop`, `solution-review`, [`engineering-judgment`](skills/engineering-judgment/SKILL.md), `simplify`, and `update-changelog`. The `develop` skill loads `engineering-judgment` in the implementation session to keep the work proportional to scope and actual risks. Official OpenSpec skills are supplied separately by the project profile.

### Resume after an interruption

In a **new native OpenCode or Codex session**, from the relevant checkout, say **“continue where you left off”** or supply an issue/milestone URL. `develop` reconciles Git/GitHub, OpenSpec, evidence and checkout ownership before resuming. Ambiguous scope or ownership blocks writes; an interrupted test needs conclusive evidence. Switching agents transfers durable artifacts and requires verification that the old writer stopped.

![AI Engineering Workflow: from an idea to a Web-authored issue, then CLI planning, implementation, validation and merge.](docs/images/fluxo-my-ai-skills.en.svg)

[See the full workflow in the wiki](https://github.com/rocker-code/my-ai-skills/wiki/Workflow-guide).

## Install or refresh

Use [skills.sh](https://skills.sh) with Node.js and npm. To run `develop`, have Git, `gh`, Python 3.10+, OpenSpec 2.x, and the selected OpenCode or Codex CLI available. Authenticate the agent and GitHub separately.

```bash
npx skills add rocker-code/my-ai-skills -g -a opencode -a codex -s '*'
```

Repeat the same command to fetch the repository's current skill catalog, including newly added skills. Use one `-a` option to target a single agent. Each skill carries its own resources. The `develop` helpers run from its installed `scripts/` directory using Python. OpenSpec provides its official skills through the project's native profile.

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
- Protocol: skills/create-issue/references/ISSUE_AUTHORING.md
- Visual design, when applicable: skills/create-issue/references/VISUAL_ARTIFACTS.md

For status questions, use current GitHub evidence read-only. Report the blocker
and one next action. Perform local package updates only on explicit request
using the skills.sh command in the repository README; a Web agent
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

Open a new session of the selected agent. On first use in a project, the agent checks OpenSpec 2.x integration and asks for specific authorization before initialization or update; global installation does not modify projects. Check discovery and invocation of the official `openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-verify-change`, and `openspec-archive-change` skills; legacy `/opsx-*` commands are not required. Enable Verify through the official profile, preserving existing workflows; use `--scope project` in fixtures when supported. Preserve configured tools, customized files and config/specs/changes; block conflicts without forcing. Codex uses native skills (`$skill-name`) and verified fresh executions; it neither requires OpenCode nor simulates its API.

Ask **“Take care of this issue: URL”** or **“Take care of this milestone: URL”**; add **“no merge”** for manual integration. The workflow plans with OpenSpec, implements, tests, prepares the PR and reviews; default merge happens only after required checks pass. The agent needs GitHub access and isolated sessions/worktrees to run the full flow.

PR preparation invokes `update-changelog` to record meaningful changes under **Unreleased**, updating the existing file or creating `CHANGELOG.md`. You can also ask “generate the changelog” directly.

[Workflow guide and other resources](https://github.com/rocker-code/my-ai-skills/wiki/Workflow-guide) · [Wiki](https://github.com/rocker-code/my-ai-skills/wiki)
