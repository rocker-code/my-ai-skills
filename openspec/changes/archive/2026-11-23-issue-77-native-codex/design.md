# Design

## Context

Motivation and limits: `proposal.md`. Contracts: distribution deltas, update and delivery in this change.

Inspection on `58c9b67ee4148748f83539b457d6ddf49fedb4a4`:

| Fronteira | Current evidence | Consequence |
|---|---|---|
| `scripts/install-global:preflight` | accepts only OpenCode and requires `api/run/service` V2 | separate common dependencies from capabilities by agent |
| Manifest and `install()` | schema 1 mix selection and inventory by SHA; paths, guidance and obsolete fixed OpenCode | Add Codex cannot re-record unchangeable manifest from the same revision |
| Ownership/migration | `guidance.json`, `launcher.json`, reliable Git baseline, exact links, lock, backups/rollback | extend these borders, do not replace by permissive installer |
| Launchers/update skill | `--agent opencode` fixed and post-check in OpenCode directory | forward selection and verify each effective integration |
| Protocolos/entrypoints | already neutral; an active issue, fresh Apply and real independent review | explain only native mechanics without new scheduler |
| `tests/test_global_install.py` | temporary fixture, local Git transport injected internally, Fake OpenCode/OpenSpec; some real OpenSpec tests | zoom fixture and maintain inaccessible injection in public entrance |
| `tests/test_install_launcher.py` | valid SHA/digest literal and equal bytes of installer A | update after A; preserve negative tampering test |
| `tests/smoke_global_opencode.py` | API real, two projects/worktree, four skills and HOME isolated | include Verify and treat `--scope project` in CLI 2.1 when available |
| Ambiente | Codex `/home/beto/.local/bin/codex` 0.171.0; `login status` authenticated via ChatGPT; OpenSpec 2.1.1 | observed authentication does not prove credential in HOME disposable or model execution |
| Perfil | `openspec config list --json`: core; official skill Verify already exists in this checkout | absence of the standard profile does not mean unavailability; accurate smoking official license alone |

`codex --help`, `exec --help`, `resume --help` confirm non-interactive execution, `--json`, `--cd`, `--ephemeral`, sandbox, review and resumes own. `features list` local shows `multi_agent` deprecated enabled and `multi_agent_v2` stable disabled: help/flag NOT proves effective delegation or independence. There was no execution of model, native discovery Codex or smoke at this stage.

Official sources consulted in 23/11/2026:
- [Skills Codex](https://developers.openai.com/codex/skills): `$HOME/.agents/skills`, supported links, invocation `$skill`; duplicate names are not merged.
- [AGENTS.md Codex](https://developers.openai.com/codex/guides/agents-md): `${CODEX_HOME:-$HOME/.codex}`, `AGENTS.override.md` precedes `AGENTS.md`; closer local rules prevail.
- [Config Codex](https://developers.openai.com/codex/config-basic): CLI > reliable project > profile > user > managed defaults/system; do not change template, sandbox, trust, hooks or permissions.
- [Setup OpenSpec](https://openspec.dev/docs/setup) and [profiles](https://openspec.dev/docs/profiles): Codex supported, Official optional Verify; 2.1 uses global skills by default and `--scope project` for local fixtures.

Effective dependencies: #75 via base ancestral merge `abf0dbd2370a59169e2a19f314b12efdc9a1b11c`; #76 delivered at the base; #52 delivered. #61 and #78 are neither prerequisites nor targets. There is no workflow CI versioned; previous discovery found no protection/check hosted mandatory. Revalidate live rules before merge; do not invent CI or replace local suite.

## Goals / Non-Goals

**Goals:** preserve installation guarantees with two native consumers; separate operational selection from unchangeable snapshot; maintain a single policy and prove the real runtime without requiring the other CLI.

**Non-Goals:** framework of executable adapters, dispatcher, new run storage, new install, session portability, real HOME installation/update, M2T changes/applications or work on #61/#78.

## Decisions

### D1 — Explicit selection, preserved and additive

Keep `--agent` repeatable with `opencode|codex` values in the installer and accept the same arguments in the launchers. Unselect initial installation blocks with examples. Update without flags resolves the previous selection only after validating package/ownership. A later explicit selection adds agents to the previous selection; does not represent removal. Omit Codex in a dual installation does not remove it, and the update verifies the two runtimes effectively maintained.

Rejected alternatives: autodetect PATH changes behavior by chance; default OpenCode prevents Codex-only; interpret subset as uninstall creates unsolicited removal. Do not add removal command in this issue. Preserved update that finds selected runtime absent blocks with concrete action, without quietly degrading.

### D2 — Neutral immutable snapshot, evolved existing ownership

Evolve manifest from the package to schema 2 with inventory/directories/modes/origin/review and available deterministic integrations of both agents, regardless of the current selection. Name explicitly this availability, without presenting both as installed. Do not save changeable selection in `versions/<SHA>/manifest.json`.

Evolve **the existing** `guidance.json` to schema 2 containing installed selection and, per agent, effective paths and hashes of managed blocks. Reuse `launcher.json` and `.install.lock`. Do not create bank, agent registry or new service. Both links point to `active/skills/<nome>`.

Validate older schema 1 snapshots by reproducing the legacy format and algorithm from the trusted Git snapshot, including optional `directories`. Do not execute downloaded code or trust a self-asserted manifest. Verify the previous block against its baseline and ownership before migrating `guidance.json`. Schema 2 has its own deterministic reconstruction. Do not rewrite old versions. Adding a second agent at the same revision changes only integration and ownership. A verified existing schema 1 manifest can be reused without promoting it on disk. Read its historical selection as legacy and derive the effective selection from the new ownership records. New snapshots use schema 2. Test both cases so expanding the selection does not create an artificial manifest conflict.

### D3 — Small integrations by native paths

A small table inside the installer describes only paths, prelight and orientation:

| Agente | Skills globais | Global Instruction |
|---|---|---|
| OpenCode | `${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills` | same root `/AGENTS.md` |
| Codex | `$HOME/.agents/skills` (do not assume relocation by CODEX_HOME) | `${CODEX_HOME:-$HOME/.codex}/AGENTS.md` |

Record effective paths; subsequent change of CODEX_HOME/XDG that would shift an existing integration blocks and asks for delimited reconciliation without abandoning previous destinations. Refuse unsafe ancestral symlinks and paths from another origin, including custom roots outside of HOME. Codex `AGENTS.override.md` does not empty that shades orientation generates diagnostic/loading proof block; never silently modify it. `config.toml`, auth and hooks remain untouched. Disabled/duplicated Skills require diagnosis; not enable by automatic editing configuration.

Reuse reserve canonical guidance, recovery and OpenSpec. Only vary runtime/call name and paths; do not copy entire protocols per agent. Update first-use orientation for the five skills and selection of correct tools.

### D4 — A transaction for the entire effective selection

Under common lock: obtain/validate origin, previous selection, manifest, blocks, links/obsoletes, launcher and all new destinations before any publication. Common preflight checks Git/Python/gh/jq/curl and OpenSpec according to current contract; OpenCode checks V2 and its current capabilities, Codex checks version/help and required operations without requiring API OpenCode. Authentication status and ability to execute model are separate facts; do not log in, change config or claim approved smoke in the installer.

Prepare package, links, and text with memory receipts for rollback; write coherent selection/ownership and exchange `active` last. Recheck destinations before replacement. Revert only bytes/links provenly written by this transaction in reverse order, covering both agents and launcher. Reuse refusals EXDEV and pre-existing backup. Abrupt failure with inconsistent intermediate state blocks the next attempt and preserves diagnostic versions; do not enter auto recovery journal or delete unknowns.

### D5 — Native Runtime, not execution abstraction

Zoom in short section in `protocol/AI_WORKFLOW.md` and, if necessary, identity instructions in `WORKTREES.md`; existing entrypoints refer to this policy without its own cycle.

- OpenCode uses only tools/sessions actually available on the host.
- Codex uses native commands/kills. A new process `codex exec --json --cd <checkout>` without `resume`, `fork` or inherited transcription is candidate for new context; confirm ID native and effective content in the smoke before declaring support. Review uses distinct session, immutable entry and read-only scope; do not treat the simple subcommand `review` as full audit of the policy.
- Correlate ID real session/thread returned by runtime, issue and SHA. Do not invent identity environment variable, ID derived from PID, or reuse ID from owner; if ID is not accessible to the worker, runtime must explicitly provide it with verifiable origin. The existing helper accepts secure strings and does not need to know a specific product.
- In Codex, subagent and callback capabilities need to be tested; flags/documentation are evidence of potential availability. Without proven support, use verifiable distinct native sessions; if still insufficient, block only affected action with next step Codex, without imposing OpenCode.
- Agent exchange resumes durable data and reconciled reservation, no chat or live process. No previous stop proof, no transfer. No reliable test/worker termination, unknown result.

### D6 — Real smokes separated from deterministic tests

Zoom existing fixtures in `test_global_install.py` and `test_install_launcher.py`: controlled selection and PATH restricted, without leaking the other CLI of the real PATH; CODEX_HOME and all XDG temporary. Keep local Git transport as an injection **internal test**; do not add public `--source`.

Add `tests/smoke_global_codex.py` using real CLI and isolated local installation; do not imitate API OpenCode. Your proof must have two distinct parts:
1. Native discovery/invocation in two repositories + worktree with spaces, using real global skills of the package and the five official skills generated by OpenSpec. Confirm paths, session, loading/calling and ending; do not pass the skill body on the prompt as a substitute for discovery.
2. Controlled flow over task/issue fixture: Explore/Propose, Apply new running after transfer, testing, Verify and Archive real in minimal disposable project. Fixture GitHub of two issues/PRs captures commands `gh` and simulates only backend/backlog, no Codex; proof sorting, absence of operational duplicates/comments, progress reading and not creating trivial/already tracked evolution. Do not create/merge real issues or change #77 by smoke. Resumption cases and capability-gap use real reserve artifacts and distinct executions, not just textual search of instructions.

Identify in results which obligations have real execution and which use backend fixture. Invocation smoke alone does not approve full lifecycle, independence, sequence or recovery.

Protect auth: do not read/register secrets in arguments/logs; HOME/CODEX_HOME/XDG disposable and auth prepared by supported/explicitly authorized mechanism. Do not copy user settings or write to the real HOME. If isolated authentication is not available, register actionable lock without turning skip into pass.

OpenSpec: Select `--scope project` when help supports it; use official profile with union of existing + Verify choices in isolated configuration. Do not edit real global config or skill handcraft. Smokes keep private results in `/tmp/opencode`, version/selection/SHA/paths/IDs and output codes, without workflow telemetry.

### D7 — Publication in A/B and merge commits

Implementation creates commit **A** containing new installer and relevant dependencies/tests before changing the pin. Then creates **B** with `entry_revision=<SHA completo de A>` and SHA-256 literal `git show A:scripts/install-global`, plus launchers/docs/tests that publish the interface. If the installer changes later, create new A and new B; never amend pin objects already used as anchor.

Tests should prove `A` ancestral of `B`, bytes equal to the literal digest, adulterated download refused, forward selection and public commands on HOME/PATH disposable. Do not resolve runtime pin or use B hash. After archive/distribution/docs, run final local suite on the exact clean HEAD; any subsequent commit requires new proof.

PR of this issue requires **merge commit**, not squash/rebase, keeping A reachable in main. If living policy prevents merge commit, block delivery to decision; do not silently exchange method or declare published distribution. After merge confirm ancestry and public availability of A/B before stating conclusion. Do not update the actual global installation as part of delivery.

## Risks / Trade-offs

- [Possess inferrida de manifest/ID] → play baseline Git and blocks; validate native identity, paths and links; do not trust previous self-affirmation or owner.
- [Changeable state within version by SHA] → neutral schema 2 + evolution of existing ownership; expansion test in the same revision.
- [Failure in the second agent disables the first] → Complete preflight, joint transaction, injections at the current borders, rollback of only own effects.
- [Universal Skills Codex collide with skills.sh/OpenSpec] → compare name/origin/bytes without taking ownership; clear scopes; specific migration with backup.
- [OpenSpec 2.1 moves skills to HOME] → `--scope project` in fixtures and inventory of global effects before bootstrap; preserve 2.0 without non-existent flag.
- [Real Smoke needs model/authentication] → isolated prelight and result NOT RUN/BLOCKED honest; never replace with fake or claim completed support.
- [Config/override prevents orientation] → reporting effective source and preserving files; native proof checks loading in new session.
- [Merge squash loses A] → explicit method and ancestry verification before/after publication.
- [Docs wiki in another repo] → README pt/en and versioned guides are changed here; wiki link should be consistent or point to the correct guide without publishing outside the scope.

## Migration Plan

1. Keep real installation untouched; implement and test on HOME/PATH disposable.
2. Recognize baseline schema 1 and migrate proven OpenCode selection to new ownership only in validated transaction; save previous versions.
3. New installation chooses agent; update reuses full selection; explicit expansion adds according agent without implicit removal.
4. Update usage docs/guide, generated references and changelog; run both public pinned interfaces and separate smokes.
5. Apply official Verify, strict validate and Archive in this branch; review sync/archive and execute gates in the final candidate.
6. Merge commit only after current independent revision/guards; check A reachable and published streams. Failure to retain checkout/proofs; install rollback never deletes unknown version or content.

## Requirement → Test Risk Matrix

All the implementation tests below are **PENDING / NOT RUN** in the planning. New test names are intentions, not existing results.

| ID | Accept/risk and real consumer | Layer and flat | Sufficient proof / status |
|---|---|---|---|
| T1 | Codex-only; preflight/paths/post-check do not depend on OpenCode | expand `test_global_install.py`/launcher with a restricted PATH, install+update Codex-only | public commands + native codex smoke; pending |
| T2 | OpenCode-only regression and legacy baseline | existing installation, update, integrity and first-use tests without Codex in PATH | existing groups expanded + OpenCode smoke with Verify; pending |
| T3 | both same source; same expansion revision; unchangeable manifest | link/manifest/ownership schema 1→2, agent addition, subset update preserves union | equality of destination/SHA and bytes before/after, both smoking; pending |
| T4 | five skills and the official lifecycle; new, existing, and multi-tool; 2.0/2.1 scope | first-use existing enlarged; `smoke_global_codex.py` new and existing OpenCode | native load and lifecycle fixture with real IDs/artefacts/tests/Verify/archive; pending |
| T5 | one active issue per milestone in both runtimes | Shared contract test + native fixture Codex with two issues | second does not start before delivery/park of the first; subagents only issue; pending |
| T6 | resume cross-agent, single writer, do not duplicate change/PR | extend existing reserve/recovery tests and fixture smoking interruption | actual stop/ID, transfer, same checkout/change/PR and incomplete obligation not approved; pending |
| T7 | Unproven capabilities/ID/credential | negative prelight/exec/review/discovery failure/no termination or ID wrong | Action affected blocked, without opencode fallback or manufactured independence; pending |
| T8 | config/ownership/rollback: `install-global`, `guidance.json`, launcher | reuse tampering tests, EXDEV, symlink, authorized migration, four failpoints; add both/CODEX_HOME/override/disabled skill | bytes/modes/config/previous selection/active preserved; collision on one prevents both; pending |
| T9 | read-only status, no analytics | fixture gh + native entrypoints in both agents | living/captured facts and next step, zero writing or column of times; pending |
| T10 | workers/PR do not generate comments or new event log | existing distribution tests + smoke Codex with capture `gh` | absence of issue/PR comment/event hidden in transitions; actionable revision is not prohibited; pending |
| T11 | cosmetic/duplicate improvement does not become an issue | fixture backlog and native Codex execution guided by canonical policy | no creation for duplicate/trivial; qualified entry remains permitted; pending |
| P1 | Unchangeable confidence A/B and merge method | `test_install_launcher.py` and extended public tests | The ancestor of B, digest of the bytes of A, adulteration rejected before executing, A reachable in main after merge; pending |
| P2 | parity/docs/references/plugin missing | `test_instrumentation_distribution.py`, checks docs existentes e suite completa | synced references, equivalent pt/en, no plugin/collector/framework; pending |

### Validation commands and environment

Apply Pre-flight: confirm reservation/session/branch/HEAD, current policy versus this base, tree and fixtures; Python 3.10+, Git/gh/jq/curl, real CLIs and versions, auth without secrets, isolation HOME/XDG/CODEX_HOME/PATH, absence of other writers. There are no Composer/npm/M2T or services mounted required. Tests make Git and rollback copies in temporary directories; new smokes retain only private evidence and disposable data. Restrict PATH in unique scenarios and test paths with spaces/metacharacters.

Supported commands (after implement; all pending):

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_global_install.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_install_launcher.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_instrumentation_distribution.py
PYTHONDONTWRITEBYTECODE=1 python3 tests/smoke_global_opencode.py
PYTHONDONTWRITEBYTECODE=1 python3 tests/smoke_global_codex.py
openspec validate issue-77-native-codex --strict --no-interactive
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests
```

Run first focused groups; mandatory complete suite in the last HEAD clean after Archive/commits. Where `workflow-evidence` supported, record/check exact local proof and keep ID out of the commit; do not publish routine comment. In the post-Archive, validate specs and file by effective official commands, without requiring already archived active change. Preexisting failure is only comparable in the same environment/base and does not equal to past gate. Hosted real checks, if they appear in live policy, remain mandatory.

## Planning handoff and review request

- run `wf-20261123T000922Z-ff820328`, worker `planning-77`, native session `ses_dfa4014d7ffe3jZCSEGGQOv3c4`.
- Scope `single_issue`, repository `rocker-code/my-ai-skills`, issue #77, `merge_mode=auto-if-green`, required method **merge commit**.
- Checkout `/home/beto/Projetos/my-ai-skills-worktrees/issue-77-native-codex`, branch `issue-77-native-codex`; base `58c9b67ee4148748f83539b457d6ddf49fedb4a4`. Reuse, do not recreate. No PR or sandbox M2T of this issue.
- Read policies of current checkout: `skills/implement-issue/SKILL.md`, `skills/openspec-workflow/SKILL.md`, `protocol/AI_WORKFLOW.md`, `WORKTREES.md`, `TEST_STRATEGY.md`, `REVIEW_POLICY.md`; official local skills `.agents/skills/openspec-*`. Installed global package is not source of this policy.
- Proposal pin: immutable commit containing this set of artifacts, whose exact SHA is returned by the worker to the coordinator. Do not confuse this planning pin with future installer A/launcher B commits.
- Independent review **PENDING**: the coordinator must review this SHA in an independent context before dispatching Apply. Mandatory focus: selection/compatibility, schema/ownership and rollback, paths/precedence Codex, identity/independence, matrix sufficiency and publication A/B. The planner does not certify its own independence.
- After the result of the review, keep exact reference in the existing handoff/future description of PR; material endings require new validated and revised proposal. Do not publish operational comment/event.
- There was no implementation, Apply, PR, real global update or native smoke in this worker. Next action: stop planner, get independent review of the pinada proposal, only then transfer booking to genuinely new Apply session.

### Planning validation

Executed in the set of artifacts, before the pin: `openspec status --change issue-77-native-codex --json` informs all four complete planning artifacts; `openspec validate issue-77-native-codex --strict --no-interactive --json` approved 1/1, `valid=true`, `issues=[]`; `git diff --check` returned 0. Revalidate the same set in the pinned commit and return SHA/results to the coordinator.

These results validate **plan**, not implementation. Python Suite and native smokes continue NOT RUN; there was no independent review in this context.

## Apply handoff

### Implementation Closeout (most recent state)

- Smoke Codex complete **PASS**, exit 0 in B `87543a49a4302017cbe558cfeacbcbf57e521ee3`: `ev-20261123T024546Z-fe334d2b`. Twenty distinct native executions with `turn.completed`, five skills in three locations, fresh context without transcript, immutable reviews, two sequential fixture issues, Apply/real tests (1/1 by issue), Verify clean, Archive/sync and Prepare PR commit/push local and park before the next. First drawn reused; only the second PR fixture was created. Capture gh confirmed no comments and duplicate/trivial evolution.
- Recovery: planner Codex `01a2064e-1626-7540-99c5-0d13a153b487` → session/shell OpenCode `ses_df9b0c8ccfferSRS3EPc70fmKo` (SIGINT exact, never approved) → status read-only Codex `01a2064f-408d-7f82-8a99-6b1d8ea99db3` → fresh Applied `01a2064f-b3b2-7202-a7e6-85262a1b3cb9`. Same checkout/change/PR; unknown writer refused. Verifices Codex `01a20650-5a63-72e2-998d-443014b06102` and `01a20654-236b-7b20-8a30-c481baa195d3`.
- Complete proof checksum-bound stored in the record: `artifacts/outputs/.native-proof-codex-0246/proof.tar.gz` SHA-256 `eeb9c3fa88f56e9960109ece5d45b32937a5fc64632a2d0243944fd9d8530fb3`, more `results.json`, events and native inputs. `workflow-evidence verify ev-20261123T024546Z-fe334d2b --format json` returned `verified/passed` before this annotation (exit 3 indicates undeclared obligation as gate, not execution failure). After annotations/archive the record is historical/stole to HEAD, it is not final gate.
- OpenCode five skills: `ev-20261123T020359Z-a9e561c8`, exit 0 in `651af7167d5800fe5a5378731d8b24be3e3be1d8`; 15 native sessions, two projects/worktree with spaces. OpenCode code and canonical package have not changed since this run. Limit: API/kills/shell real, no OpenCode model.
- Final focus groups: `ev-20261123T025834Z-e77d7f2c`, 71 tests/exit 0 (52 installation, 8 launcher, 4 distribution, 7 negative smoke). Command: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest -v test_global_install test_install_launcher test_instrumentation_distribution test_native_codex_smoke`. Previous preliminary suite 239/exit 0; the post-archive broad final gate remains mandatory and will have ID **outside the commit**.
- Limits maintained: Linux/Python 3.14.8/Codex 0.171.0/OpenCode v2.3.2/OpenSpec 2.1.1; OpenSpec 2.0 covered by compatible settings/fixtures, not by a real second binary. Official smoke permission profile proven in this version Codex; unavailability blocks the proof, does not use full access. GitHub fixture does not prove published/CI/review/merge hosted. No chat portability or codex subagents proven. Auth copied separately/removed; real unspoiled installation/config.
- Self-review: no mandatory scenario removed, skip or reduced gate; new tests cover concrete selection/ownership/migration/rollback borders and effective fixture failures. No new CI/timing/optimization. Changelog Not released already contains a single entry #77 and has been reviewed without duplication. `NO QUALIFIED EVOLUTIONS`: batch without independent candidate; #61/#78 have not been enlarged. External Wiki has been inspected and is obsolete; README en/en now have verified revenue versioned without editing the wiki.
- Archive/sync of this change completed in `openspec/changes/archive/2026-11-23-issue-77-native-codex/`: merge inline of the 3 specs, comparison byte-a-byte of the added blocks and integral preservation of the titles/Purpose/old requirements, followed by `openspec archive issue-77-native-codex --skip-specs --yes --json` (skip only of the redundant application, since sync already verified). Strict validation of the 12 specs passed. Remain final commit, wide suite/verify in HEAD exact clean, a PR independent review by the coordinator. This worker **no merge**; preserve A by merge commit and check public objects after integration. ID of the gate/HEAD final stays out of the commit, will not be inserted retrospectively in this file.

### Executed evidence matrix (replaces pending planning state)

| ID | Implementation → proof | Result and limits |
|---|---|---|
| T1 | `preflight`, selection/paths; `test_exclusive_agent_install_and_implicit_update`, `test_public_codex_only_install_update`; smoke Codex | PASS: group 71 + native Codex without OpenCode dependency on Codex-only flow |
| T2 | schema 1/baseline and OpenCode input; legacy/public tests + OpenCode smoke | PASS: group 71 + API native five skills; no OpenCode model |
| T3 | `manifest_for`, `installed_selection`, selection union; expansion same revision/sub-assembly and both public | PASS: Group 71; Smokes use same canonical font |
| T4 | official profile/OpenSpec real + `smoke_global_{codex,opencode}.py` | PASS: five local skills/3; full lifecycle Codex two issues; above version limit |
| T5 | canonical policy + sequential controller and park by native execution | PASS: issue 2 starts only after PR/park of 1; without claiming new scheduler/delegation |
| T6 | helper de reserva real + SIGINT + consulta OpenCode/Codex + fresh Apply | PASS: same checkout/change/PR, incomplete not approved; history not ported |
| T7 | prelight/capacity, negative identity/terminal/roots/graph/receipt/profile; historical native failures denied | PASS: group 71 + real smoke; no unknown ability promoted success |
| T8 | source validation/bytes/modes/ownership/paths; multiagent rollback/EXDEV/alias universal/state interrupted | PASS: group 71 with preservation of customizations/config/auth and active |
| T9 | status in session/shell OpenCode and separate codex thread + snapshots | PASS: current fixture status/next action, zero font change; no analytics |
| T10 | literal gh capture; reviews/prepare PR natives and shared policy | PASS: no comment call or new collector/event |
| T11 | backlog fixture and trivial/already tracked suggestions in the Apply/Prepare PR prompts | PASS: no creation of issue; policy of qualified preserved |
| P1 | A `e6e1b5c...` + B `651af716...`; literal/ancestrality/negative digest and three public flows | PASS location: group 71; main range and public availability **post-merge pending**, not released |
| P2 | pt/en, guide, generated references/no plugin; distribution 4/4 | PASS focused; mandatory final suite after archive/commit |

### Verification Report: issue-77-native-codex

Official local Skill `openspec-verify-change` discovery/call in this session Apply; `status` and `instructions apply` used as context, not as verdict. Reading of the three deltas, design, task and implementation/tests; no requirement removed/renamed.

| Dimension | Status |
|---|---|
| Completeness | 17/17 tasks implemented (checkboxes reconciled with evidence), 11/11 requirements found |
| Correctness | 11/11 requirements and 35/35 scenarios mapped to the above matrix; real + negative tests; no applicable scenario without proof |
| Coherence | D1–D7 preserved: single source, verifiable additive/ownership selection, native paths, joint transaction, proven execution, isolated smokes and unchangeable A/B; existing script/fixture patterns maintained |

- Distribution (3 requirements/11 scenarios): `scripts/install-global:65-92,149-173,240-315,373-397`; exclusive tests, configuration/override, homonymous and official smokes.
- Update (4/13): `scripts/install-global:325-370,547-890`, `scripts/install.sh:20-86`, `scripts/update.sh`; migration tests, expansion same revision, tampered selection, interruption/rollback and public entries.
- Delivery (4/11): `protocol/AI_WORKFLOW.md:28-64`, identical references, `tests/test_worktree_reservation.py`, `tests/test_native_codex_smoke.py`, full native smoke with inputs/IDs/immutable results and capture gh.
- CRITICAL: 0. WARNING: 0. SUGGESTION: 0. Skill checks not omitted. Strict validate of this change returned 1/1, `valid=true`, no issues in `87543a49...` and will be redone after updating the checkboxes.
- **All checks passed. Ready for archive.** This checks implementation/contract, does not approve merge or replace final gate/CI/independent review; follow-ups delivery above remain explicit.

### Historical intermediate state (replaced by the closeout above)

- Auth isolated solved by [headless official cachefallback](https://developers.openai.com/codex/auth.md?surface=cli): only auth.json explicit copied with restricted permission and removed at the end; config real untouched. Probe native Codex exit 0, thread `01a205d7-9681-7f81-b853-a83d5ce40a6c`, no tools; private proof at `/tmp/opencode/issue77-native-probe-mbw28l2_`.
- Current installer: `e6e1b5c2c7f83bf6efcb3246ee8526afd5f77c8d`, digest `0a683e0295d67ed63fa439d0a541d0192d5b1846a36051d23b055ba9d0a614de`. Previous anchors `d8dd884...`, `d06b4dc...`, `acc97c8...`, `0613945...` and `1b6f01f...` were not amended: new revisions A incorporated selection hardening, preservation CRLF/modes/rechecks, skill diagnosis disabled by name, simultaneous alias migration, and refusal of inconsistent partial states. The later delayer fixed The current literally; final refs of B/HEAD stay out of this commit. Merge commit remains mandatory; API alive confirmed `allow_merge_commit=true`.
- Development groups: full installer 48 tests/exit 0 (`ev-20261123T005353Z-aa800272`), launcher 8/exit 0 (`ev-20261123T005203Z-8157c284`), distribution 4/exit 0 (`ev-20261123T005212Z-f3f326d8`). Wide suite in clean B: 232 tests/exit 0 (`ev-20261123T005710Z-6660bf45`), **is not final gate post-archive**. New subsequent changes require further evidence.
- Native Smoke OpenCode: `ev-20261123T004648Z-5123e676`, exit 0, five official skills loaded/invoked by API in two projects/worktree; `/tmp/opencode/smoke-global-opencode-5jzx8baq/results.json`. There was no execution of model in this smoke; it does not certify complete lifecycle/independence Codex.
- Smoke Codex still **BLOCKED/pendant**, not approved: first attempt (`ev-20261123T004648Z-acaea6be`) had path assertion incompatible with native compact roots rN; corrected for solving real table, without accepting presumed paths. Second (`ev-20261123T005353Z-887e90e2`) proved five skills in three locations, distinct contexts and seven native executions completed, but stopped after proposal commit by checkpoint without reversify. Diagnosis: fixture/controller wrote after checkpoint without opening new verified interval; helper refusal was correct. Fixed smoke, not protection. Still missing complete execution, resume/consultation cross-agent and final tests.
- A focused baseline schema 1 failure used copied working tree directory modes (e.g. 0664) instead of standard Git checkout; fixed the fixture to rebuild reliable Git snapshot manifest. Complete group also revealed fixed OpenSpec fallback without launcher in PATH after change of secure prelight order; only PATH was fixed, preserved the refused adulterated digest assertion.
- Third native execution (`ev-20261123T010347Z-334e49f9`) went through discovery, fresh context, proposal and independent revision (eight threads completed) and Codex→ real OpenCode transfer. It stopped correctly by shell OpenCode still `running` in the first GET: API is asynchronous. Smoke now waits for the terminal result of the exact command, with finite term, before evaluating exit; never converts dispatch into approval.
- Event inspection also revealed default-enabled ChatGPT apps despite empty HOME: the review tried read-only real queries to the fixture (404). No real mutation was observed. Next executions disabled apps, search/browser/computer-use/remote-plugin and subagents by officially supported options, as well as refusing events MCP/web; every GitHub backend should go through the captured `gh` fixture. This restricts only the smoke, not the user.
- Fourth execution (`ev-20261123T011722Z-6ae30314`): resume passed with Codex planner `01a205fc-682f-7c41-9784-f0ce1b36b32f` → OpenCode `ses_dfa0274f5ffeGyhVDeJWLA5b60` → status Codex new `01a205fd-91ab-76b1-b97f-386a90f19694` → fresh Apply `01a205fe-214f-72f3-87ed-f951e5768105`. Same checkout/change/PR draft fixture; unknown writer refused; interrupted shell unapproved; snapshots of Git files and HEAD unchanged in queries. OpenCode here runs session/skills/shell, not template; no chat portability.
- In this execution, Apply and actual test (1/1) passed and Official Verify in thread `01a205fe-be27-7710-a044-91d7e0cb3d76` returned VERIFY_CLEAN. Archive in `01a205ff-6820-7ae1-ae08-a9e6e26641df` correctly requested confirmation: the fixture proposal had omitted design.md, but the CLI still marked it ready. Smoke remains flawed (there was no archive/PR/second issue). Correction: explicitly require all schema artifacts in fixture proposal and validate graph before review/Apply, do not dispense confirmation or create design during Archive. Also fix main as fixture initial branch, consistent with the backend, and python3 in the planned commands.
- New clean B `687a18064362f6d18a085e30c4d017c43167af26`: wide development suite 234 tests/exit 0 (`ev-20261123T011722Z-fc123b4d`), OpenCode exit smoke 0 (`ev-20261123T011722Z-660f5359`). It is not yet final gate post-closeout.
- Self-review found the real case of skills.sh with universal directory Codex and alias OpenCode of the same name. New test initially refused baseline on the second agent because the match repeated the same temporary directory. The current one shares the trusted baseline by name and migrates aliases before the directory, reverting in reverse order. Focused test with rollback of both paths: 7 tests/exit 0, `ev-20261123T013419Z-39a81adf`; without weakening source/bytes/EXDEV/backup.
- Lifecycle fixture now uses real Git with local origin bare and coherent main, allowing unforced commit/push preparation without access to real GitHub; only the gh backend is simulated. This does not prove published/CI/review hosted.
- To comply with the coherent D4 transaction, the missing (new, unpublished) ownership schema 2 explicitly binds the active revision and accepts previous links only when inventoried in the previously proven package. State interrupted with divergent revision, orphaned links or previous missing skill blocks without implicit repair/adoption. It is detail of the integrity of the existing operational record, no new store/lifecycle or reduction of the approved contract; published schema 1 remains compatible. Focused proof: 13 tests/exit 0 (`ev-20261123T015259Z-ae54d69f`). An intermediate indentation edition failed before execution (`ev-20261123T015211Z-8f4ca06b`); corrected in the code itself and resets the group without changing assertions.
- B `651af7167d5800fe5a5378731d8b24be3e3be1d8`: 65 tests focused/exit 0 (`ev-20261123T020151Z-74c6fdd7`), preliminary suite 239/exit 0 (`ev-20261123T020234Z-e7c349ce`), OpenCode five skills/exit 0 (`ev-20261123T020359Z-a9e561c8`). The fifth execution Codex (`ev-20261123T020348Z-61960379`) passed discovery/context/recovery/Apply, but Verify did not return approval: claimed lock denied without running verify. Events also show `SMOKE_GH_CALLS=/dev/null` to bypass backend writing in sandbox read-only. It is not proof of missing product capacity nor approved smoke. Fixture correction: sandbox workspace-write limited to disposable root, explicit prohibition of sources/possion in readers, snapshots before/after unalterable and log gh in literal path unredirected by environment. There is no new adapter or reduction of assertions/HEAD; independence continues distinct execution with reading scope, no promise of immutable sandbox.
- Sixth execution (`ev-20261123T021230Z-01555003`, B `7ef11d2f4e4c83b0c5748de388318e13caa04819`) passed Clean Verify and Real Archive/sync of issue fixture 1 in twelve threads, but the controller failed before preparing PR: snapshot used `git ls-files --cached` and tried lstat of artifacts already moved by Archive. Local correction: explicitly represent the absence of path indexed in fingerprint, instead of assuming presence or ignoring deletions; negative test distinguishes present/absent/link broken/restored. No change of contract/installer or no comparison.
- 7th execution (`ev-20261123T022616Z-09a48f26`) advanced to Prepare PR real, which proved reserve, reused the existing draft and passed unittest/strict validation, but `git add` failed by metadata `.git` read-only in the sandbox. The writer preserved the fonts and did not invent push/park. [Official permissions](https://learn.chatgpt.com/docs/permissions.md) explain that `:workspace` protects `.git/.agents/.codex/.aws` even under a recording parent; explicit permissions only in fixture are required. Probes without model: first called sandbox required `--permission-profile` (`ev-20261123T024053Z-1f809b2c`); second showed that dotted `-c` preserves path key quotes (`ev-20261123T024131Z-38289db2`). Next hypothesis is to pass table TOML complete by override, without editing real config/disable Sandbox/global rules or move commit to the controller.
- Probe of the complete table allowed Git writer, but detected improper inheritance of `:workspace` in the reader (`ev-20261123T024246Z-02dbdbc2`): inherited write rule wins read in the same path. Use father `:read-only` for readers solved the negative (`ev-20261123T024331Z-efdbc85e`). The exact helper now present only in the smoke was exercised by the actual sandbox without model: commit/push local exit 0 and output reader source writing 2 (`ev-20261123T024457Z-3a89f335`); seven negatives focused exit 0 (`ev-20261123T024457Z-408bd95d`). Profile is override by invocation, network deactivated commands, auth.json denied to the commands and common/private Git authorized only to the writer. It is not update of permissions/config nor production dependency; runtime without supported profile blocks the test instead of using full access.

### History initial record (not current status)

- Apply `ses_dfa33e1cfffeWdMuWMEgF2qi91` confirmed reservation and SHA `2a6572d8271a467118aa61f0e952365783af8626`. Independent review of this SHA: session `ses_dfa3609e4ffenAb7XCzOZXHb6A`, callback APPROVED informed by the coordinator; planner stopped by callback. Checkout test policy has not changed since the pin.
- Native prelight: Python 3.14.8, OpenSpec 2.1.1, OpenCode v2.3.2, Codex 0.171.0. No Composer/npm/M2T/services. Disposable Git/HOME Fixtures; Real installation not changed.
- Isolated auth Codex lock: `/tmp/opencode/issue77-codex-auth-9tra60y2/result-ready.json`, `codex login status` exit 1, `Not logged in`. HOME/CODEX_HOME/XDG new, without OPENAI_API_KEY/CODEX_ACCESS_TOKEN; no actual credential copied. Model call and unproven Codex independence. You need isolated authentication authorized by supported mechanism, no agent change or skip.
- Diagnosis of focused tests: the unique execution passed (1 test); the first group of 9 had 8 failures by actual launcher leaking in PATH of fixture; the second execution had 8 distinct failures (`Falta gh no PATH`) after restricting PATH. Both occur in the installation preflight, before publication/kills; are fixture/setup, not application. `command -v gh` confirms `/home/beto/.local/bin/gh`. Simple alternative: keep PATH inherited and ignore collision was rejected for hiding risk. Correction: fixture directory of common dependencies with explicit links to Git/gh/jq/curl/Python, without exposing unselected launcher/runtime. No assertion was removed or weakened. These results are not final gate and no default is declared preexisting.
- After correction of fixture: `ev-20261123T003400Z-f1b218d1`, 10 focused tests, exit 0; `workflow-evidence verify` returned `verified/passed` before this annotation. Evidence of development in dirty tree, do not end gate; this later annotation changes your fingerprint. Exact command and log checksum-bound in the record. The complete suite, complete groups and both smokes have not yet been executed; there is no approved count for them.
- Partial status: only `scripts/install-global`, `tests/test_global_install.py` and this modified handoff. None of the 17 items is fully completed (we lack documentation/contracts/post-checks and native proofs); checkboxes remain open. There is no A/B commit, new pin, PR, archive/sync or Verify invocation of this implementation. The previous public pin does not match the new bytes of work until the future A/B publication; do not use checkout as completed distribution.
- Auth search: [official documentation](https://developers.openai.com/codex/auth/)confirms cache in `CODEX_HOME/auth.json` or keyring, login by browser/APIkey/access token and treat auth.json as password. `codex login --help` confirms `--with-api-key`, `--with-access-token`, `--device-auth`; no option was used to log in. Next action: prepare authorized isolated authentication or explicitly authorize protected re-use of the existing cache, without copying config, exposing secrets or writing in the real HOME; then resume Apply at the same checkout/reserve.

The two historical failures below were observed in the native transcript of the Apply session, in the HEAD indicated and with local changes. SHA identifies this context, does not certify a clean execution or constitutes independent proof; only the third result has log checksum-bound. Different signatures reflect real messages other than the prelight, do not artificial reclassification of the same failure.

```attempt-log
{
  "attempt_log": 1,
  "entries": [
    {
      "kind": "attempt", "seq": 1, "obligation": "installer-focused",
      "signature": "InstallError: comando de outra origem precede launcher no PATH",
      "target": "9 testes focados GlobalInstallTests", "class": "environment/bootstrap",
      "hypothesis": "A fixture herdada usa somente dependências de teste",
      "change": "Implementação inicial de seleção e testes novos", "change_target": "application",
      "observed_effect": "8/9 falharam no preflight porque o launcher real era descoberto",
      "result": "fail", "evidence": ["2a6572d8271a467118aa61f0e952365783af8626"]
    },
    {
      "kind": "attempt", "seq": 2, "obligation": "installer-focused",
      "signature": "InstallError: falta gh no PATH",
      "target": "mesmos 9 testes focados GlobalInstallTests", "class": "environment/bootstrap",
      "hypothesis": "PATH com diretórios de sistema evita launcher real e contém dependências comuns",
      "change": "Restringir PATH da fixture a bin local e diretórios de sistema", "change_target": "fixture",
      "observed_effect": "8/9 falharam antes de instalar: gh está no bin do usuário, não no sistema",
      "result": "fail", "evidence": ["2a6572d8271a467118aa61f0e952365783af8626"]
    },
    {
      "kind": "diagnosis", "seq": 3,
      "group": {"obligation": "installer-focused", "signature": "InstallError: falta gh no PATH"},
      "class": "environment/bootstrap",
      "checked": {
        "phase": "preflight do instalador, antes de manifesto e publicação",
        "scope": "HOME/PATH descartáveis da fixture unittest",
        "lifecycle": "instalação inicial bloqueada; active ainda ausente",
        "consumers": "preflight precisa gh; inspect_launcher recusa comando real de outra origem"
      },
      "runtime_proof": ["2a6572d8271a467118aa61f0e952365783af8626"],
      "simplest_alternative": "Restaurar PATH herdado foi rejeitado: reintroduz colisão real",
      "choice_rationale": "command -v gh confirmou bin do usuário; links explícitos isolam dependências sem abrir o PATH do usuário",
      "next_hypothesis": "Diretório comum de ferramentas fixture resolve gh sem vazar launcher ou runtime não selecionado"
    },
    {
      "kind": "attempt", "seq": 4, "obligation": "installer-focused",
      "signature": "InstallError: falta gh no PATH",
      "target": "mesmos 9 testes + cenário exclusivo por agente", "class": "fixture/isolation",
      "hypothesis": "Links explícitos para dependências comuns isolam o preflight",
      "change": "Diretório common-tools fixture com Git/gh/jq/curl/Python; manter PATH restrito",
      "change_target": "fixture", "observed_effect": "10 testes passaram, exit 0",
      "result": "pass", "evidence": ["evidence:ev-20261123T003400Z-f1b218d1"]
    },
    {
      "kind": "resolution",
      "group": {"obligation": "installer-focused", "signature": "InstallError: falta gh no PATH"},
      "outcome": "passed", "via_seq": 4
    },
    {
      "kind": "attempt", "seq": 5, "obligation": "codex-smoke",
      "signature": "AssertionError: absolute skill path absent in native compact inventory",
      "target": "smoke_global_codex.py", "class": "assertion/contract",
      "hypothesis": "debug prompt-input apresenta cada caminho absoluto completo",
      "change": "Smoke nativo inicial", "change_target": "test",
      "observed_effect": "Uma thread real terminou; inventário codifica paths como rN mais tabela de roots",
      "result": "fail", "evidence": ["evidence:ev-20261123T004648Z-acaea6be"]
    },
    {
      "kind": "attempt", "seq": 6, "obligation": "codex-smoke",
      "signature": "reservation checkpoint exit 3: verify current baseline before writing/checkpointing",
      "target": "smoke_global_codex.py", "class": "fixture/isolation",
      "hypothesis": "Resolver roots compactos permite seguir pelo lifecycle real",
      "change": "Resolver rN e exigir carregamento real do corpo das cinco skills", "change_target": "test",
      "observed_effect": "Descoberta em três locais e contexto novo passaram; sete threads terminaram; controle parou após commit sem reverify",
      "result": "fail", "evidence": ["evidence:ev-20261123T005353Z-887e90e2"]
    },
    {
      "kind": "diagnosis", "seq": 7,
      "group": {"obligation": "codex-smoke", "signature": "reservation checkpoint exit 3: verify current baseline before writing/checkpointing"},
      "class": "fixture/isolation",
      "checked": {
        "phase": "controlador após retorno Codex e git commit da proposta",
        "scope": "worktree descartável registrada; sessão nativa real como owner",
        "lifecycle": "checkpoint fechou intervalo anterior; controlador precisava reverify antes do commit",
        "consumers": "handoff/commit/checkpoint do smoke; proteção worktree-reservation correta"
      },
      "runtime_proof": ["evidence:ev-20261123T005353Z-887e90e2"],
      "simplest_alternative": "Adicionar verify imediatamente após cada checkpoint e antes da próxima escrita",
      "choice_rationale": "Não aceitar drift automaticamente nem enfraquecer helper; código de produção não é a causa",
      "next_hypothesis": "Intervalos de escrita explícitos permitem commit e fresh Apply sem perder proteção"
    },
    {
      "kind": "attempt", "seq": 8, "obligation": "installer-complete",
      "signature": "AssertionError: digest refusal absent; launcher path missing",
      "target": "test_global_install.py", "class": "fixture/isolation",
      "hypothesis": "Fixture de fallback ainda satisfaz pré-requisitos anteriores ao download",
      "change": "Grupo completo após publicação B", "change_target": "none",
      "observed_effect": "46/47 passaram; fallback recusou launcher fora do PATH antes de atingir digest",
      "result": "fail", "evidence": ["evidence:ev-20261123T005212Z-f8047ef4"]
    },
    {
      "kind": "attempt", "seq": 9, "obligation": "installer-complete",
      "signature": "AssertionError: digest refusal absent; launcher path missing",
      "target": "test_global_install.py", "class": "fixture/isolation",
      "hypothesis": "Incluir bin global descartável alcança a mesma fronteira negativa de digest",
      "change": "Somente PATH da fixture; mesma asserção de digest e não execução", "change_target": "fixture",
      "observed_effect": "48 testes passaram, incluindo novo negativo de capacidade Codex", "result": "pass",
      "evidence": ["evidence:ev-20261123T005353Z-aa800272"]
    },
    {
      "kind": "resolution",
      "group": {"obligation": "installer-complete", "signature": "AssertionError: digest refusal absent; launcher path missing"},
      "outcome": "passed", "via_seq": 9
    },
    {
      "kind": "attempt", "seq": 10, "obligation": "codex-smoke",
      "signature": "AssertionError: native OpenCode shell still running on first GET",
      "target": "smoke_global_codex.py --cross-agent-opencode", "class": "fixture/isolation",
      "hypothesis": "Reverify após checkpoint permite revisão e retomada nativa",
      "change": "Intervalos verificados e cenário de retomada por sessão/shell OpenCode", "change_target": "test",
      "observed_effect": "Oito threads terminaram; proposta/review e handoff passaram; shell assíncrono não tinha resultado terminal no GET imediato",
      "result": "fail", "evidence": ["evidence:ev-20261123T010347Z-334e49f9"]
    },
    {
      "kind": "diagnosis", "seq": 11,
      "group": {"obligation": "codex-smoke", "signature": "AssertionError: native OpenCode shell still running on first GET"},
      "class": "fixture/isolation",
      "checked": {
        "phase": "leitura da mensagem shell após POST API 204",
        "scope": "servidor privado OpenCode no HOME descartável",
        "lifecycle": "shell nativo despachado, ainda running; não é teste aprovado",
        "consumers": "native_shell e verificação do teste interrompido"
      },
      "runtime_proof": ["evidence:ev-20261123T010347Z-334e49f9"],
      "simplest_alternative": "Esperar status terminal do comando exato por leitura nativa delimitada",
      "choice_rationale": "Preservar a asserção de término/exit; não usar sleep fixo nem aceitar running como sucesso",
      "next_hypothesis": "Resultado terminal real permite distinguir consulta bem-sucedida e teste interrompido sem aprovar este último"
    },
    {
      "kind": "attempt", "seq": 12, "obligation": "codex-smoke",
      "signature": "AssertionError: native archive awaited confirmation for unfinished design artifact",
      "target": "smoke_global_codex.py --cross-agent-opencode", "class": "fixture/isolation",
      "hypothesis": "Esperar shell terminal permite avançar retomada e lifecycle",
      "change": "Wait nativo delimitado e restrição de conectores externos", "change_target": "test",
      "observed_effect": "Retomada, fresh Apply, teste real e Verify passaram; Archive manteve change ativa por design.md ready",
      "result": "fail", "evidence": ["evidence:ev-20261123T011722Z-6ae30314"]
    },
    {
      "kind": "diagnosis", "seq": 13,
      "group": {"obligation": "codex-smoke", "signature": "AssertionError: native archive awaited confirmation for unfinished design artifact"},
      "class": "fixture/isolation",
      "checked": {
        "phase": "Archive oficial após Apply/teste/Verify concluídos",
        "scope": "proposta fixture mínima, artefato design.md ausente",
        "lifecycle": "CLI status mantém design ready e skill exige confirmação de artefato pendente",
        "consumers": "contrato schema planning → Archive; a recusa nativa é correta"
      },
      "runtime_proof": ["evidence:ev-20261123T011722Z-6ae30314"],
      "simplest_alternative": "Exigir design e demais artefatos do schema no Propose antes de review/Apply",
      "choice_rationale": "Não simular confirmação nem reduzir gate; manter Archive e validação oficiais intactos",
      "next_hypothesis": "Grafo de planejamento completo permite sync/archive sem aprovação excepcional"
    },
    {
      "kind": "attempt", "seq": 14, "obligation": "codex-smoke",
      "signature": "AssertionError: native verifier withheld approval for unattempted reservation lock",
      "target": "smoke_global_codex.py --cross-agent-opencode", "class": "fixture/isolation",
      "hypothesis": "Grafo completo permite lifecycle até Archive",
      "change": "Design obrigatório, origin bare real e recibo SIGINT exato", "change_target": "test",
      "observed_effect": "Onze threads terminaram e recovery passou; Verify conferiu código/teste mas alegou lock negado sem tentativa e precisou redirecionar log gh",
      "result": "fail", "evidence": ["evidence:ev-20261123T020348Z-61960379"]
    },
    {
      "kind": "diagnosis", "seq": 15,
      "group": {"obligation": "codex-smoke", "signature": "AssertionError: native verifier withheld approval for unattempted reservation lock"},
      "class": "fixture/isolation",
      "checked": {
        "phase": "Verify nativo de leitura após Apply/teste",
        "scope": "sandbox read-only impedia até append do backend gh fora do checkout",
        "lifecycle": "reviewer não é writer; não deve verificar reserva usando identidade do owner",
        "consumers": "gh fixture escreve captura; snapshots já verificam imutabilidade real de fontes/modes/HEAD"
      },
      "runtime_proof": ["evidence:ev-20261123T020348Z-61960379"],
      "simplest_alternative": "Permitir metadados no diretório descartável com escopo de fontes read-only explícito e snapshot obrigatório",
      "choice_rationale": "Não aprovar relatório incompleto, não remover lock/asserções e não interpretar alegação sem comando como runtime proof",
      "next_hypothesis": "Leitores podem consultar backend capturado sem alterar fontes nem tentar assumir posse"
    },
    {
      "kind": "attempt", "seq": 16, "obligation": "codex-smoke",
      "signature": "FileNotFoundError: source snapshot lstat of archived indexed artifact",
      "target": "smoke_global_codex.py --cross-agent-opencode", "class": "fixture/isolation",
      "hypothesis": "Metadados permitidos e escopo de leitura explícito destravam Verify",
      "change": "Captura gh literal e permissões da raiz descartável, sem mudar asserções", "change_target": "test",
      "observed_effect": "Doze threads terminaram; Verify limpo e Archive/sync passaram; snapshot não suportava deleção indexada antes do PR",
      "result": "fail", "evidence": ["evidence:ev-20261123T021230Z-01555003"]
    },
    {
      "kind": "diagnosis", "seq": 17,
      "group": {"obligation": "codex-smoke", "signature": "FileNotFoundError: source snapshot lstat of archived indexed artifact"},
      "class": "fixture/isolation",
      "checked": {
        "phase": "snapshot antes da preparação de PR, após Archive",
        "scope": "git ls-files --cached inclui paths removidos do working tree",
        "lifecycle": "Archive moveu corretamente os artefatos antes de git add/commit",
        "consumers": "identidade de fontes deve codificar ausência, não omitir a entrada nem exigir existência"
      },
      "runtime_proof": ["evidence:ev-20261123T021230Z-01555003"],
      "simplest_alternative": "Hash de marcador MISSING para entrada indexada ausente, mantendo path e HEAD no fingerprint",
      "choice_rationale": "Preserva detecção de deleção/restauração sem alterar o Archive oficial ou fazer commit artificial durante ele",
      "next_hypothesis": "Snapshot representa transições Git válidas e permite executar preparação fixture real"
    },
    {
      "kind": "attempt", "seq": 18, "obligation": "codex-smoke",
      "signature": "Permission denied: native git add index.lock under protected metadata",
      "target": "smoke_global_codex.py --cross-agent-opencode", "class": "fixture/isolation",
      "hypothesis": "Fingerprint com ausência permite preparar PR após Archive",
      "change": "Codificar arquivo indexado ausente e provar distinção em teste negativo", "change_target": "test",
      "observed_effect": "Prepare PR reutilizou draft e passou testes/validação; git add negado pelo sandbox antes de commit/push/park",
      "result": "fail", "evidence": ["evidence:ev-20261123T022616Z-09a48f26"]
    },
    {
      "kind": "diagnosis", "seq": 19,
      "group": {"obligation": "codex-smoke", "signature": "Permission denied: native git add index.lock under protected metadata"},
      "class": "fixture/isolation",
      "checked": {
        "phase": "git add durante Prepare PR",
        "scope": "Git common dir/worktree metadata da fixture; pai gravável não remove proteção .git",
        "lifecycle": "necessário commit/push nativo, não dispensar preparação",
        "consumers": "perfil :workspace protege .git; sandbox suporta perfil explícito; override dotted não interpreta chave path entre aspas; leitores devem herdar :read-only"
      },
      "runtime_proof": ["evidence:ev-20261123T022616Z-09a48f26", "evidence:ev-20261123T024053Z-1f809b2c", "evidence:ev-20261123T024131Z-38289db2", "evidence:ev-20261123T024246Z-02dbdbc2", "evidence:ev-20261123T024457Z-3a89f335"],
      "simplest_alternative": "Perfil oficial com exceção de escrita apenas no Git descartável para writer e fontes read-only para leitores",
      "choice_rationale": "Verificar com sandbox CLI sem modelo antes de novo smoke caro; não usar danger-full-access nem alterar usuário/global",
      "next_hypothesis": "Tabela TOML completa com pais writer/reader distintos permite somente exceção Git writer documentada e mantém fontes reader protegidas"
    },
    {
      "kind": "attempt", "seq": 20, "obligation": "codex-smoke",
      "signature": "Permission denied: native git add index.lock under protected metadata",
      "target": "smoke_global_codex.py --cross-agent-opencode", "class": "fixture/isolation",
      "hypothesis": "Perfil oficial por execução permite somente Git writer e metadados fixture necessários",
      "change": "Override TOML completo com parent :workspace para writer e :read-only para leitor, exceções Git exatas e auth deny", "change_target": "test",
      "observed_effect": "Vinte threads concluídas; duas issues com testes/Verify/Archive/PR/push local/park e retomada completa; sem comentários ou duplicatas",
      "result": "pass", "evidence": ["evidence:ev-20261123T024546Z-fe334d2b"]
    },
    {
      "kind": "resolution",
      "group": {"obligation": "codex-smoke", "signature": "Permission denied: native git add index.lock under protected metadata"},
      "outcome": "passed", "via_seq": 20
    }
  ]
}
```
