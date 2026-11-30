# Tasks

## 1. Pre-flight Helper

- [x] 1.1 Create `tests/fixtures/preflight/lock/` with `composer-match`, `composer-phpmd-mismatch` (lock `3.x-dev`, installed `2.15.0`), `composer-not-installed`, `npm-match`, `npm-mismatch` and `none`; verify that each directory contains only the minimum lock/manifest files
- [x] 1.2 Implement `scripts/preflight-check` (Python stdlib, 0755) with subcommand `lock`, `--root`, `--format text|json` and codes 0/1/2 as `specs/preflight-check-cli`; check with `tests/test_preflight_check.py` (match=0. mismatch=1 with package/versions, not-installed=1, none=2 `unsupported`, npm match/mismatch, invalid use=2)
- [x] 1.3 Implement subcommand `policy --since <rev> [--path ...]` with standard spec paths; check in `tests/test_preflight_check.py` with temporary git repository (changed=1, unchanged=0, untraced=1, unknown revision=2)
- [x] 1.4 Include `preflight-check` in `scripts/sync-plugin` helpers loop and document it in `README.md` and `README.en.md` (list of auxiliary scripts and `cp`/`chmod` of step 5 in parity; check with `grep -n preflight-check README.md README.en.md scripts/sync-plugin`

## 2. Procedure and integration points

- [x] 2.1 Add section `## Pre-flight for cross-cutting changes and expensive runs` in `protocol/TEST_STRATEGY.md`, between *Plan sufficient cover* and *Chouse the providing layer*, without changing existing paragraphs (D1, D2); check with `git diff protocol/TEST_STRATEGY.md` showing only insert
- [x] 2.2 Create `tests/fixtures/preflight/planning/t1-regional-defaults.json` and `t4-docs-only.json` and `tests/test_preflight_procedure.py` (anchors of the section for T1, T4 and criteria 2–6; references in the skills; byte to byte parity of the embedded copies and plugin); check that the test fails before 2.1/2.3 and passes after
- [x] 2.3 Insert D5 integration points into `skills/issue-explore`, `skills/implement-issue`, `skills/apply-issue`, `skills/pr-audit` and `skills/magento-review` (`SKILL.md`), without new step or checkpoint; check with `tests/test_preflight_procedure.py`
- [x] 2.4 Updating the proportional coverage paragraph in `README.md` and `README.en.md` with a sentence on the pre-flight, in parity; check by side-by-side reading

## 3. Distribution and final verification

- [x] 3.1 Run `scripts/sync-plugin` and verify that only the expected copies have changed (`git status --short` restricted to the files listed in design.md *Expected Files*) and that a second execution does not generate diff
- [x] 3.2 Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` (full suite including `test_workflow_metrics`) and register PASS/FAIL with count
- [x] 3.3 Run `openspec validate issue-33-config-impact-preflight --strict` and check the required matrix→code→design test.md against the final diff

## Workflow follow-up

- File the change in the issue branch (`openspec archive`), syncing `openspec/specs/validation-preflight` and `openspec/specs/preflight-check-cli`, and inspecting archive + live specs in the same PR.
- Rebase on already merged sisters (#31, #34, #35, #32) before PR; regenerate copies with `scripts/sync-plugin` instead of manually editing copies.
