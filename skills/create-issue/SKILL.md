---
name: create-issue
description: Create GitHub issues from ideas, bugs or feature requests in Web agents, OpenCode, Codex CLI or Claude Code. Use for natural requests such as "crie uma issue", "registre este bug" or "divida em issues".
---

# Create Issue

1. Read the [shared issue authoring standard](references/ISSUE_AUTHORING.md). Use the generated references beside this skill, or the canonical `protocol/ISSUE_AUTHORING.md` and its sibling protocols when the Web project links to the repository.
2. Identify the target repository and requested outcome. Inspect evidence and check for existing work. Use `refine-issue` if the request is to update an existing issue.
3. Draft the issue using the shared standard. Resolve material questions when they affect scope or readiness. Link verified dependencies and use approved repository metadata.
4. Publish when requested through the authorized GitHub integration and read back the title, body and any assignments. Return the issue URL, a short scope summary and any blocker. If you cannot publish, return a copy-ready draft.

Stop at issue authoring. Implementation requests go through the project's development workflow and native OpenSpec.
