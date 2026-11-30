# Tasks

## 1. Public entrance, pre-flight and package

- [x] 1.1 Create input `scripts/install-global` and single public command by SHA complete download for temporary file, check SHA-256 independent reference ANTES to run, and pass the SHA expected to the installer; prove tampered script, hash obtained from the same download and URL/difference review on `tests/test_global_install.py` without execution of the divergent artifact.
- [x] 1.2 Implement explicit `--agent` selection, platform pre-flight/tools and supported installation of Absent OpenSpec standalone (or verified compatible manager), without changing method or updating pre-existing runtime; prove valid/invalid selection, lack of external dependency, PATH and no runtime update in focused tests.
- [x] 1.3 Get snapshot in exact Git review equal to that of the verified input, validate tree/commit and refuse origin or divergent SHA, mount skills/references/protocol/templates/scripts and accompanying and manifest modules with origin, SHA, agents, modes and hashes; test lack of plugin dependency/`.ai-workflow/` and complete inventory.
- [x] 1.4 Add lock and reversible publication of the active package/pointer, preservation of unknown files and detection of local changes; prove idempotence and failure injection before/during publication with HOME/XDG temporary and previous functional installation.

## 2. Discovery and use of agent

- [x] 2.1 Register only selected skills in global documented OpenCode source and add managed guidance without replacing pre-existing `~/.config/opencode/AGENTS.md`; prove discovery, local precedence by ID, refusal of collision and repeat in agent integration/smoke test.
- [x] 2.2 Adapt execution instructions for the skills that require `.ai-workflow/` and relative shortcuts to global paths, preserving invocation of the original helpers and neighboring modules; check in two isolated repositories and worktree with spaces that reserve/evidence persist in the correct Git common dir, reusing `tests/test_worktree_reservation.py`, `tests/test_workflow_evidence.py` and distribution test.
- [x] 2.3 Incorporate first-use guidance OpenSpec: check context, profile and real files; in newly authorized project run `openspec init --tools opencode` after inventorying waste; in existing complete reuse and, if incomplete, evaluate `openspec update --dry-run --json` and effects before authorised update or `init --tools <união>` explicitly approved; test preservation of config/specs/other integrations and lock of unsafe changes without running `init/update` on global installation.
- [x] 2.4 Prove the discovery/calling of OpenSpec and `/opsx-explore`, `/opsx-propose`, `/opsx-apply`, `/opsx-archive` of the active profile in a session after the first authorized use in the two project types; if there is no command, do not claim bootstrap completed and register diagnosis in the integration smoke.

## 3. Distribution, documentation and coordinated integration

- [x] 3.1 After synchronizing with #52, adopt independent reference generation tool without changing the removed plugin or reintroducing dependency of `scripts/sync-plugin`; validate embedded references idempotent and reconcile the `tests/test_instrumentation_distribution.py` tests with the integrated version.
- [x] 3.2 Update `README.md` and `README.en.md` and affected guidelines with the actual public command, proven agents/platforms, requirements, verification and legacy without promising ChatGPT Automatic Web; test the commands published in HOME isolated and compare parity PT-BR/EN. This task is only for Apply, not for this planning session.
- [x] 3.3 Rotate actual smoke in HOME/XDG disposable with two repositories and worktree, focused test `python3 -m unittest tests/test_global_install.py tests/test_instrumentation_distribution.py` (adjust discovery as effective files), then `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`; register agent, review and results by scenario before declaring implementation ready.

## Scenario matrix and proof (planning; evidence still pending)

| ID | Requirement/risk | Border/consumer and current hypothesis | Projected proof |
|---|---|---|---|
| T1 | Complete installation in a command | `README.md:476-665` Today separates `skills add -g` from complements | `tests/test_global_install.py`: HOME/XDG temporary + real OpenCode smoke in two repos |
| T2 | References/helpers and spaces | `scripts/worktree-reservation` imports `worktree_registry.py`; `workflow-evidence` imports `workflow_evidence.py` and `worktree_registry.py`; updated scripts cannot depend on cwd from the source | New distribution test + `tests/test_worktree_reservation.py` and `tests/test_workflow_evidence.py` focused cases in worktree with spaces; inspect Git common dir |
| T3 | Idepotency/personalisation/rules | `tests/test_instrumentation_distribution.py` Today assumes mirrored plugin; `~/.config/opencode/AGENTS.md` may contain text from others; locally homonymous skill prevails in OpenCode | repeated installation test and conflicts; byte to byte comparison of the text of others and local/global loading smoke |
| T4 | Authenticity, atomic failure/requisites | Origin by `main` and `curl | bash` would run content before checking; global snapshot does not exist | independent expected hash test, malicious script not executed, SHA script/snapshot divergent and phase failure; previous installation intact |
| T5 | OpenSpec first use and effective commands | `openspec init --tools opencode` creates `.opencode/skills/` and `.opencode/commands/`; `update --dry-run --json` also lists other integrations and global config. README current only requires CLI/init manual | repo new + existing; capture inventory/dry-run/diffs, authorization, bootstrap in sandbox, open new OpenCode session and invoke profile `/opsx-*` and skills, check preserved config/integrations; no effect on project during global installation |
| T6 | Repos isolation | Specs `checkout-write-reservation`, `test-evidence` and `workflow-execution-state` maintain status in Git common dir; do not change your contracts | test in two repos with different identities, uncrossed evidence/registry |

Before integration tests, check the existence of Python 3.10+, `git`, `gh`, `jq`, OpenSpec CLI and profile, CLI OpenCode, agent version, HOME/XDG temporary, Git author local and disposable directories; `tests/` uses `tempfile.TemporaryDirectory` and copy/sandbox, no bank or app service. For T5, it also isolates global OpenSpec configuration (`HOME`/`XDG_CONFIG_HOME`) and does not touch the actual repository. Do not perform authenticated remote actions or comment issues to test installer; CI/broad suite tests only after focused sample. Policy read in `skills/implement-issue/references/TEST_STRATEGY.md` and `protocol/WORKTREES.md` on basis `f8fa6ac3eae56544487a7f5e51c74cde8829fa85`; in the Apply session compare versions and reconcile divergences. No implementation test was performed in the planning.

## Workflow follow-up

- After implementation/tests/strict verification in new session, archive OpenSpec in the same branch and synchronize the new durable spec in it PR.
- Coordinate integration of #52 before playing README, `sync-plugin`, catalogue or shared tests; #51 reads manifest after merge of #50.
