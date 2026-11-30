# checkout-write-reservation Specification

## Purpose
Ensure that, among cooperative workflow participants, there is a maximum of one writer per checkout, that external changes are detected before the next mutation and that resumes and cleanings preserve partial work and unknown files, using the local registry defined in the worktree protocol.

## Requirements

### Requirement: Single local registry with serialized access
O helper SHALL only use register `ai-workflow/worktrees.json` in the repository Git common dir, criando-o when absent. All reading-modification-writing MUST occur under unique lock common to all workstrees and save the file atomicly. If exclusivity cannot be established, helper MUST fail without altering registration or granting possession.

#### Scenario: Registry materializado no Git common dir
- **WHEN** the coordinator plans a new auxiliary worktree of a repository without registration
- **THEN** the registry is created in `<git-common-dir>/ai-workflow/worktrees.json`, outside the tree tracked, with repository identity and the `RESERVED` entry of the path planned; pre-existing checkout without entry does not receive direct possession

#### Scenario: Lock unavailable
- **WHEN** another process keeps the lock beyond the waiting time or the lock mechanism does not exist on the platform
- **THEN** the command ends with unavailable lock code and the registry remains byte to byte unchanged

#### Scenario: Registry corrupted
- **WHEN** register exists but is not JSON valid in expected schema
- **THEN** the helper refuses mutations, preserves the file and guides the reconstruction verified.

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


### Requirement: Versioned canonical code state API
The `worktree_registry.py` module SHALL display `FINGERPRINT_VERSION`, `SAFE_ID`, `is_known_generated`, `code_state(checkout, *, exclude_paths=(), include_ignored=())` and `drift_report(baseline, current, *, checkout)`. The status SHALL contain HEAD, digest `sha256:v1:<hex>` and entries by way with XY, content and index; generated are separated. The digest MUST include blobs/modes/stages of the index; incompatible changes MUST be used in a new version. The report MUST compare complete entries.

#### Scenario: Change staged with working tree and XY equal
- **WHEN** the blob or mode of a path in the index is changed but HEAD, XY and current content of the working tree remain equal
- **THEN** the digest changes and the report includes this path

#### Scenario: Exclusions, ignored and generated configuration
- **WHEN** a test report is deleted, an ignored configuration is declared and only a known bytecode appears
- **THEN** the report and bytecode do not change the digest, the declared configuration enters the input by path and its hash affects the digest, and the generated are reported separately

### Requirement: Identity verified before mutation
Before writing, testing with effects, commit or push, the participant SHALL check path, repository, branch, HEAD, digest and owner against the reservation. Divergence MUST prevent the mutation and inform what differed. Every Git inspection of the helper MUST disable optional locks without writing index or refs.

#### Scenario: Different branch or repository
- **WHEN** checkout is in another branch or remote does not match registered identity
- **THEN** verification fails with divergent identity code and no mutation is allowed

#### Scenario: Session that does not own
- **WHEN** a different session from registered owner asks check to write
- **THEN** verification fails with conflict of ownership

#### Scenario: Inspection without an index lock and JSON contract
- **WHEN** `status --json` or `verify --json` inspects the checkout and the owner can run `git add` in parallel
- **THEN** Git calls use `--no-optional-locks` and `GIT_OPTIONAL_LOCKS=0`, and the answer contains stable fields of ownership, code status, drift and path classification

### Requirement: JSON responses consumable by the orchestrator
The helper SHALL keep in `status`, `verify` and `reserve` with `--json`, including errors 3/4/6, keys `ok`, `exit_code`, `error`, `path`, `issue_url`, `branch`, `state`, `owner`, `head`, `digest`, `drift`, `generated_paths`, `unknown_untracked_paths`, `last_verified_at`. The drift report SHALL contain `head_before`, `head_after`, `commits`, `diverged`, `committed_paths`, `changed_paths` and `detected_at`.

#### Scenario: Stable format drift
- **WHEN** `reserve --json` detects drift in a checkout without an owner
- **THEN** returns exit 4 and status fields, null owner and report with changed commits/paths

### Requirement: Detect external changes and distinguish them from owned writes
The helper SHALL compare HEAD/digest with the baseline, including no owner in released entries. `verify` SHALL persist drift or receipt from the owner/baseline. `checkpoint` SHALL require valid receipt, equal owner/identity and no drift detected, recording the new baseline after writing. Drift detected MUST suspend mutations until accepted explicitly with reason/historically. `release` SHALL require equality with the checkpoint, without absorbing difference. Authorship between verify and checkpoint is not feasible.

#### Scenario: Commit externo altera HEAD
- **WHEN** another agent creates commit in the reserved branch after last checkpoint
- **THEN** the next scan fails with drift code, lists the commit range and changed paths, and checkpoint or new checkout remains refused until the owner explicitly reconciles

#### Scenario: Registered own writing
- **WHEN** owner checks, changes file and register checkpoint
- **THEN** the following check passes and does not report external change

#### Scenario: Drift already detected is not its own writing
- **WHEN** `verify` detects baseline difference and the owner tries `checkpoint`
- **THEN** checkpoint is refused until explicitly accepted drift, even if the session declares itself author

#### Scenario: Release after own writing
- **WHEN** the owner writes after `verify` and tries `release` without checkpoint
- **THEN** release fails with drift and does not exchange owner or baseline; after a checkpoint done before detecting drift, release with baseline equal to the current state passes

#### Scenario: Release, external change and reserve of another writer
- **WHEN** one reservation is released in `WAITING`, another agent commits or edits, and new session tries `reserve`
- **THEN** the reserve fails with drift and report without taking possession; only explicit `--accept-external --reason` record the acceptance/historical and allow to take over with new baseline.

#### Scenario: Known generated file is not drift
- **WHEN** only known generated files appear after checkpoint
- **THEN** the verification passes and reports them separately as generated

### Requirement: Explicit ownership transfer between sessions
The helper SHALL transfer the possession of a checkout from one session to another in an atomic way, only when the original session is the current owner and the verified state has no drift. The transfer MUST maintain path, branch, HEAD, partial and historical work of the entry; after it, the previous session MUST lose the written authorization.

#### Scenario: Planning Transfers to Apply
- **WHEN** the planning session transfers to the Apply session the checkout with proposal commit and partial diff
- **THEN** the Apply session successfully checks the same path/branch/HEAD/diff, and the planning session starts to receive ownership conflict

#### Scenario: Transfer by non-owner
- **WHEN** a session without ownership tries to transfer checkout
- **THEN** transfer is refused and registry does not change

### Requirement: Resume and reconstruction without ownership takeover based on age
The helper SHALL rebuild absent/incomplete Git entry in `RECOVERY_REQUIRED`, with `owner=null` meaning unknown possession, without changing files. Baseline observed in this state MUST NOT authorize `reserve`, `verify`, `checkpoint`, `release`, `handoff`, accepted drift or applied cleaning. SHALL expose inventory of worktrees/branch/HEAD/state/diff/paths unknown and digest for review. Age MUST NOT authorize possession.

#### Scenario: Interrupted writer and lost registry
- **WHEN** register disappears after a writer leaves partial diff
- **THEN** the reconstruction records branch, HEAD and real fingerprint, `owner=null` and state `RECOVERY_REQUIRED`, and diff remains intact without granting ownership.

#### Scenario: Registry lost while previous writer continues alive without PID registered
- **WHEN** a writer still acts on checkout, the registry disappears, and another session tries `reconcile` followed by `reserve` (including with `--accept-external --reason`)
- **THEN** checkout is in `RECOVERY_REQUIRED` and the new session receives conflict, without ownership or absorption of diff; the operator must prove the termination outside the helper before resuming

#### Scenario: Incomplete entry is not free checkout
- **WHEN** a registry entry loses required fields and the new session tries to reserve it
- **THEN** `reconcile` preserves recoverable data and blocks it in `RECOVERY_REQUIRED` without silently replacing the owner with an input `WAITING`

### Requirement: Takeover requires verified termination and reviewed inventory
Takeover MUST require the expected previous owner (or `unknown` if lost), a reference to external termination evidence reviewed by the coordinator or operator, and the digest of the reviewed inventory recomputed under lock. An explicitly supplied previous PID that is still alive on the same host MUST block takeover. A missing PID or elapsed time is no substitute for evidence. Keep the operation blocked without reliable evidence. The helper neither authenticates the reference nor prevents non-cooperative external writers.

#### Scenario: Old reserve without evidence or revised inventory
- **WHEN** another session tries to assume an old reserve without previous expected owner, proof of revised termination or current inventory digest
- **THEN** the take is refused regardless of age

#### Scenario: Resumed after finished and revised inventory
- **WHEN** the new session informs the previous expected owner (or `unknown` in the lost registry), reference to external evidence of revised termination, digest of the revised inventory, and there is no previous PID recorded alive in the same host
- **THEN** the helper remakes inventory under lock, grants possession only if the digest still matches, records motive/evidence and baseline in the history and preserves diff; altered inventory prevents the take

#### Scenario: PID explicit still alive
- **WHEN** the reserve registered `--owner-pid` of a worker still alive in the same host and another session presents evidence of termination.
- **THEN** the takeover is refused without deleting work or inferring that the process of the ephemeral CLI is the worker

### Requirement: Separate known generated files from user work
The helper SHALL classify untraceable/ignored as generated (`__pycache__/`, `*.pyc`, `*.pyo`) or unknown and list eligible/refused with reasons. Name and magic header MUST NOT authorize exclusion without verifiable record of cooperative execution; manual bytecode, preexisting or without registration MUST remain.

#### Scenario: Valid Bytecode pre-existing or manually created
- **WHEN** `scripts/__pycache__/user.pyc` already existed before the cooperative command or was created outside `track-generated`, with valid magic header, and the owner selects it for cleaning
- **THEN** the listing indicates absence of provenance and `--apply` refuses to remove it, also preserving unknown files and partial diff

#### Scenario: Pyc name without verifiable origin
- **WHEN** a `*.pyc` file contains arbitrary bytes or unrecognized magic header, or the owner asks `--apply` without exact paths or motive
- **THEN** none of this file is removed, even if it has been classified as generated by the name

### Requirement: Opt-in provenance for bytecode generated during cooperative execution
`track-generated --session -- <command>` SHALL check owner/identity/baseline and receipt `verified_for`, observe bytecode before/after cooperative execution bem-sucedida and only register new candidates with recognized magic header. MUST NOT publish provenance if command, snapshot, checkpoint or checkpoint fails, or if known children still run. Snapshots do not prove absence of non-cooperative external writers.

#### Scenario: Cooperative execution with new bytecode and tracked effects
- **WHEN** the owner checks and executes `track-generated --session -- <command>` with cooperative command bem-sucedido that changes code tracked and creates `scripts/__pycache__/x.pyc`, without pending subprocess
- **THEN** the wrapper observes regular bytecode untraced/not staged on safe paths, without sweeping ignored trees others, checkpoints the effects, registers `x.pyc` under lock and a later check can pass; valid bytecode existing before does not receive registration.

#### Scenario: Command fails or lets child run
- **WHEN** command fails, snapshot fails or there is known child process still active after main command
- **THEN** no candidate of this command receives provenance, no subsequent snapshot occurs with active child, and the effects already present require inspection/checkpoint or reconciliation before new execution

### Requirement: Bounded recording of bytecode provenance
Before publishing candidates, the helper MUST revalidate possession/identity/absence of drift and persist checkpoint and provenance together under lock. Records SHALL be limited to 256 per entry, contain hash/metadata/execution reference and MUST NOT contain arguments or secrets. Owner exchange, recovery and acceptance of drift MUST be invalidated; it MUST NOT reconstitute them by name or header.

#### Scenario: Ability of the exceeded record
- **WHEN** the execution produces more candidates than they fit in the limit of 256 records per checkout.
- **THEN** partial registration is not published and the excess candidates are not cleared.

#### Scenario: Log without command data
- **WHEN** a cooperative command receives sensitive arguments and generates new bytecode
- **THEN** the registry contains only path, complete hash, metadata `lstat` (dev/ino/uid/mode/size/mtime_ns/ctime_ns), session/run and random reference; command, arguments, environment and output are not persisted

### Requirement: Verified cleanup limited to the selected files
`clean-generated --apply` MUST require the owner, the exact paths, a reason, and current `verified_for` evidence. Under lock, it MUST revalidate identity, HEAD and digest, and confirm there is no drift. Only an untracked, unstaged regular file MAY be removed, and only with a record owned by the current session and run, matching hash and metadata, and a recognized magic header. After removal, it SHALL invalidate the record. Without a matching record, the command MUST stay in list-only mode.

#### Scenario: Bytecode generated proven by cooperative execution
- **WHEN** the checkout contains `scripts/__pycache__/x.pyc` new registered by `track-generated`, a new file unknown, bytecode valid manual and change tracked already at checkpoint, and the owner checks, selects only `x.pyc` with motive
- **THEN** only `x.pyc` identical to the record is removed and invalidated record; manual bytecode, unknown file and tracked change remain; only `__pycache__` empty after own removal can be removed

#### Scenario: Drift or invalid check before cleaning
- **WHEN** there was persistent/new drift, receipt of absent/obsolete proof, change of identity or owner before `--apply`
- **THEN** the redeployed check under lock prevents any removal and reports the divergence

#### Scenario: Candidate changes or turns symlink
- **WHEN** the selected file or an ancestor becomes symlink, or content (even with magical header and size kept) or metadata differ from the record before unlinking
- **THEN** the helper refuses the candidate without segui-lo or delete the new content; reopens with no-follow, compares `fstat`/hash to the record immediately before the `unlink`, does not go through unknown directories and does not promise protection against external writer in the final interval

#### Scenario: Cleanup without ownership
- **WHEN** a session without possession asks the applied cleaning
- **THEN** nothing is removed and command fails with ownership conflict

#### Scenario: Bytecode inside unknown directory
- **WHEN** `.venv/lib/__pycache__/x.pyc` is ignored by `.venv/` and there is eligible bytecode selected in `scripts/__pycache__/`
- **THEN** the applied cleaning preserves `.venv/` and removes only the eligible bytecode of `scripts/`

### Requirement: Helpers do not create bytecode that blocks the workflow
The official Python helpers distributed SHALL run without recording bytecode of your modules, including future official helpers, and the repository MUST ignore `__pycache__/` and `*.py[co]`. Known generated file MUST NOT require product decision to follow with update of `main`.

#### Scenario: Run helpers and tests
- **WHEN** the helpers are executed without `PYTHONDONTWRITEBYTECODE` and the wheel test suite
- **THEN** `scripts/` does not receive `__pycache__` by helpers and `git status --porcelain` remains clean

### Requirement: Primary checkout convention and external boundaries
The helper SHALL refuse to reserve the main checkout for writing issue, unless explicit option when the project convention allows, and MUST NOT create, move or remove workstrees. The documentation MUST declare that the control coordinates only cooperative participants: external agents are not prevented, only detected in the next check.

#### Scenario: Reservation of the primary checkout
- **WHEN** one session asks for reservation of the main checkout without explicit option
- **THEN** the reservation is refused with guidance to use the worktree of issue

#### Scenario: Documented limit
- **WHEN** one participant reads the worktrees protocol
- **THEN** finds the coordination limits with agents that do not use the protocol and the detection behavior by verification.

### Requirement: Safe implicit checkout root selection
For commands on an existing checkout, the helper SHALL use explicit `--path` when provided; without it SHALL select the Git root of the worktree containing the current directory. MUST NOT select another checkout or assume that a subdirectory is the root.

#### Scenario: Root and subdirectory of linked worktree
- **WHEN** a session runs `verify --session <id>` at the root or in a subdirectory of its linked worktree
- **THEN** the helper verifies the same canonical root and reserve of this worktree, without consulting the main checkout reservation or other linked worktree.

#### Scenario: Explicit path prevails and accepts spaces
- **WHEN** one session runs `verify --path <checkout com espaços> --session <id>` from another directory
- **THEN** helper exclusively checks the specified checkout and maintains repository validation and owner

#### Scenario: Directory without checkout and without path
- **WHEN** an existing checkout command is invoked outside any Git worktree without `--path`
- **THEN** the operation fails with usage code or identity and indication to inform `--path`, without choosing checkout of another project or granting ownership

#### Scenario: Inherited Git variables redirect implicit discovery
- **WHEN** the cwd is a checkout and the process inherits `GIT_DIR` or `GIT_WORK_TREE` that point to another checkout
- **THEN** the resolution without `--path` neutralizes redirection or proves that the returned root contains the physical cwd; never checks or grants possession of the checkout of others

#### Scenario: Missing destination is not inferred
- **WHEN** `reserve --planned`, `cancel-planned` or `mark-removed` omit the destination path
- **THEN** the operation requires `--path` and the applicable explicit repository parameters without inventing destination from the current directory

### Requirement: Human-readable and compatible JSON reservation summaries
The helper SHALL issue by default a readable native summary of the result, state, owner, HEAD, digest and drift, with cause and next safe action when it fails. `--json` MUST maintain fields, types and previous codes in success and error, with exclusively valid stdout JSON. The summary MUST NOT replace the `verify` gate with `status` or print complete inventory at all `verify`.

#### Scenario: Human verification bem-sucedida
- **WHEN** the owner executes `verify --session <id>` without `--json`
- **THEN** the output presents results, status, owner, HEAD and digest complete, without requiring pipe to filter the inventory.

#### Scenario: Generation receipt and timestamp in human summary
- **WHEN** the owner concludes `track-generated` with receipt and consultation of the human output of `track-generated` or `verify`
- **THEN** the existing fields `execution_ref`, `recorded_paths` when present, and `last_verified_at` are readable without losing the receipt required for audit; `--json` preserves current fields, types and codes

#### Scenario: Conflict, drift and operational failures
- **WHEN** there is other session, drift, lock unavailable, invalid registry or divergent identity
- **THEN** the readable output has cause, distinct code, owner or paths involved when available and a safe action, without masking the failure by later formatting.

#### Scenario: JSON success and error
- **WHEN** automation invokes helper with `--json` in success or conflict
- **THEN** stdout contains only one object JSON parseable with stable fields/types, diagnostic data and original exit code

### Requirement: Operational summaries by command
For `reconcile` the summary SHALL expose `inventory.digest` complete; for `clean-generated` it SHALL expose exact paths, eligibility and reasons of the candidates; for `list` it SHALL expose the reservation entries with path and owner/state.

#### Scenario: Inventory for takeover
- **WHEN** the operator performs `reconcile` without `--json` to review a checkout before `--takeover`
- **THEN** the summary includes the complete `inventory.digest` necessary to the argument `--inventory-digest` and sufficient data to review the inventory, without confundi-lo with the checkout code digest; the takeover check remains conditioned to the external end evidence and the inventory redone under lock

#### Scenario: Cleaning candidates
- **WHEN** operator performs `clean-generated` without `--json` to select files
- **THEN** the abstract lists each exact path with eligibility and reason for refusal, and does not authorize `--apply` without selection, possession, receipt and motive required.

#### Scenario: List of reservations
- **WHEN** the operator performs `list --repository <checkout>` without `--json`
- **THEN** the summary presents each reservation with path, issue, branch, state and owner, including readable empty list, without granting ownership of the property.

### Requirement: Caller identity remains explicit
Commands that require `--session` SHALL obtain the identity of the caller by explicit argument; the helper MUST NOT infer session of the registered owner, even when there is exactly an active reservation. Handoff and takeover MUST maintain their own requirements of identity/evidence.

#### Scenario: Session omitted or otherwise
- **WHEN** someone performs `verify` without session or with session different from the owner
- **THEN** the absence receives error of use and the other session receives conflict, without registering receipt for any of them.

#### Scenario: Handoff after checkpoint
- **WHEN** the owner checks, writes, checkspoints and transfers explicitly to the next session
- **THEN** the old session loses authorization and the new can check out, keeping the same status invariants and drift
