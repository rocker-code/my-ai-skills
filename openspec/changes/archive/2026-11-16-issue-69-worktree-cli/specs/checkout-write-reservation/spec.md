# Spec Delta

## ADDED Requirements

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
