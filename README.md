# AI Engineering Workflow

English · [Português (Brasil)](README.pt-BR.md)

Skills for turning GitHub issues into tested pull requests with OpenSpec.

## Install or update

```bash
npx skills add rocker-code/my-ai-skills -g -a opencode -a codex -s '*'
```

Run the same command to update. Keep only the `-a` flags for the agents you use. See the [setup guide](docs/setup.en.md) for Claude Code, Google Gemini CLI, and prerequisites.

## Use

For the full `develop` workflow, open `opencode` or `codex` in your project and ask:

| Task | What to type |
|---|---|
| Implement an issue | `Handle this issue: <URL>` |
| Run a milestone one issue at a time | `Handle this milestone: <URL>` |
| Merge the PR manually | `Handle this issue: <URL>, no merge` |
| Resume an interrupted run | `Continue where you left off` |

To resume, open a new session in the worktree where the issue was running.

## How it works

![From the Web agent conversation and GitHub issue to OpenSpec planning, implementation, verification, and merge.](docs/images/fluxo-my-ai-skills.en.svg)

[Workflow guide](https://github.com/rocker-code/my-ai-skills/wiki/Workflow-guide) · [Web agent setup](docs/setup.en.md#web-agents) · [Changelog](CHANGELOG.md)
