# Proposal

## Why

The #50 delivers the complete global installation to OpenCode, but does not offer a public update stream with previous/new revision and to-dos. `update-ai-workflow`'s current orientation still operates on local copies/`npx skills`, which can leave components and projects in different reviews.

## What Changes

- Offer a single explicit invocation to update the complete global package, reusing `scripts/install-global` and its trust chain, with approved full Git review, inventory and coherent publication.
- Inform SHA previous and new effectively active, agents, status (`updated`, `already current`, `partial` or `blocked`) and pending; preserve the previous installation in failure and maintain the repetition of the same review without additional effects.
- Diagnosing legacy global `skills.sh` skills in the OpenCode directory, local installations and shadows in the identified project, without sweeping other repositories. The global request does not authorize editing local copies: any local reconciliation requires additional opt-in project and paths, as well as demonstrable property; conflicts remain pending.
- Adapt `update-ai-workflow` and README PT-BR/EN to forward the natural request to the same global updater, distinguishing legacy/partial installations and Web execution; publish the actual syntax only after implementation/verification.
- No automatic update, agent/runtime upgrade, personal plugin update, OpenSpec bootstrap on projects, scan of all repositories or closed project rewrite.

## Capabilities

### New Capabilities

- `global-workflow-update`: On-demand update, auditable report and secure reconciliation of old installations on the existing global package.

### Modified Capabilities

None: the installation, confidence and isolation guarantees of `global-workflow-distribution` remain valid; this delta adds the update contract.

## Impact

`scripts/install-global`, `tests/test_global_install.py`, `tests/smoke_global_opencode.py`, `skills/update-ai-workflow/SKILL.md`, `README.md` and `README.en.md`. The existing CLI only supports `--agent opencode --revision <SHA completo>` and already checks the snapshot, manifest and active files; a public entry continues to require SHA-256 published independently of the download. Dependencies #50 (merge `a722f4c4894e62ba50ff9dd0921d7f03d87664d0`) and #52 already delivered; no PR for #51 in this checkout.
