# Spec Delta

## MODIFIED Requirements

### Requirement: Storage accessible across sessions
Records and artifacts SHALL be stored outside the working tree, in `<git-common-dir>/ai-workflow/evidence/<evidence_id>/`, so that any worktree or session of the same clone finds them by `evidence_id`; an absolute path from another environment MUST NOT be the only reference.

#### Scenario: Another worktree checks the proof (T1)
- **WHEN** Apply records the proof in a worktree and the delivery in `develop` or the independent reviewer checks the same `evidence_id` in another worktree of the same clone with identical code
- **THEN** the check returns `verified` without rerunning the test

### Requirement: Precedence of repository gates
Required gates SHALL be typed as `local` or `hosted`. A local gate requires a local record that is `verified` and `passed` at the final HEAD and fingerprint. A hosted gate requires a clean candidate at the exact SHA, confirmation of the run at its source, and a link between the obligation and the required check defined by the effective base branch policy. The public projection and the imported manifest MUST NOT establish that link. A hosted result never satisfies a local gate. An `unaffected` classification does not pass a gate.

#### Scenario: CI old for local gate (AC5)
- **WHEN** there is only one approved hosted result and the obligation is a mandatory `local` gate
- **THEN** the check returns `not_applicable` for this obligation and it remains pending

#### Scenario: CI of the exact candidate for gate hosted
- **WHEN** the obligation is a gate `hosted`, the effective policy of ramo-base binds it to a workflow/check mandatory and API confirms that the job/check of this run passed the SHA of the clean candidate
- **THEN** the check returns `verified` for this obligation

#### Scenario: Run not related in the same SHA
- **WHEN** an imported manifest assigns the obligation to a run bem-sucedido in the correct SHA, but the run workflow/check is not the one mapped by the ramo-base effective policy
- **THEN** the execution may be confirmed, but the obligation remains pending; the manifest does not create or alter the bond of the gate

#### Scenario: Hosted execution confirmed without obligation
- **WHEN** the published hosted execution is confirmed by API but there is no reliable policy/mapping or specific job/check confirmed that it associates with the gate.
- **THEN** the execution is `verified`, but the obligation remains pending

#### Scenario: Hosted result not confirmed
- **WHEN** only metadata of a hosted result are available and its origin/status cannot be checked
- **THEN** the state remains `metadata_only` and the gate `hosted` remains pending

#### Scenario: CI from another SHA to gate hosted
- **WHEN** the obligation is a gate `hosted` and the hosted record has `head` different from the candidate
- **THEN** check returns `stale` and obligation remains pending

#### Scenario: Mandatory Gate after change out of scope
- **WHEN** a mandatory gate was registered and the candidate changes a path outside the relevant paths declared
- **THEN** the obligation continues to require further execution

#### Scenario: Archive and prepare-pr change HEAD after a previous suite
- **WHEN** Archive/sync or PR preparation changes in `develop` are committed after a previous test, even without change of production code
- **THEN** the previous final local gate is `stale`; the delivery on `develop` SHALL perform, register and recheck the final suite in HEAD clean after the last commit, before sending the candidate and open or update the PR; the independent reviewer confirms the same review before approving

#### Scenario: Commit posterior ao gate final
- **WHEN** any commit changes HEAD after the final suite, including PR correction or OpenSpec template/artefact change
- **THEN** the final gate is not reused and SHALL be re-executed and registered in the new HEAD; the `evidence_id` is outside the commit to avoid cycle

### Requirement: Evidence handoff in the workflow
Apply SHALL finish with the `evidence_id` values in the matrix and handoff. The `develop` delivery session and, when required, the independent reviewer SHALL verify each record against the candidate and report its state and result per obligation. Delivery SHALL recover or rerun unverified evidence and confirm the required suite at the clean final HEAD before pushing or opening or updating the PR. Any HEAD change requires the final gate to run again.

#### Scenario: prepare-pr with re-useable proof
- **WHEN** the reuseable handoff tests are `verified` for the candidate and the mandatory end gate was executed and verified in the HEAD
- **THEN** the `develop` delivery reuses these tests without repeating valid rounds and the PR validation section brings a line by obligation in the format `PASS|FAIL|NOT RUN: <obrigação> — evidence:<id> (<estado>)`

#### Scenario: prepare-pr with inaccessible proof
- **WHEN** a handoff record is not found or importable
- **THEN** the delivery and the reviewer report the obligation as not verified and the scope of recovery; lack of mandatory proof prevents approval

#### Scenario: Selective recovery without weakening gates
- **WHEN** the test is `stale/affected`, `incomplete`, `ambiguous`, `not_applicable` or local `metadata_only`
- **THEN** the delivery recovers/imports package when applicable or reexecuts the affected obligation; the final gate after change of the HEAD is always re-executed and hosted confirmed requires verifiable bond to the obligation. The reviewer confers the bond and the result on the candidate, without changing evidence or dispensing gates.
