# Proposal

## Why

R1 of the independent revision of PR [#81](https://github.com/rocker-code/my-ai-skills/pull/81) demonstrated that `inspect_codex()` recognizes only a spelling of TOML and lets go canon skills disabled by equivalent valid settings. This violates #77 D3 and T8; the previously filed contract remains unchangeable history.

## What Changes

- Replace detection with regex by semantic reading with full parser TOML, preserving Python 3.10+, user configuration, and disabled skill diagnosis.
- Embed Tomli 2.5.0 pure Python, MIT, with explicit origin/digest/license and bytes-fonte authenticated within the standalone installer; do not depend on package installed, `pip`, experimental service or extra parser download on bootstrap.
- Distinguishing TOML rules from comments/strings and blocking malformed configuration or invalid relevant structure without partially publishing, changing config or revealing its content.
- Add regressions of the four reproduced forms, cases of control/errors, real execution in Python 3.10, integrity/license/distribution and public flows.
- Create new A_R1/launcher B_R1 installer commits with SHA/digest literal; do not amend existing A/B; maintain mandatory merge commit.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `global-workflow-update`: Explain semantic interpretation and fail safe in inspection of the Codex configuration, refining the existing diagnosis.
- `global-workflow-distribution`: embedded parser traceable, licensed and authenticated as part of the standalone entry, without implicit dependency or minimum Python change.

## Impact

Future implementation restricted to `scripts/install-global`, documentation of provenance/license of dependence under `scripts/`, pins/revenues in `scripts/install.sh` and README pt/en, changelog and related tests. It does not change agent selection, ownership, manifest schema, runtime/delegation, workflow or delivery policy.

This follow-up uses the same issue #77, branch/worktree and PR81, on corrective basis `32c2b64225e2d24fbcf1e39ee5d1daf95919662c`. It is not a new support delivery Codex: T1–T11/P1/P2 and obligations of the original proposal remain in place. It does not change production files at this stage, the actual installation, the previous OpenSpec file or #61/#78.
