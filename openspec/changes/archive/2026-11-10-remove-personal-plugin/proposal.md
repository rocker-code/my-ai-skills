# Proposal

## Why

The personal distribution as ChatGPT/Codex plugin has never been used by the user and duplicates the official skills. Its removal cannot interrupt the generation of the embedded references used by the normal installation of the skills.

## What Changes

- **BREAKING**: remove from the repository the package `plugins/my-ai-skills/`, its manifest `.codex-plugin/plugin.json`, the catalog `.agents/plugins/marketplace.json` and the active installation/update instructions for that plugin. Old personal installations will not be uninstalled automatically.
- Separate the generation of `skills/*/references/` references from the copy of the plugin into `scripts/sync-plugin`: maintain an independent maintenance tool, executable without scaffold from the plugin, and remove the unique synchronization from the plugin.
- Adjust active testing and documentation, including README PT-BR/EN, update orientation and OpenSpec context, without removing Codex agent integration or ChatGPT Web streams.
- Preserve official sources `skills/`, `protocol/`, `templates/`, auxiliary scripts and necessary references. Do not change Git history or archived OpenSpec artifacts.

## Capabilities

### New Capabilities

- `skill-reference-distribution`: Independent and idempotent generation of embedded references and repository distribution without the personal plugin.

### Modified Capabilities

None: the contract of not generating bytecode in `checkout-write-reservation` remains valid; its mention of the old script is an implementation reference to reconcile when live specs are synchronized, not a behavioral change.

## Impact

Issue [#52](https://github.com/rocker-code/my-ai-skills/issues/52), base `f8fa6ac3eae56544487a7f5e51c74cde8829fa85`. Affection `scripts/sync-plugin`, `plugins/my-ai-skills/`, `.agents/plugins/marketplace.json`, `README.md`, `README.en.md`, `skills/update-ai-workflow/SKILL.md`, `openspec/config.yaml`, and the tests `test_instrumentation_distribution.py`, `test_preflight_procedure.py`, `test_worktree_reservation.py`. #50 changes README and `update-ai-workflow`; reconcile when applying/mixing without editing these files in this planning session. #51 depends on #50 and should consume the final documentation without resurrecting the plugin. No new external dependency, data migration or modification of user installations.
