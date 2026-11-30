## MODIFIED Requirements

### Requirement: Exclusive write reservation
The helper SHALL grant active possession of a checkout at the most one session. A reservation MUST register repository, isue, branch, path, base, owner, lifecycle, code and time baseline. Session/run MUST follow its own safe pattern `SAFE_ID` (`^[A-Za-z0-9][A-Za-z0-9._:-]{0,99}$`). Another session MUST receive conflict with the current owner; the same issue MUST NOT have two entries not removed in separate paths.

#### Scenario: Dois writers disputam o mesmo checkout
- **WHEN** two cooperative sessions perform the same checkout reservation at the same time
- **THEN** exactly one gets possession and the other gets conflict code with the winning owner, without simultaneous possession

#### Scenario: Fields of registered owner
- **WHEN** one session book a checkout with run, step and `--owner-pid` optional
- **THEN** owner registers session, run, step, host and only PID explicitly provided; branch, absolute path, base, issue and baseline stay in registry

#### Scenario: Idempotent reserve of the owner himself
- **WHEN** the session that already owns repeats the reservation without external change
- **THEN** reserve is confirmed without creating second entry

#### Scenario: Reserve planned before creation
- **WHEN** the coordinator reserves a still nonexistent path with `--planned --repository <checkout existente>` before `git worktree add`
- **THEN** identity and lock come from existing checkout, the planned path gets `RESERVED` state without baseline and without Git calls on it, and only the same session/run can activate it after branch creation/verification; absence of `--repository` is usage error

#### Scenario: Git worktree add failure without creating destination
- **WHEN** the owner of the reservation `RESERVED` informs `cancel-planned --session --run --repository <checkout existente> --reason <motivo>` and the destination does not exist or appears in `git worktree list --porcelain`
- **THEN** under lock the input passes to `REMOVED` with motive in history, without accessing Git in destination or deleting files

#### Scenario: Cancellation of partial breeding or other owner
- **WHEN** the destination exists, figure in Git inventory, the input has already been activated or session/run do not match the owner `RESERVED`
- **THEN** `cancel-planned` refuses operation without removing worktree, directory or input; partial creation requires manual inspection

#### Scenario: Identifiers incompatible or duplicated
- **WHEN** session/run does not follow the safe pattern or other unremoved input already uses the same issue in another path
- **THEN** the first reservation fails by invalid use, or the second by conflict with indication of the existing path, without granting ownership

