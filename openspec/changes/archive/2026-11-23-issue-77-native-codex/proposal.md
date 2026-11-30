# Proposal

## Why

The global distribution still requires OpenCode and fixes its paths, preventing independent use by Codex CLI. The issue [#77](https://github.com/rocker-code/my-ai-skills/issues/77) asks both as native consumers of the same workflow already simplified by #75/#76, without restoring the personal plugin removed by #52.

## What Changes

- Support explicit selection `--agent opencode`, `--agent codex` or both on installation; update the selection provenly installed by default and allow explicit expansion without removing previous integrations.
- Share a single immutable snapshot of skills/protocols/helpers, exposing native links and minimal agent orientation, with integrity, ownership, preservation and transactional rollback.
- Separate immutable inventory from the changeable selection package installed to allow adding the second agent in the same revision without overwriting an immutable manifest.
- Integrate Codex to the same entrypoints of issue, milestone, PR, progress and recovery. Use only proven native capabilities for identity, execution, new context and independent review.
- Prove the five official Explore/Propose/Apply/Verify/Archive skills in the selected runtime; Verify supported is default and never replaces tests or revision.
- Extend deterministic tests and actual isolated smokes, pt-BR/en documentation and generated references. Absence of credentials/capacity results in pending proof or blockage, not manufactured success.
- Publish installer in A commit and later B launcher with SHA/literal digest of A, preserving A by merge commit, without squash/rebase.
- **BREAKING (initial installation):** the public launcher requires explicit agent when there is no verifiable installation; update without selection keeps existing agents, including old OpenCode facilities.

## Capabilities

### New Capabilities

None: distribution, updating and execution already have canonical borders.

### Modified Capabilities

- `global-workflow-distribution`: Independent/co-existing selection, native Codex/OpenCode discovery, shared package and official bootstrap including Verify.
- `global-workflow-update`: preserve/expand selection, compatibility with old manifest, multiagent transaction and diagnosis of effective paths.
- `issue-delivery`: equivalent execution with capabilities verified by runtime, really new contexts and recovery among agents without history portability.

## Impact

Targets: `scripts/install-global`, `scripts/install.sh`, `scripts/update.sh`, `skills/update-ai-workflow/SKILL.md`, runtime orientation in existing protocols/entrypoints, synchronized references, distribution tests/launcher/reserve and smokes; `README.md`, `README.en.md`, changelog and referenced installation instructions. External Wiki is reference to verify, not implicit authorization to publish in another repository.

Inspected base: `58c9b67ee4148748f83539b457d6ddf49fedb4a4`; #75/#76/#52 delivered without dependence on #61/#78. No production code is changed in this proposal.

Out of scope: personal plugin, new daemon/dispatcher/framework, second OpenSpec implementation, parallel issues, metrics/operational events, changes in apps/M2T, merge default change, actual user installation update or uncertain content cleaning.
