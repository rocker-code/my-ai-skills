# Spec Delta

## MODIFIED Requirements

### Requirement: Grouping by signature and obligation
The workflow SHALL group attempts by the obligation (requirement/scenario of the matrix) and by the standard signature of the failure. Command, filter, execution order or target name MUST NOT be part of the grouping key. The distinct signature after failure SHALL make the previous signature historical/progressed, not approved; only the last attempt of the obligation is its active obligation.

#### Scenario: Renamed command does not restart countdown
- **WHEN** two attempts of the same obligation fail with the same signature using different commands or filters
- **THEN** both count in the same group as attempts without progress

#### Scenario: Different signature opens new group
- **WHEN** an attempt of the same obligation fails with different signature
- **THEN** the attempt is counted as progress of the previous episode and initiates a new active episode; the old failure remains visible and not approved, but does not block `--final` if the active episode is approved

#### Scenario: Signature A failure, B failure and B pass
- **WHEN** The failure, a different signature B fails and the next attempt of B passes with resolution `passed`
- **THEN** The remains historical/progressed, B is the only active episode approved and `--final` can return `ready=true` without resolution `passed` fictitious to A

#### Scenario: Return to previous signature
- **WHEN** Failure twice, distinct B records progress, and a failure A reappears after B
- **THEN** The start new episode with a failure, without inheriting the sequence of two previous failures; A is again the pending active obligation until it passes or is locked validly

### Requirement: Diagnosis required after two attempts without progress
After two flaws without progress in the continuous episode of the same signature/obligation, the workflow SHALL require diagnosis before any further attempt in this episode, even if it declares `pass`. The diagnosis SHALL register classification, phase/scope/lifecycle/effective consumers, Runtime test or not justified applicability and the next hypothesis.

#### Scenario: Third attempt without a diagnosis
- **WHEN** a group has two attempts equivalent failures and a third attempt is recorded without prior diagnosis.
- **THEN** the verifier reports violation of the limit of attempts

#### Scenario: Third attempt declared successful without a diagnosis
- **WHEN** one group accumulates two failures and the third attempt is marked `pass` without diagnosis recorded between the second and third
- **THEN** the verifier reports the same violation and does not approve the final handoff

#### Scenario: Third attempt after diagnosis
- **WHEN** the complete diagnosis is recorded after the second failure and before the third attempt of the same group.
- **THEN** the limit of attempts is not violated, regardless of whether the third attempt passes or fails

#### Scenario: Override that does not change the read configuration (T1)
- **WHEN** two attempts apply temporary overrides and the validator keeps reading the same value
- **THEN** the recorded diagnosis indicates effective phase/scope of the configuration and the next attempt tests a different hypothesis.

#### Scenario: Progress zeros the sequence, does not delete the history
- **WHEN** two flaws A are followed by attempt B with distinct signature and, later, an attempt A
- **THEN** attempt B does not require diagnosis for A and the first attempt of the new episode A does not violate the limit; the two previous failures continue to be recorded without approval.

### Requirement: A new attempt states new evidence or a new hypothesis
Each new attempt of the episode SHALL declare the change made and unprecedented hypothesis or new substantive evidence. If you repeat hypothesis in the episode, you SHALL register `observed_change` concrete, `observed_effect` different from the previous attempt of this hypothesis after normalizing lowercases/spaces and a new reference in `evidence[]` that supports the change. The verifier SHALL compare effect and refs; the review SHALL confirm the content cited without reading the execution manifest.

#### Scenario: Repeated hypothesis without new evidence
- **WHEN** an attempt repeats the hypothesis of a previous attempt of the same group and does not refer to new evidence.
- **THEN** verifier reports breach

#### Scenario: New ID without change of observation
- **WHEN** a hypothesis is repeated with new reference, but normalized signature and observed effect remain the same as the previous attempt of this hypothesis.
- **THEN** verifier reports breach even with new ID; success or new filename does not replace observed change

#### Scenario: Change observed not summarized or not cited
- **WHEN** a hypothesis is repeated with different observed effect, but without concrete summary of the change or without new reference that supports the change.
- **THEN** verifier reports breach

#### Scenario: Same signature as amended
- **WHEN** the hypothesis and signature of failure are repeated, but the observed effect changes in fact, is summarized and cites new evidence.
- **THEN** the attempt satisfies the rule of substantive evidence even under the same signature, subject to the confirmation of the citation and the other gates of the group.

#### Scenario: Explicit new hypothesis
- **WHEN** an attempt after the diagnosis declares hypothesis distinct from the previous
- **THEN** The attempt is accepted

### Requirement: Targeted correction in the classified layer
While an obligation has an unresolved environment or setup failure, subsequent attempts for it MUST NOT change application code, even after intermediate attempts in another class or with another signature. The restriction ends after a later `pass` for that obligation or after a complete diagnosis that reclassifies the failure using new runtime evidence. A different signature alone does not establish reclassification.

#### Scenario: Service failure before PHPUnit (T4)
- **WHEN** the failure occurs at service startup before the test runner and the next attempt changes application code without reclassification
- **THEN** verifier reports breach of focus

#### Scenario: Correction in the disposable environment
- **WHEN** the same fault classified as environment/setup is followed by an attempt that only alters the disposable environment.
- **THEN** The attempt is accepted

#### Scenario: Intermediate failure does not bypass focus
- **WHEN** environment failure is followed by failure of another signature/class in the same obligation, without proven success or reclassification, and the next attempt changes the application
- **THEN** verifier reports breach of focus

#### Scenario: Later success closes focus
- **WHEN** a later attempt on the same obligation passes after the failure of the environment and a subsequent attempt changes the application
- **THEN** the previous environment failure does not produce `E_FOCUS` (other gates remain applicable)

#### Scenario: Substantial reclassification before changing the application
- **WHEN** after the failure of the environment a complete diagnosis for this failure reclassifies the cause, cites evidence of effective new phase/lifecycle execution and justifies the change of layer before editing the application
- **THEN** the edition may proceed, subject to semantic confirmation of the proof by the reviewer; incomplete diagnosis, old proof or only citation of code does not release the focus of the

### Requirement: Reaching the retry limit does not establish approval
The retry limit SHALL trigger investigation, not approval. An active episode whose latest attempt is `fail` MUST remain unapproved. A prior episode after which progress was made SHALL remain unapproved, but does not, on its own, block readiness of the active obligation. A `blocked` result SHALL reference a valid blocker in the same episode. A skipped check, a weakened assertion, or a `passed` result without a reference to the episode's latest `pass` attempt MUST be rejected.

#### Scenario: Group pending in the final handoff
- **WHEN** the handoff to `prepare-pr` contains active episode whose last attempt failed
- **THEN** the verifier, in the final handoff mode, reports the episode as pending or blocked, never approved for PR

#### Scenario: Lock correctly ranked in the final handoff
- **WHEN** an active episode with last failed attempt has resolution `blocked` referring valid block of this episode
- **THEN** `--final` returns `valid=true`, `ready=false`, `status=blocked`, `blocker_state` corresponding, no violation and exit 1; `prepare-pr` does not proceed

#### Scenario: Locking another group does not solve the failure
- **WHEN** a resolution `blocked` points to blocking another obligation or episode
- **THEN** the resolution is invalid and does not release handoff

#### Scenario: Old approval followed by failure
- **WHEN** `passed` previous trial reference `pass`, but the last attempt of the active episode failed
- **THEN** the resolution is invalid and the episode is not approved

#### Scenario: Historical episode not approved by next signature
- **WHEN** episode A has last attempt `fail` and B is approved after progress of A
- **THEN** A has been historical/progressed, never `resolved` or `passed`, and only active obligation B can satisfy `--final`

#### Scenario: Old lock does not approve or hide active failure
- **WHEN** B failure after A progress or A fail again after B
- **THEN** `--final` remains `ready=false` until the active episode passes; valid lock still not ready

#### Scenario: Weakening Resolution
- **WHEN** a group is marked solved by skipping the test or weakening the assertion
- **THEN** verifier rejects resolution

### Requirement: Structural validity does not establish PR readiness
The verifier SHALL issue `valid` for structure/rules and `ready` for approval of the active episode of each obligation. `groups` SHALL preserve progressed historical episodes without marking them approved. No `--final`, pending active episode, blocked or pending replan SHALL produce `ready=false`, exit 1 and `NOT READY FOR PR`, even with `valid=true`. Only `valid=true && ready=true` SHALL return exit 0; malformed entry returns exit 2.

#### Scenario: Structurally valid lock without approval
- **WHEN** a well-formed block maintains the unapproved obligation in `--final` mode
- **THEN** `valid=true`, `ready=false`, `violations=[]`, preserved status/waiting ratio and exit 1

#### Scenario: Handoff without locks or to-do
- **WHEN** the active episode of each obligation has tried `pass` and resolution `passed`, without violations or pending replan (historical advances may have last attempt `fail`)
- **THEN** `--final` returns `valid=true`, `ready=true` and exit 0
