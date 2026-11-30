# Proposal

## Why

The current distribution requires commands `/opsx-*` that OpenSpec 2.0 does not generate in the installed profile, making invalid a native functional integration. The issue [#71](https://github.com/rocker-code/my-ai-skills/issues/71) is a prerequisite for Apply/close of #61 and #69; the decision approved in these issues fixes the version 2.0, without pin in 1.x or invented commands.

## What Changes

- **BREAKING:** replace the command obligation `/opsx-*` with the proven discovery and invocation of the official OpenSpec 2.0 skill profiles in the new OpenCode session, preserving gateways Explore → Propose → Apply → Archive.
- Update orientation generated in `scripts/install-global`, protocol, workflow skills and REDMEs in parity; global installation continues without `init/update` projects.
- To explicitly migrate only tracked generated files whose origin/property is proven, inspecting profile multi-tool, residues and global effects; preserve customizations and previous version in conflict/failure.
- Adapt HOME disposable fixtures and real smoke to prove new/existing integration, two projects and worktree with spaces, failing when discovery/invocation cannot be demonstrated.
- Not implementing Launcher #69, resumed #61, `E_RETRY_LIMIT` resolution or M2T producer changes #46.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `global-workflow-distribution`: first use of OpenSpec and native proof in new session, including preservation and safe blocking in migration 2.0.

## Impact

`openspec/specs/global-workflow-distribution/spec.md` after archive/sync; `scripts/install-global`, `protocol/AI_WORKFLOW.md`, `skills/openspec-workflow/SKILL.md`, issue skills requiring commands, `README.md`/`README.en.md`, generated tracked `.agents/`, `.claude/`, `.opencode/`, `tests/test_global_install.py` and `tests/smoke_global_opencode.py`. OpenSpec CLI 2.0 and OpenCode V2 are test dependencies, not tools to be installed in the real HOME during planning.
