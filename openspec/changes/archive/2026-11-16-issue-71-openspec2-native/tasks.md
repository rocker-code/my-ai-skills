# Tasks

## 1. Secure profile inventory and migration

- [x] 1.1 In Fresh Apply session, check reserve and SHA; inventory path generated tracked, symlinks, source metadata, local/global waste and configured tools; compare official generation 2.0 in HOME/disposable repo and `update --dry-run --json`; check difference report and specific approval before any cleaning.
- [x] 1.2 Migrate only provenly generated and authorized path; preserve customizations, tool union and previous version in conflict/failure; check `git diff --name-status`, links, config/specs/changes before/after and dry-run end without unexpected differences.

## 2. Distribution and orientation of first use

- [x] 2.1 Adapt `scripts/install-global`/global block `AGENTS.md` to skills 2.0 and authorization gates without `init/update` site in the installation; extend `tests/test_global_install.py` to isolated HOME, idempotence, collision/rollback and preservation; check focused installer tests.
- [x] 2.2 Update `protocol/AI_WORKFLOW.md`, `skills/openspec-workflow/SKILL.md` and consumers of `/opsx-*` in planning/Apply/closeout skills to official interface 2.0 without removing gates; update `README.md` and `README.en.md` in parity; verify search for obsolete references and affected testing/documentation.
- [x] 2.3 Adapt first use fixtures new/existing and profile multi-tool, including custom files and waste, in `tests/test_global_install.py`; check focused preservation and blocking evidence without implicit force/bootstrap.

## 3. New session proof and final integration

- [x] 3.1 Adapt `tests/smoke_global_opencode.py` to profiles 2.0 and observable invocation of four native skills in OpenCode session new for two projects and worktree with spaces; check smoke in HOME disposable and persisted result, including absence/failure of skill without false success.
- [x] 3.2 Run focused installer/smoke sample before the required local suite `python3 -m unittest discover -s tests`; check results on the SHA candidate without treating baseline failure as approval, and run `openspec validate issue-71-openspec2-native --strict --json` on the effective SHA.

## Workflow follow-up

- After Apply/tests and review, archive/sync the delta by the official interface in the same branch, inspect live spec and artifacts archived in PR; repeat gates required in the final commit.
- After delivery of #71, revalidate the bids #61/#69, your proofs and SHA exact before resuming Apply; treat `E_RETRY_LIMIT` history of #69 and M2T #46 separately.
