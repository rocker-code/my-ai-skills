# Set up AI Engineering Workflow

[Português (Brasil)](setup.md) · English

## CLI agents

Install or update the skills globally with [skills.sh](https://skills.sh). You need Node.js 22.20 or later and npm.

| Agent | Install flag | Start |
|---|---|---|
| OpenCode | `-a opencode` | `opencode` |
| Codex CLI | `-a codex` | `codex` |
| Claude Code | `-a claude-code` | `claude` |
| Google Gemini CLI | `-a gemini-cli` | `gemini` |

To install for Claude Code and Gemini CLI:

```bash
npx skills add rocker-code/my-ai-skills -g -a claude-code -a gemini-cli -s '*'
```

Keep only the flags for the agents you use. Claude Code and Gemini CLI can load the skills. The complete `develop` workflow with separate native planning and delivery sessions is documented for OpenCode and Codex. [Native execution details](../skills/develop/references/AI_WORKFLOW.md#native-execution-boundaries)

Gemini CLI still accepts API key authentication. Google retired sign-in for individual accounts, including Google AI Pro and Ultra, and directs those users to Antigravity CLI. [Google’s notice](https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals) · [Agent Skills in Gemini CLI](https://geminicli.com/docs/cli/skills/)

## OpenSpec and GitHub

For the complete workflow, install Git, GitHub CLI (`gh`), Python 3.10+, and OpenSpec 2.x. Authenticate your coding agent and run `gh auth login`.

At first use, the agent checks the OpenSpec integration and asks for authorization if it needs to initialize or update the project. OpenSpec supplies its official skills through the project profile.

## Web agents

In ChatGPT, Claude, or another Web agent with persistent project instructions, enable GitHub access to this repository and your target repositories. Paste the block below into the project instructions. Publishing or editing issues requires GitHub write access.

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
