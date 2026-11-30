# Tasks

## 1. Full update of the global package

- [x] 1.1 Extender `scripts/install-global` without creating another manager: preserve `--agent opencode --revision <SHA>`, check old installation/manifest and new snapshot under lock and switch `active` only after preparation; prove in `tests/test_global_install.py` two revisions in HOME isolated with new skill, reference and helper changed and two consumer repositories.
- [x] 1.2 Invent global `skills.sh` powered skills in the OpenCode global directory, confronting metadata of origin/review, reliable baseline and current bytes with the package; treat collisions, demonstrated property links, customizations and migration only from authorized entries/paths, without overwriting other origins. Prove blocked conflict and reported migration path, customized/unproven entry, unproven shell without untouched collision, and poster/AGENTS/ previous functional links in `tests/test_global_install.py`.
- [x] 1.3 Exercitate points failures `skills`/`guidance` and publication, old adulterated version and loopback of bonds/AGENTS under lock; prove previous functional review and unknown bytes preserved in existing fixtures `test_reject_conflicts_and_rollback_before_pointer_switch`, `test_failure_after_skills_leaves_previous_snapshot` and `test_fake_active_manifest_and_extra_tree_rejected`.
- [x] 1.4 Distinguish first installation, `updated`, `already current`, `blocked` and `partial`, printing SHA prior/pretented/real asset, agents and unsecreted to-dos; prove output and idempotence with `tests/test_global_install.py` tests, including repetition without difference and failure before switch.
- [x] 1.5 Keep bootstrap by approved Git review, independent digest and snapshot linked to SHA; test tampered input, SHA divergent and unreliable source on `tests/test_global_install.py` without performing tampered payload.

## 2. Migration and routing limited to the project

- [x] 2.1 Diagnose only the project explicitly identified for shadows in `.opencode/skills/` and copies `.ai-workflow/`, **without written by default** even if equal to the baseline; condition reconciliation to opt-in separated from the root and paths listed, proving baseline and revalidating bytes before writing, preserving local rules. Test natural request with untouched clean copy, opt-in of delimited paths, edited copy/no baseline, legacy clone and other repo untouched in `tests/test_global_install.py`.
- [x] 2.2 Adapt `skills/update-ai-workflow/SKILL.md` to route natural request to the same authenticated installer and separate global installation from the site/partial; require specific opt-in before editing repository, express review request, web without execution and no automatic update. Check with skill inspection and T5 scenario documented in the routing test/fixture without invoking `npx skills update` or modifying project without opt-in.
- [x] 2.3 Update README PT-BR/EN in parity with **effective command** (bootstrap by SHA literal input/digest checked after final code), complete target review, closed project limit, legacy migration, pending and states; check both against real CLI and execute recipe on HOME disposable, not on HOME operator.

## 3. Integration and final review

- [x] 3.1 Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_global_install` as focused feedback after each group and `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` in the final candidate; confirm actual dependencies available and fixture HOME/Git isolated before running. Execution evidence stays in the handoff, not in production artifact.
- [x] 3.2 With real OpenCode V2/OpenSpec available, run `python3 tests/smoke_global_opencode.py` in HOME disposable for two projects and worktree; register when unavailable instead of claiming execution. Check `openspec validate update-global-workflow-package --strict` and review each spec against implementation/tests scenario.

## Test matrix

| ID | Scenario/concrete risk | Fronteira e fixture | Planned proof |
|---|---|---|---|
| T1 | Review A→B with new skill, reference and modified helper, two consumers | `install-global` + `active` + global symlink; `GlobalInstallTests.setUp` on HOME/Git disposable | Expand `test_install_complete_idempotent_and_preserves_instructions` and actual smoke (if available) |
| T2 | Same SHA repeated and preserved instructions | `active/manifest.json` and `AGENTS.md` managed | Expand existing idempotence; assert SHA previous/new and `already current` |
| T3 | Failure/abortion before activation, removed/additional bonds, customization and old adulterated origin | lock e rollback; `MY_AI_SKILLS_FAIL_AT`, fixtures existentes | Expandir `test_reject_conflicts_and_rollback_before_pointer_switch`, `test_failure_after_skills_leaves_previous_snapshot`, `test_fake_active_manifest_and_extra_tree_rejected` |
| T4 | Custom local copy global shade; clean copy without opt-in; opt-in project/paths; other untouched repo | identified project, fixture with `.opencode/skills` and `.ai-workflow` | New isolated cases in `test_global_install.py` check diagnosis read-only by default, written only on the authorized paths with baseline, preserved rules and honest pending |
| T5 | Only request to update active global skill; common request and Web do not write; natural request does not authorize local edition | contract `update-ai-workflow`, README PT/EN | Directed revision of the skill + routing fixture/documentation; no trigger in startup nor implicit local mutation |
| T6 | Changed Bootstrap does not run payload, incorrect Git version not active | entrada SHA-256 literal independente + snapshot SHA | `test_public_download_digest_checked_before_execution`, `test_revision_and_agent_and_missing_requirement` expandidos |
| T7 | Legended global skill `skills.sh`: same unedited, edited, unknown origin, other origin and no collision | `${XDG_CONFIG_HOME}/opencode/skills`, manager metadata and official Git snapshot in HOME isolated | New cases in `test_global_install.py` validate baseline/content comparison, overwrite-free blocking, pending and migration path with opt-in, and preservation of non-collider input |

Tests use Git and HOME sources of `setUp`; they should not depend on network, mutate HOME real or remove existing works. Affected external consumers: `README.md`/`README.en.md` teach bootstrap, `skills/update-ai-workflow/SKILL.md` router intent, `.config/opencode/skills` discovers managed symlinks and may contain legacy `skills.sh` skills; `tests/smoke_global_opencode.py` assumes SHA fixed input and needs to be aligned with the effectively published review. Rotate focused sample T1/T3/T4/T7 before the large suite. The policy read in the plan is `skills/implement-issue/references/TEST_STRATEGY.md` and `skills/implement-issue/references/WORKTREES.md` in the commit `a722f4c4894e62ba50ff9dd0921d7f03d87664d0`; reevaluate differences before Apply.

## Workflow follow-up

- After implementation in a new session, check the scenarios and strict validation in the actual review; archive/sync specs in the same branch before the PR as `openspec-workflow`, without opening dependent work before the revision of the plan.
