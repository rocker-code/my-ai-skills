# Spec Delta

## MODIFIED Requirements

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
