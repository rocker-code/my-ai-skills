# m2t-worktree-lifecycle Specification

## Purpose
Link the retention and cleaning of M2T test instances to the proven work cycle in a worktree, without confusing code ownership, sandbox execution and test proof.

## Requirements

### Requirement: Sandbox inventory associated with the work
The workflow SHALL register in the existing evidence/handoff the worktree and each M2T selection known to be used by the work, including the scope and token GraphQL when applicable. M2T inventory alone MUST NOT be treated as proof of possession of the workflow.

#### Scenario: First use and resume at the same checkout
- **WHEN** a worker uses for the first time M2T tests in a worktree and another worker takes the same job
- **THEN** the handoff preserves the path, the known selection and the execution identification; the resumption reconciles state and owner without creating competing registry

#### Scenario: GraphQL Selection Not Invented
- **WHEN** there is a GraphQL instance listed by the producer but no proof that it belongs to the delivery
- **THEN** workflow does not include it in automatic cleaning and records uncertainty for reconciliation

### Requirement: Retention while work remains incomplete
The workflow SHALL reuse the public interface M2T without running `reset` or `down` automatically at the end of the test, command, commit, Apply, session, pause or handoff. Failures, interruption, PR open and locks MUST retain their own instances and references for resumption.

#### Scenario: Consecutive executions without change of inputs (T1)
- **WHEN** two test selections run on the same checkout without relevant change
- **THEN** the workflow does not impose teardown or preparation bypass; the M2T decides if it can reuse installation, vendor and baseline

#### Scenario: Planning, Apply and Correction (T2)
- **WHEN** the same worktree passes between planning, Apply and correction of PR
- **THEN** the proven M2T selections remain associated with the work and the new worker verifies the checkout and proof in the current code, without assigning to lock M2T the possession of writing

#### Scenario: Break, crash, failure or PR open (T3)
- **WHEN** execution ends without eligible delivery or its conclusion is not confirmed
- **THEN** instances and checkout reference are retained with motive and next action, without assuming that active or missing container proof worker termination

### Requirement: Current evidence and effective diagnostics
The workflow SHALL distinguish identity/state from the sandbox of verifiable test evidence in the current code. It SHALL consume summary operational output by default and consult private log only when necessary; execution error or capture MUST NOT become approval because it has run ID, count, file or container.

#### Scenario: Changed code after test
- **WHEN** relevant code or selection changes after a test
- **THEN** only affected bonds are revalidated without unsafe skip or automatic teardown

#### Scenario: Private output and log
- **WHEN** `test`/`graphql` returns ID and summary status or `unit`/`exec` returns receipt and log path
- **THEN** the workflow records output/code and relevant evidence, uses `runs show --json` for registered run when necessary and query relevant part of the log in failure, without equating receipt or status to approved proof.

### Requirement: Closeout depends on eligibility and ownership
Only after verified delivery/merge, durable evidence and proven absence of owner, test or dependent process, the workflow SHALL clear instances exclusively belonging to the worktree by public interface M2T before removing the eligible checkout. Doubt or failure MUST maintain checkout and reference for further attempt.

#### Scenario: Other worktree and shared cache (T4)
- **WHEN** the delivery of this worktree is complete and another work still uses M2T
- **THEN** only proven own instances are closed and the vendor cache and other worktree resources remain

#### Scenario: Lock, owner active or down failure (T5)
- **WHEN** there is still process/owner dependent, `down --no-wait` finds lock or any removal fails
- **THEN** checkout is not removed, failure/code and pending scope are recorded and no comprehensive manual cleaning is attempted.

#### Scenario: Eligible delivery without Kaizen
- **WHEN** delivery/merge and durable evidence are verified, no owner/test/dependent process and Kaizen has not been executed
- **THEN** the workflow can perform eligible cleanup with the same ownership and selection checks without waiting Kaizen

### Requirement: Exact selection and cleanup order
The workflow SHALL treat standard integration and each token GraphQL proven as distinct selections; it MUST use the effective public signature with `--worktree` explicit outside of checkout and finish all its own selections before losing the resolution path. It MUST NOT use global `gc`, filter by prefix/age or inference of unknown tokens.

#### Scenario: Integration and multiple GraphQL (T6)
- **WHEN** the worktree has integration instance and two GraphQL selections with known tokens
- **THEN** the closure considers separately integration and each `--scope graphql --sandbox-id <token>`; unproven selection remains, and the checkout is not removed while the safe closure is incomplete

#### Scenario: Worktree removed before resolving selection
- **WHEN** the M2T operation still needs the existing worktree to identify the instance
- **THEN** Git removal awaits the result of cleanup M2T, preserving reference and reason if it is not concluded

### Requirement: Ephemeral resources remain internal to the producer
Integration sandbox retention/GraphQL MUST NOT prevent normal cleaning of disposable resources `unit`/`exec` under its own rules and receipts; shared caches MUST be preserved.

#### Scenario: Unit or exec termination (T7)
- **WHEN** `unit` or `exec` closes and cleans your copy/ephemeral volume
- **THEN** workflow does not prevent internal cleanup or call `down` integration/GraphQL because of this execution; private log and shared cache follow their own contracts

### Requirement: Visible and distributed closeout result
The workflow SHALL register by issue worktree/selection removed or retained, motive and pending action, and distribute the orientation to global sources and official references, without imposing cleanup policy in an external consumer repository as collateral effect.

#### Scenario: Cleanup parcial e handoff
- **WHEN** an own selection is closed and another failure
- **THEN** the abstract differentiates both, preserves checkout/reference and does not announce total closeout.
