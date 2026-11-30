# Design

## Context

See proposal.md — Why. Relevant current state (main @ `5825a9c`):

- `protocol/TEST_STRATEGY.md` ("Implement and diagnosis") is the unique source of the two-try rule; it is packaged by `scripts/sync-plugin` in `skills/{implement-issue,openspec-workflow,apply-issue,prepare-pr,pr-audit,post-pr-audit,address-pr-review,milestone-orchestrator}/references/TEST_STRATEGY.md` and mirrored in `plugins/my-ai-skills/`.
- `skills/apply-issue/SKILL.md` ("Integration test feedback loop") already defines the failure classes `environment/bootstrap`, `fixture/isolation`, `implementation`, `assertion/contract`, `intermittent`.
- `skills/milestone-orchestrator/SKILL.md` already defines states `NEEDS_INPUT`, `NEEDS_REPLAN`, `BLOCKED`, `RESOURCE_QUEUED`; `scripts/workflow-event` already defines waiting ratios (`owner_input`, `runtime_capacity`, `external`...).
- Helpers are Python stdlib (`scripts/workflow_metrics.py` + CLI thin `scripts/workflow-event`) with `tests/` in `unittest`.

## Goals / Non-Goals

**Goals:**
- Short and unique format of the trial record, documented in `TEST_STRATEGY.md` and embedded in the existing handoff.
- deterministic checker (`scripts/attempt-log check`) that makes acceptance criteria testable by fixtures.

**Non-Goals:**
- Do not run tests, or capture logs/HEAD/fingerprint (belongs to #31), or observe process/runtime status (belongs to #32).
- Do not change `scripts/workflow-event`/`workflow_metrics.py` or run record schema.
- Do not create new step, approval, user command or separate protocol document.
- Do not interpret semantically XML/config of the consumer; the verifier validates the structure of the claim (the paths cited), not the Magento domain.

## Decisions

### D1 — Apply’s serial prerequisite, independent of schema of #31 (ruling R2)

**Choose:** #35, #31, #32 and #33 **merged are operational prerequisite** of this Application in serial order (#35 → #31 → #32 → #33 → #34); the 0.1 task to be missed. This does not create dependence on **schema** of the #31 manifest: #34 does not read, copy or validate it, nor depends on M2T. The diagnostic capability, already defined by the issue as independent of the M2T producer, is composed of artifacts merged by portable references and obligation IDs.

**Reasons:**
1. The issue declares reuse "when available" and that the diagnosis "can advance independently" of the M2T producer; the batch review fixed the order of integration with the changes of this repository.
2. Disjoint responsibilities: #31 owns the **executive facts** (evidence statement); #32 of the **executive status/correlation** and enum of waiting reasons; #34 of the **diagnosis ratio** (signature, obligation, hypothesis, classification, contract claim, block) and block classification.
3. An attempt/group covers several executions; so the reasoning record does not fit in the manifest by execution of #31.
4. The plans of #31 and #32 are published and the batch revision (issuecomment-6621848490) set the composition below; there is no need to attach the verifier to the manifest format.

**Composition (normative):**
- O bloco cercado ` ```attempt-log ` é o **único** registro de raciocínio de tentativas; vive na seção Validation existente do PR/handoff do Apply. #31 não reserva `extensions.attempts`; nada de #34 entra no manifesto.
- `evidence[]` of an attempted execution = `evidence:<evidence_id>` when `workflow-evidence` (#31) registered execution; otherwise URL GitHub or SHA. `path#Lnn` relative to the repository is allowed **only** in code/definition quotations (`definition_ref`, `runtime_proof`, `inheritance_proof`), never as evidence of execution. Absolute or temporary paths (`/tmp/…`, `/home/…`) are never evidence (`E_EVIDENCE_REF`).
- `obligation` uses the same ID line of the validation matrix, shared with the handoff of #31; the verifier does not query the fields of the manifest.
- The verifier treats references such as strings with syntactic validation; it never opens manifests or solves `evidence:` (regardless of #31 and M2T schema).

**Rejected alternative:** record attempts at `extensions` of the manifest or resolve `evidence:` within the verifier — coupled #34 to schema of #31 and would fragment a group among manifests.

### D2 — Where the Register Lives

Block surrounded ` ```attempt-log ` contendo JSON, dentro da seção **Validation** do handoff/PR (`templates/pull-request.md`) ou do comentário de handoff do Apply, **depois** das linhas de obrigação de #31 (`PASS|FAIL|NOTRUN: <obligation> — evidence:<id> (<verify state>]]`), sem reestruturar a seção (R9). JSON (stdlib) em vez de YAML (exigiria PyYAML). O bloco é obrigatório apenas quando houve falha repetida. Alternativa rejeitada: eventos novos em `workflow-event` — run record has unique writer (orquestrator), is edited by #31/#32 and is not read by the PR reviewer.

### D3 — Format (summary; normative text in `TEST_STRATEGY.md`)

```json
{"attempt_log": 1, "entries": [
  {"kind": "attempt", "seq": 1, "obligation": "R2/T1", "target": "AddressTest::testSave",
    "signature": "validator read country=US", "class": "fixture/isolation",
    "hypothesis": "override de config no escopo default", "change": "n/a (primeira)",
    "change_target": "fixture", "observed_effect": "validador ainda lê US no escopo default",
    "result": "fail", "evidence": ["evidence:ev-20261104T120000Z-1a2b3c4d"]},
  {"kind": "diagnosis", "seq": 3, "group": {"obligation": "R2/T1", "signature": "validator read country=US"},
   "class": "fixture/isolation", "checked": {"phase": "...", "scope": "...", "lifecycle": "...", "consumers": "..."},
   "runtime_proof": ["evidence:ev-20261104T121500Z-5e6f7a8b", "app/code/Vendor/Module/etc/config.xml#L12"], "simplest_alternative": "fixture BR", "choice_rationale": "...",
   "next_hypothesis": "fixture BR elimina dependência do escopo"},
  {"kind": "contract_claim", "seq": 5, "definition_ref": "etc/adminhtml/system.xml#L40",
   "cited_path": "section/general/group/locale", "field_path": "section/general/group/locale/field/timezone",
   "scope": "store", "observation": "...", "inference": "...", "confirmation": "...", "inheritance_proof": null},
  {"kind": "replan", "seq": 6, "basis": ["claim:5"], "openspec_revision": "requested"},
   {"kind": "blocker", "seq": 7, "group": {"obligation": "R2/T1", "signature": "validator read country=US"}, "type": "technical", "wait_reason": "environment", "evidence": ["https://github.com/owner/repo/actions/runs/123"],
    "diagnosis": "seq:3", "options": [], "impact": "", "researchable": false},
   {"kind": "resolution", "group": {...}, "outcome": "blocked", "via_seq": 7}
]}
```

- **Group key** = (`obligation`, `normalize(signature)`), where `normalize` = lowercase + collapsed spaces. `target`, command and filter stay out of the key (group requirement). The executable writes the signature without volatile parts (timestamps, temporary paths); the verifier does not try to infer this.
- **Progress**: `result` ?{`pass`, `fail`}. An attempt `fail` with a different signature in the same obligation opens a new episode (progress from the previous one), keeping the group key for comparison. See D8 for lifecycle and final gate. `observed_effect` records the factual effect of the execution (including value/scope/runtime phase when relevant), not ID or the interpretation of the evidence. To compare texts, `normalize` = tiny + collapsed spaces; box/space only differences do not constitute change. A new reference does not prove a different effect in itself.
- **Repeated hypothesis**: the attempt after the first of the group has `change` and `observed_effect`. When `normalize(hypothesis)` already appeared in the group, it requires `observed_change` not empty specifically describing the difference between the previous observation of this hypothesis and the current one, `evidence[]` with at least one reference not yet used in the group that supports this difference and `normalize(observed_effect)` different from the effect of that previous attempt. The same group signature can coexist with different observed effect (e.g. value or effective phase changed without eliminating the failure), therefore not rejecting just because the signature is equal. If signature and effect remain equal, repeated hypothesis does not just pass through new ID; genuinely new hypothesis can be tested even with the same effect. The verifier confers presence, refs and normalized comparison; the reviewer confers that the summary and evidence actually sustain the change, without opening the manifest of #31.
- **Third attempt**: Count consecutive `fail` results with no progress in the key's current episode. A different signature ends the episode, and a later return to the key starts a new one. After two consecutive failures, any further attempt in that episode requires a complete `diagnosis` recorded after the 2nd failure and before the attempt, even if the attempt is declared a `pass`. A later result does not retroactively make up for the missing diagnosis. A `pass` resets the obligation's consecutive-failure count.
- `class` ? classes of `apply-issue`, grouped in the three of TEST_STRATEGY (application: `implementation`; assertion/fixture: `assertion/contract`, `fixture/isolation`; environment/setup: `environment/bootstrap`) + `intermittent`.
- `change_target` ∈ {`application`, `test`, `fixture`, `environment`, `plan`, `none`}.

### D4 — Checker rules (stable test codes)

| Code | Regra | Criteria/Scenario |
|---|---|---|
| `E_FIELD` | mandatory field absent/empty | registro |
| `E_EVIDENCE_REF` | `evidence[]` item (try/block) other than `evidence:ev-<8 dígitos>T<6 dígitos>Z-<hex8>` (portable reference of #31, no query to schema), URL `https://github.com/…` or SHA hex 7–64; absolute/temporary path or `path#Lnn` as evidence of execution is rejected. Quotes (`definition_ref`, `runtime_proof`, `inheritance_proof`) also accept `path#Lnn` relative, never absolute; `basis` replan uses `claim:<seq>` or new evidence reference | registration, R2 |
| `E_RETRY_LIMIT` | any attempt after two equivalent failures **in the uninterrupted episode** without `diagnosis` complete after the 2nd failure and prior to the attempt, regardless of `result=pass|fail`; `A,A,B,A` does not inherit A’s earlier streak | AC1, T1 |
| `E_NO_NEW_EVIDENCE` | repeated hypothesis without concrete `observed_change`, without new ref supporting the change or with normalized `observed_effect` equal to the previous attempt of this hypothesis; ID new isolated not enough, effect in fact different with new ref can pass even under equal signature | AC2 |
| `E_DIAG_INCOMPLETE` | diagnosis without `checked.{phase,scope,lifecycle,consumers}`, `runtime_proof` (or `"not_applicable: <motivo>"`), `simplest_alternative`, `choice_rationale`, `next_hypothesis` | T1 |
| `E_FOCUS` | failure `environment/bootstrap` unresolved in the same obligation and editing `application`, even after intermediate attempt; only `pass` subsequent obligation or complete diagnosis of reclassification of the environment failure with new execution proof (not only code/ID old), before editing, cleans the guard | T4 |
| `E_CLAIM_ANCESTOR` | `cited_path` is a strict ancestor of `field_path` and `inheritance_proof` empty | AC3, T2 |
| `E_CLAIM_INCOMPLETE` | claim without `definition_ref`/`scope`/`observation`/`inference`/`confirmation` | AC3 |
| `E_REPLAN_BASIS` | `replan` whose `basis` does not indicate accepted claim or new evidence | AC4, T3 |
| `E_UNRESOLVED` | (mode `--final`) **active obligation episode** whose last attempt is `fail` without `resolution` `blocked` valid; progressed historical episodes remain unapproved, but do not block alone | AC5 |
| `E_WEAKENED` | `resolution.outcome` outside {`passed`,`blocked`} (e.g.: `skipped`, `assertion_relaxed`), `passed` without `via_seq` of the last attempt `pass` of the group (an earlier `pass` does not delete later failure) or `blocked` without `blocker` valid from the same group referenced by `via_seq` | AC5 |
| `E_BLOCKER` | `type` invalid; `wait_reason` incompatible with type (table R7); `business_decision` without ≥2 `options` and `impact`, or with `researchable=true`; `technical` without `diagnosis`/`evidence`; `capacity` without `missing_capability` | AC6, R7 |

Output: JSON `{valid, ready, groups:[{key, attempts, status: open|resolved|blocked|progressed, replan_required}], violations:[{code, seq, message}], blocker_state}`. `progressed` is state **history not approved**Not a new one. `resolution.outcome`: ver D8. `valid` means only correct structure/rules (`violations` vazio); `ready` no `--final` means that the active episode of each obligation is approved by the last attempt `pass` with resolution `passed` referencing this attempt, without active episode pending, blocked or pending replan. `--final`, `ready=null` e exit 0/1 seguem `valid`; with `--final`, exit 0 only if `valid && ready`, 1 if violations **ou** lock/replan valid but not approved, 2 for malformed entry. `resolution.blocked` with `via_seq` apontando `blocker` valid from the same episode preserves `valid=true`, `status=blocked`, `ready=false` and exit 1 as an asset; `prepare-pr` MUST NOT treat this exit as approval. `blocker_state` reflects lock **ativo** or replan pending, not a historical lock. The R7 table remains (without new states of the orchestrator; enum of waiting reasons belongs to #32):

| Tipo (#34) | State of the orchestrator | Waiting ratio `workflow-event` |
|---|---|---|
| `technical` | `BLOCKED` | `environment` (sandbox/service) or `dependency`/`external` |
| `capacity` | `RESOURCE_QUEUED` | `runtime_capacity` |
| `business_decision` | `NEEDS_INPUT` | `owner_input` |
| `replan` aceito | `NEEDS_REPLAN` | — (rework `replan`) |

### D4b — CLI without bytecode (R6)

`scripts/attempt-log` MUST set `sys.dont_write_bytecode = True` before importing `attempt_log.py`. `test_helpers_do_not_write_bytecode` of #35 automatically discovers Python CLIs in the `scripts/sync-plugin` loop/install list; include `attempt-log` there does the test exercise without manually editing the test (confirm this in Apply).

### D5 — Integration of skills (no new stage)

- `TEST_STRATEGY.md`: extends only the section "Implement and diagnosis" (R9; #31 adds Evidence column and "Evidence handoff" after "Review and stop"; #33 inserts pre-flight before "Chouse the providing layer") with the format, the D1 reference rule, the rules and the command; it remains the only source (bundled).
- `apply-issue`: only the paragraph "On failure..." (R9), register the block, run `attempt-log check` before any attempt after two failures (including what is expected to pass) and before declaring contradiction/blocking; require field proof; reclassify before changing layer.
- `prepare-pr`/template: include the optional block in the Validation of PR, after the obligation lines of #31, when there is repeated failure and run `attempt-log check --final`; exit 1 per violation **or valid lock** = `NOT READY FOR PR`. Reviewer distinguishes `valid` from `ready`, without interpreting block classification as release.
- `milestone-orchestrator`: Only the "Exceptional states" line (R9) — blocking report uses the classification and the R7 table of states/waiting ratios; researchable facts are investigated by the worker.
- `AI_WORKFLOW.md` line of test coverage and READMES: one sentence each, in parity.
- `pr-audit`/`post-pr-audit`/`address-pr-review` receive the regenerated rule via `references/TEST_STRATEGY.md` — without direct editing.

### D6 — Requirement matrix → code → test (risk-based, TEST_STRATEGY)

| Scenery | Criterion/risk | Camada | Proof (new/existing) |
|---|---|---|---|
| T1 override without effect ×2 → 3rd attempt without a diagnosis | AC1 | Unit (execution fixture) | new `test_t1_retry_limit_requires_diagnosis` + `t1_override_no_effect.json` |
| T1 two failures → 3rd attempt marked `pass` without diagnosis; with previous diagnosis passes | AC1, reject retroactive approval | Unit | new `test_third_pass_still_requires_diagnosis` + diagnosed positive case |
| T1 with complete diagnosis + new hypothesis (fixture BR) passes | AC1, AC2, simple alternative | Unit | new `test_t1_diagnosed_alternative_accepted` |
| Renamed command/filter keeps group | grouping | Unit | new `test_grouping_ignores_command_and_target` |
| Repeated hypothesis without evidence | AC2 | Unit | new `test_repeated_hypothesis_rejected` |
| Repeated hypothesis, new ref but equal signature/effect; real effect change with abstract and new ref | AC2, substantive evidence without indiscriminate rejection | Unit | new `test_new_id_same_effect_rejected`, `test_repeated_hypothesis_changed_effect_accepted`, `test_observed_change_missing_or_uncited_rejected` |
| T2 group × field | AC3 | Unit (review fixture) | new `test_t2_group_vs_field_claim_rejected` + `t2_group_vs_field.json` |
| T3 allegation accepted → replan | AC4 | Unit (handoff simulation) | new `test_t3_replan_with_basis` / `test_replan_without_basis_rejected` |
| T4 service failure → changes app | focus | Unit (execution fixture) | new `test_t4_environment_focus` + `t4_service_before_phpunit.json` |
| Environment fails → other subscription/class fails → app editing | T4; intermediate does not clean guard | Unit | adicionar `test_environment_focus_intermediate_does_not_bypass` |
| Environment fails → same obligation passes → app editing | T4; guard does not block previous success | Unit | adicionar `test_environment_focus_cleared_by_pass` |
| Environment failure → diagnosis reclassifies with new proof × old/insulated/incomplete code → app edition | T4; substantive proof | Unit | add `test_environment_reclassification_requires_new_runtime_proof` (positive and negative); reviewer confirms content without opening manifest of #31 |
| Pending group in `--final`; skip resolution | AC5 | Unit | new `test_final_unresolved_not_approval`, `test_weakened_resolution_rejected` |
| The failure → B different failure → B passes, A remains history not approved | AC1, AC5; final success after progress without fictitious approval | Unit + CLI subprocess | add `test_progressed_history_final_ready` (checks `valid=true`, `ready=true`, A=`progressed`, B=`resolved`, exit 0); `test_progressed_history_active_failure_not_ready` |
| A,A → B → A fails and then A fails again | AC1; reset the episode while retaining the limit for a new streak | Unit | Add `test_signature_return_starts_new_episode` (no `E_RETRY_LIMIT` for the 1st or 2nd attempt of the new A episode; the 3rd attempt without a diagnosis yields `E_RETRY_LIMIT`) |
| `passed` of previous attempt followed by `fail` | AC5 Success does not erase later failure | Unit | new `test_old_pass_cannot_resolve_last_fail` |
| Valid block associated with the group in `--final` | AC5, structural ? ready for PR | Unit + CLI subprocess | new `test_valid_blocked_final_not_ready_exit_one` (`valid=true`, `ready=false`, `violations=[]`, `blocker_state` preserved) |
| Blocks 3 types + searchable | AC6 | Unit | new `test_blocker_classification` |
| CLI exit codes and JSON | helper integration | Light integration (subprocess) | new `test_cli_check_exit_codes` |
| Absolute reference/`/tmp` or `path#Lnn` as evidence of execution | R2, #31 "Way /tmp ... insufficient" | Unit | new `test_evidence_ref_rejects_paths` |
| Mapping type → state → waiting ratio | AC6, R7 | Unit | estende `test_blocker_classification` |
| CLI does not record `__pycache__` | R6, #35 | Light integration | existing (#35) `test_helpers_do_not_write_bytecode` discovers `attempt-log` from the list of `sync-plugin` and executes it without environment variable |
| Distribution | sync | Check | `scripts/sync-plugin` + `git diff --exit-code plugins/ skills/*/references/` |
| Existing metrics | regression | Unit | existente `tests/test_workflow_metrics.py` |

No risk of payment/authorization/data; normal depth. Local command: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`.

### D7 — Files expected in Apply

Created: `scripts/attempt_log.py`, `scripts/attempt-log` (0755, `sys.dont_write_bytecode = True` before import), `tests/test_attempt_log.py`, `tests/fixtures/attempt_log/{t1_override_no_effect,t1_diagnosed_alternative,t2_group_vs_field,t3_replan_with_basis,t4_service_before_phpunit,final_unresolved,blockers}.json`, `plugins/my-ai-skills/scripts/{attempt-log,attempt_log.py}` (generated).
Edited: `protocol/TEST_STRATEGY.md` ("Implement and diagnosis"), `protocol/AI_WORKFLOW.md`, `skills/apply-issue/SKILL.md` ("On failure..."), `skills/prepare-pr/SKILL.md`, `skills/milestone-orchestrator/SKILL.md` ("Exceptional states"), `skills/update-ai-workflow/SKILL.md` (helper `attempt-log` + company `attempt_log.py`), `templates/pull-request.md` (optional block after lines of #31), `scripts/sync-plugin` (entry into the loop of helpers + line `install -m 0644` of the company), `README.md`, `README.en.md` (covering graph, list of scripts, helpers table, installation lines `cp …/attempt-log` and `cp …/attempt_log.py`, `chmod`, `test -x .ai-workflow/scripts/attempt-log` and `test -f .ai-workflow/scripts/attempt_log.py`, parity). #35 bytecode test: automatic discovery, **without anticipated edition**; check that the new CLI entered the test.
Regenerated (via `scripts/sync-plugin` after the final rebase, never by hand): `skills/*/references/TEST_STRATEGY.md`, `skills/{milestone-orchestrator,milestone-progress}/references/AI_WORKFLOW.md`, `skills/prepare-pr/references/pull-request.md`, `plugins/my-ai-skills/**` corresponding.
OpenSpec file: archive in `openspec/changes/archive/*-issue-34-retry-hypothesis-log/` and `openspec/specs/retry-diagnosis/spec.md`.

## Risks / Trade-offs

- [Signature written by the agent can vary artificially and restart count] → `TEST_STRATEGY` requires signature = error class + first relevant message without volatile parts; reviewer checks; minimum normalization avoids false groupings.
- [Structural verifier does not prove semantics of XML nor veracity of observed change] → T2 detected by the ancestral relationship between cited paths; `observed_change` requires summary, different normalized effect and new ref, but confirmation of reading/effect and ref remains mandatory in human review.
- [Textual conflict with #31/#32/#33/#35 in shared files] → Last applied (#35 → #31 → #32 → #33 → #34); disjoint sections according to R9; rebase and textual reconciliation before `/opsx-apply`; copies only via `scripts/sync-plugin`.
- [Burocracy in trivial failures] → Compulsory block only with repeated failure; a single attempt does not require registration.
- [`sync-plugin` rewrites all references] → run after final rebase to not reverse sibling changes.
- [Signature B can mask failure A still genuinely active] → Only progress A when B is **in the same obligation** and record unapproved history; gate evaluates last episode of obligation. Final evidence of obligation remains subject to verification #31 and review; difference of text alone does not prove actual execution.
- [Supposed reclassification can be old ref or code citation] → Full diagnosis after environmental failure requires proof of **execution** new, phase/lifecycle and justification of layer exchange; proof content is reviewed by human, helper does not open manifest.

### D8 — Lifecycle correction and focus after two independent PR #41 audits

**Minimum state without new mandatory field/event:** store key (`obligation`, standard signature), sequences `seq` and existing entries. Process in time order by obligation. Each signature exchange creates border of **episode**: the old episode whose last attempt failed torna-se `progressed` (historically, **no `resolved` and not `passed`**); the new is active. Return A after B creates another episode A with zero streak, keeping old attempts visible. For compatibility, groups with only one episode maintain current status/count; groups with recurring key can appear by episode, identified by the first `seq` (or equivalent field), never confused with history approval. Confirmation of progress is not `resolution` synthetic; `resolution.passed` remains valid only for the last attempt `pass` from the active episode. `resolution.blocked` of historical episode does not release current failure and `blocked` active never passes `--final`. Um `pass` later can close an episode; it does not delete a previous invalid attempt or a pending replan.

**Gate by obligation, not by history:** `ready` evaluates the active episode of **each** obligation; `E_UNRESOLVED` Only on active failure. A failed historical episode does not receive `E_UNRESOLVED` because it is progressed, but never changes to `resolved` nor is it omitted from `groups`. The ancient semantics of `E_WEAKENED` still prohibits `passed` old after failure, `blocked` from another episode/group, skip and relaxed assertion. No event of another obligation may terminate the active episode of this obligation.

**Streak and hypothesis:** `E_RETRY_LIMIT` counts failures in the current episode; diagnosis needs to occur between the second episode failure and the next attempt on it. Repeated hypothesis compares attempts and refs of the current episode; historical A hypothesis does not prevent new A after B without real progress — the review still confronts the normalized signature and evidence to detect artificial renaming. One `pass` within the same clean episode strike; subsequent failure restarts the count, but invalids previous approval.

**Focus does not depend on adjacency:** maintain due to an unsolved environmental failure, not the immediate previous attempt class. Do not clean when observing B different, another group or other obligation, `blocker` or unprovoked diagnosis. Clear only by subsequent attempt `pass` **of the same obligation** or by `diagnosis` complete after the environmental failure, connected to your group, changing `class` and quoting in `runtime_proof[]` at least one **reference of execution** new after the failure (not only `path#Lnn` or ref previously seen in the obligation), records phase/lifecycle/consumers and justifies the layer change. New opaque reference meets only structural verification; revision proves that the execution actually demonstrates the new cause. If the diagnosis precedes the last environmental failure, it remains insufficient. New environmental failure after reactive focus. `change_target=application` as active focus → `E_FOCUS`, regardless of B fails before. No new orchestrator state, manifest or mode CLI.

**Change reactivation:** archived directory `archive/2026-11-04-issue-34-retry-hypothesis-log` was moved in full to `changes/issue-34-retry-hypothesis-log` for formal revision of **same** change in PR branch. The spec already exists in `openspec/specs/retry-diagnosis/spec.md`, soon the active delta passes to `MODIFIED Requirements` (complete blocks, including old scenarios), not a new `ADDED` of capacity. The old live spec remains synchronized with the HEAD implemented until the next Apply completes and re-arquivar the same change via CLI official; editing the live spec now asserts behavior not yet delivered. Previous independent approval `467f58f` does not cover this material review.

## Migration Plan

Additive: unblocked handoffs remain valid; no change in metric schema. Rollback = reverse PR.
