# Spec Delta

## MODIFIED Requirements

### Requirement: Reaching the retry limit does not establish approval
The retry limit SHALL trigger investigation, not approval. An active episode whose latest attempt is `fail` MUST remain unapproved. A prior episode after which progress was made SHALL remain unapproved, but does not, on its own, block readiness of the active obligation. A `blocked` result SHALL reference a valid blocker in the same episode. A skipped check, a weakened assertion, or a `passed` result without a reference to the episode's latest `pass` attempt MUST be rejected.

#### Scenario: Group pending in the final handoff
- **WHEN** the existing validation used by the `develop` delivery contains active episode whose last attempt failed
- **THEN** the verifier, in the final handoff mode, reports the episode as pending or blocked; the delivery at `develop` MUST stop the preparation of PR

#### Scenario: Lock correctly ranked in the final handoff
- **WHEN** an active episode with last failed attempt has resolution `blocked` referring valid block of this episode
- **THEN** `--final` returns `valid=true`, `ready=false`, `status=blocked`, `blocker_state` corresponding, no violation and exit 1; the delivery in `develop` does not proceed in the preparation of PR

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

#### Scenario: Verification of attempts before preparing PR
- **WHEN** there was repeated failure and delivery in `develop` reconciles the candidate to prepare the PR
- **THEN** reuses the only record of attempts linked to the bonds of the matrix and requires `valid=true`, `ready=true` and exit 0 of `attempt-log check --final`; invalid or not ready result prevents preparing the PR
- **AND** the independent reviewer, when required, confers attempts, result and evidence referenced without converting structural validity, blocking or replanning pending in approval.
