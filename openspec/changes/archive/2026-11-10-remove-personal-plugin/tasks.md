# Tasks

## 1. Separate references from personal distribution

- [x] 1.1 Extract map and reference generation from `scripts/sync-plugin` to `scripts/sync-skill-references`, without plugin pre-condition; check protocol/model content and explicit failure for missing source with test focused on `tests/test_instrumentation_distribution.py` (T1/T2).
- [x] 1.2 Convert mirror tests to generation in temporary checkout without plugin and repeated execution without differences; check `python3 -m unittest discover -s tests -p 'test_instrumentation_distribution.py'` (T1/T2).

## 2. Withdraw exclusive artifacts with preservation of sources

- [x] 2.1 Confirm ownership with `git ls-files`/consumer search, remove only `plugins/my-ai-skills/`, `.agents/plugins/marketplace.json` and `scripts/sync-plugin`; verify `git diff --name-status`, absence of these paths and preservation of `skills/`, `protocol/`, `templates/`, `scripts/` officers and `.agents/skills/` (T4).
- [x] 2.2 Adapt `tests/test_preflight_procedure.py` to source/reference parity and `tests/test_worktree_reservation.py` to explicit selection of official Python helpers without weakening absence of bytecode; check both focused tests and Web/model/protocol references (T3/T5).

## 3. Reconciliate documentation and integration with #50

- [x] 3.1 Before editing shared files, compare HEAD from #50 on the basis and branch of this issue, reconcile `README.md`, `README.en.md` and `skills/update-ai-workflow/SKILL.md` without overwriting global #50 installation or anticipating #51; verify bilingual parity and search for plugin/marketplace commands in active documentation (T4).
- [x] 3.2 Update `openspec/config.yaml` to indicate maintenance of references without plugin and document discontinuing without uninstalling machines; check absence of active scaffold dependency and preserved Codex/Web content (T3/T4).

## 4. Integrated verification

- [x] 4.1 Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` and `openspec validate remove-personal-plugin --strict --no-interactive`, record exact results, search for obsolete references only in active sources and review `git diff --check` and removed path(T1–T5).

## Workflow follow-up

- After testing and reviewing, archive/sync the delta in the issue branch and reconcile the obsolete textual mention of the script in `openspec/specs/checkout-write-reservation/spec.md` without changing the bytecode contract; do not rewrite archived history.
- In the PR, confirm the coexistence with #50 and pass on to #51 the effective interface of the distribution; instrumentation comments only belong to the coordinator.
