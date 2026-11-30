# Design

## Context

In `f8fa6ac3`, `scripts/sync-plugin` first copies protocols/models to `skills/*/references/`, then deletes and copies `skills/`, `protocol/`, `templates/` and helpers to `plugins/my-ai-skills/`; its precondition requires `.codex-plugin/plugin.json`. `.agents/plugins/marketplace.json` points only to this package. `skills.sh` installs each skill alone, hence the references are needed even without plugin. `tests/test_instrumentation_distribution.py` tests only the mirror of the package; `tests/test_preflight_procedure.py` and `tests/test_worktree_reservation.py` also have explicit dependencies of it. README PT-BR/EN and `update-ai-workflow` announce the plugin; `openspec/config.yaml` and a live spec cite the old script. No other active plugin distribution was found in the search for the checkout (excluded the mirror itself and archived history).

## Goals / Non-Goals

**Goals:** preserve byte to byte equality of relevant references with their sources and the function of official helpers without scaffolding of the plugin. Maintain equivalent PT-BR/EN instructions and proportional regression tests.

**Non-Goals:** remove Codex/OpenCode, skills `chatgpt-web-*`, Web protocols, archived history; uninstall remote personal plugins; anticipate the signature of the #50 global installer or the #51 updater.

## Decisions

1. Extract only the `bundle_reference` snippet and its calls from `sync-plugin` to `scripts/sync-skill-references` (proposed name), preserving the explicit map of origin/destination, mode 0644, missing source error and independence from `plugins/`. Remove the old script without creating new package manager. Discarded alternative: keep `sync-plugin` as a name with different behavior — saves misleading command and tests that infer an extinct distribution.
2. Delete only `.agents/plugins/marketplace.json` and `plugins/my-ai-skills/` after confirming on diff that they are the exclusively generated catalog and mirror; preserve `.agents/skills/`, `.claude/`, `.opencode/`, `skills/`, `protocol/`, `templates/` and `scripts/` official. Discarded alternative: delete entire `.agents/` — includes discovery of OpenSpec skills independent of the catalog.
3. Replace in the distribution test the fixture that copied manifest and compared `PLUGIN` by generation twice in temporary checkout **without plugin**, equality of mapped references and no differences in the second execution; add error case when mandatory source missing. Adjust `test_preflight_procedure.py` to compare official sources and references, preserving all useful parity assertions. In `test_worktree_reservation.py`, replace introspection of the helpers list within `sync-plugin` by explicit inventory of the official Python executables exercised, maintaining the guarantee of absence of bytecode; do not silence or reduce this test.
4. Em Apply, reconciliar README PT-BR/EN e `skills/update-ai-workflow/SKILL.md` with HEAD the result of #50 before editing: remove only plugin/marketplace instructions and update the tool name without overwriting the new global installer. #51 it should be based on the reconciled result; #52 does not depend on the delivery of the #50 for your code, but textual collisions require careful integration. Update `openspec/config.yaml` not to impose non-existent plugin. `openspec/specs/checkout-write-reservation/spec.md` it is tool history in the current requirement: during sync/archive, reconcile the writing of live spec with the new name without changing its behavioral obligation; do not rewrite archived spec.

## Risks / Trade-offs

- [Incomplete reference copy] → compare map/bytes with current script and test protocol, template and web reference before and after; do not delete embedded references.
- [README/skill divergent from the changes of #50] → Three-way base/HEAD da #50/#52, editing relevant lines and bilingual review before PR; do not use forced checkout or overwrite new version.
- [Removed mirror test hid regression in helpers] → preserve individual helpers tests and convert only the distribution tests into reference tests and the absence of bytecode; perform complete suite.
- [Personal plugin already installed on machines] → explain discontinuation and migration to official skills; without touching machines, caches or credentials.

## Migration Plan

A single repository change removes the generated distribution and publishes new reference tool; the normal installer continues to use `skills/`. There is no data migration or remote operation. If PR has not yet been merged, reverse it by the normal flow of PR, without editing third party installations. By archiving, synchronizing the new spec and reconciling the obsolete textual reference in the live spec.

## Evidence matrix

| Scenery | Criterion/risk | Layer and consumer/fixture | Planned proof |
|---|---|---|---|
| T1 Generate without scaffold, repeat | complete references and idempotence; previous fixture required `.codex-plugin` | Insulated copy test `tests/test_instrumentation_distribution.py`; `skills/*/references/` | perform generator twice in temporary checkout without `plugins/`, check hashes/bytes and no diff on the second; focused test |
| T2 Absent source | explicit error, not false success | same temporary test, removed source `protocol/` | failure case with non-zero exit and useful message |
| T3 Protocol/model/Web embedded | do not break `skills.sh` or Codex/Web | `tests/test_preflight_procedure.py`, `skills/chatgpt-web-*/references/`, `skills/contract-handoff/references/` | equality byte to byte of official references; inspection of discovery `.agents/skills`, `.opencode/`, `.claude/` |
| T4 Active distribution removal | with no manifest/catalogue/obsolete command | static inspection of README, skill, config, scripts; deleted history | grep/find search in active sources + verification of absences of the two unique paths |
| T5 Helpers without bytecode | proof previously linked to `sync-plugin` list cannot disappear | `tests/test_worktree_reservation.py::test_helpers_do_not_write_bytecode`, Python executables in `scripts/` | run focused test preserving assertion; `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` after other changes |

Environment: Python 3 stdlib, Bash, `openspec`; fixture of `tempfile.TemporaryDirectory` belongs to the test and removes only its own files; no external service or bank. First run focused sample of the three affected modules, then full suite; `openspec validate remove-personal-plugin --strict --no-interactive` after update of the proposal and again in Apply. Policy read at the base: `protocol/TEST_STRATEGY.md` and `protocol/WORKTREES.md` at `f8fa6ac3`; reconfer to HEAD of the Apply. This matrix is flat, not evidence of tests executed.
