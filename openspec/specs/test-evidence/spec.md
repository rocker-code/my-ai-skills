# test-evidence Specification

## Purpose
Register, transport and verify evidence of execution of tests linked to the code exactly tested and the matrix requirement→test, so that another session, directory or runtime decide without unnecessary re-execution whether the proof is valid for the current candidate.

## Requirements

### Requirement: Versioned execution record
The helper SHALL produce, for each registered execution, a manifest JSON with `schema` `my-ai-skills.test-evidence/v1`, `evidence_id` unique, repository, HEAD code fingerprint, command (argv), selection/filter, relative directory of execution, runner/environment, start/end in UTC ISO-8601 exit code, counts, artifacts and proven obligations.

#### Scenario: Local command registered
- **WHEN** the implementer registers `python3 -m unittest discover -s tests` with bonds `T1,T2` and selection `tests/`
- **THEN** the manifest contains the required fields, the original exit code of the command, the output log as artifact with SHA-256 and the helper ends with the same exit code of the command

#### Scenario: Report by JUnit
- **WHEN** implementation declares an existing JUnit report
- **THEN** the report is copied as an artifact with checksum and the counts (tests, failures, errors, ignored) are extracted from it with origin `junit`

#### Scenario: Report declared absent
- **WHEN** the execution declares a report that does not exist at the end of
- **THEN** the manifest records the artifact as `missing` and the record cannot be verified as complete proof.

### Requirement: Identity of the tested code
The fingerprint SHALL reuse `code_state`/`drift_report` from #35, including the Git index, with `exclude_paths` for outputs and `include_ignored` for the declared configuration files. It SHALL add an explicit hash of those files. HEAD alone or the working tree contents alone MUST NOT be used to identify a modified checkout.

#### Scenario: Same HEAD with different diff (T2)
- **WHEN** a record was made with the modified file `a.py` and the candidate has the same HEAD with other content in `a.py`
- **THEN** verification returns `stale` citing `a.py` as divergent path

#### Scenario: Working tree sujo detectado
- **WHEN** execution is recorded with uncommitted changes
- **THEN** the manifest marks `dirty: true` and lists the changed paths

#### Scenario: Configuration declared changed
- **WHEN** a configuration file declared and ignored by Git changes after logging
- **THEN** verification returns `stale` citing this file

#### Scenario: Changed index without current content change
- **WHEN** blob or staged mode of a file changes, but HEAD, XY and bytes of working tree remain equal
- **THEN** the verification returns `stale` citing this file without recalculating a second canonical fingerprint

### Requirement: Compatibility of the relevant environment
The local manifest SHALL record observed Python/platform and declared non-secret toolchain/environment identifiers in a canonical digest separated from the code of #35. `verify` SHALL compare all declared identifiers and observable platform; difference invalidates proof, absence prevents approval. No value of environment variable or secret value hash SHALL be captured/published. Self-declared IDs do not attest to the real environment.

#### Scenario: Environmental drift with identical code
- **WHEN** HEAD and diff are equal but Python major/minor, platform/architecture, `--env-id NAME=ID` or `--tool NAME=VERSION` diverges in the verification
- **THEN** the state is `stale` with motive `environment_changed` and obligation `affected`

#### Scenario: Required identifier unavailable
- **WHEN** a record declares `--env-id` or `--tool` and the verification does not provide comparable identifier
- **THEN** the state is `incomplete` with explicit recovery, without inferring compatibility of env or HEAD names.

#### Scenario: Name without comparable profile
- **WHEN** `record` receives `--env-name NAME` without `--env-id NAME=ID`
- **THEN** rejects the record without creating falsely verifiable proof

#### Scenario: Separate compatibility digest
- **WHEN** helper records a local record
- **THEN** `runner.compatibility_digest` is SHA-256 of JSON canonical Python major/minor, platform/architecture and ordered pairs of non-secret IDs; the canonical fingerprint of #35 remains unchanged

#### Scenario: Environment values never recorded
- **WHEN** an execution declares allowed env name and a non-secret profile
- **THEN** manifest/package and comment do not contain the variable value or its hash

### Requirement: Concurrent change during execution
The helper SHALL capture the fingerprint before and after execution, excluding from the comparison the declared reporting/artefact paths and the known generated files; if different, the record MUST be marked `ambiguous` and never verified as proof of the candidate.

#### Scenario: File changed during test
- **WHEN** a tracked file changes while the registered command executes
- **THEN** the manifest records both fingerprints and the check returns `ambiguous`

#### Scenario: Report generated within the tree
- **WHEN** the command saves the JUnit report declared and bytecode within the working tree
- **THEN** the record is not marked `ambiguous` by these files

### Requirement: Identifier emitted before execution
`record` SHALL generate `evidence_id` and emiti-lo (first line in stderr, or line JSON) before executing the command, so that the orchestrator correlates an ongoing execution.

#### Scenario: Long observable execution
- **WHEN** `record` starts a command that hasn't finished yet
- **THEN** the `evidence_id` has already been issued and the local record exists with running status

### Requirement: Link to the requirement and selection
Each record SHALL declare the proven obligations (OpenSpec matrix scenario/requirement IDs) and the selection executed, and optionally the OpenSpec change and relevant paths by obligation, so that the reviewer connects the proof to the requirement.

#### Scenario: Reviewer locates proof of a requirement
- **WHEN** the reviewer consults the records by obligation `T3`
- **THEN** the helper lists the records that declare `T3`, with selection, command, result and check status

#### Scenario: Registration without obligation
- **WHEN** a record is created without any declared obligation
- **THEN** helper rejects the record with explicit error

### Requirement: Storage accessible across sessions
Records and artifacts SHALL be stored outside the working tree, in `<git-common-dir>/ai-workflow/evidence/<evidence_id>/`, so that any worktree or session of the same clone finds them by `evidence_id`; an absolute path from another environment MUST NOT be the only reference.

#### Scenario: Another worktree checks the proof (T1)
- **WHEN** Apply records the proof in a worktree and the delivery in `develop` or the independent reviewer checks the same `evidence_id` in another worktree of the same clone with identical code
- **THEN** the check returns `verified` without rerunning the test

### Requirement: Portable package with integrity checks
The helper SHALL export a registration as a single package (manifest, artifacts and checksums) and import/check this package in another directory or runtime, rejecting content whose checksum diverges or whose path escapes from the package.

#### Scenario: Import into another runtime (T1)
- **WHEN** the exported package is imported into a different clone with the same code
- **THEN** the check returns `verified` and the artifacts become locally accessible

#### Scenario: Modified package (T3)
- **WHEN** a package artifact has divergent checksum of the manifest
- **THEN** the verification returns `incomplete` citing the artifact and the scope of recovery

### Requirement: Metadata publication without sensitive content
The publication SHALL construct a public projection of closed allowlist, not serialize the private manifest, in an idempotent hidden comment by `evidence_id`. SHALL reject invalid values of published fields and omit all other keys, including free/unknown. Logs, reports, environmental values and hashes of secret values MUST NOT be published. In the local manifest, sensitive argv SHALL be masked and environment variables registered only by allowed name.

#### Scenario: Published metadata
- **WHEN** the implementer publishes a record in an issue
- **THEN** there is a single comment with projection `my-ai-skills.test-evidence-public/v1` containing only `schema`, `evidence_id`, `kind`, `repository` owner/repo, `code.head` SHA, `status` and, only for hosted, `hosted.run_id` decimal and URL canonical `https://github.com/<owner>/<repo>/actions/runs/<run_id>` without query/fragment/userinfo; republish updates the same comment

#### Scenario: Secret in command
- **WHEN** argv contains `--token=abc123`
- **THEN** the stored manifest contains the masked value and the published projection does not contain argv

#### Scenario: Free Strings and Extensions on the Manifest
- **WHEN** selection, declared tool, extensions and unknown key contain strings that should not leave runtime
- **THEN** none of them nor `command`, `obligations`, `runner`, `config_paths`, fingerprints/digests, `producer`, `correlation`, `artifacts`, logs or reports appear in the comment, even if the private manifest preserves these fields; fields included malformed prevent publication

### Requirement: Verification states
The verification SHALL return exactly one state per record — `verified`, `metadata_only`, `incomplete`, `stale`, `ambiguous` or `not_applicable` — with result (`passed`/`failed`), concrete motives and scope of recovery, on human output and JSON.

#### Scenario: Complete and corresponding proof
- **WHEN** valid manifest, artifacts present with correct checksum and fingerprint equal to candidate
- **THEN** status is `verified`

#### Scenario: Local metadata without log
- **WHEN** only the projection of a local execution is available and the artifacts are not accessible
- **THEN** the status is `metadata_only` and the proof is not counted as verified

#### Scenario: Launched hosted execution without local artifact
- **WHEN** only hosted projection is available and `verify --from-github` confirms by API reliable repo, run_id terminal result and HEAD equal to SHA clean candidate
- **THEN** the **execution** can be `verified` with `passed`/`failed` derived from API without requiring local log; without confirmation the execution is `metadata_only`

### Requirement: Incomplete or inaccessible evidence remains unverified
Records with missing mandatory fields, unknown exit code, interrupted execution, missing artifact or divergent checksum SHALL result in `incomplete` or `metadata_only` and MUST NOT be presented as approval.

#### Scenario: Log missing (T3)
- **WHEN** log out of the log has been removed
- **THEN** the state is `incomplete` with the missing artifact and the obligation to recover

#### Scenario: Execution aborted
- **WHEN** the registered command is interrupted before finishing
- **THEN** the manifest records the interruption and the state is `incomplete`

### Requirement: Invalidation with a concrete reason and per-obligation scope
When the fingerprint differs, verification SHALL list the changed paths, including index changes. For each obligation, mark it `affected` if a changed path overlaps any declared relevant path or if no relevant paths were declared. Otherwise mark it `unaffected`. Identify the obligations that need a new run. The record remains `stale` even if one obligation is `unaffected`. This classification does not make it `verified` or replace the final gates.

#### Scenario: Amendment affects only one obligation (T4)
- **WHEN** two records declare different relevant paths and the candidate changes only one of them.
- **THEN** only the affected obligation receives `stale/affected` and the other receives `unaffected` with the justification of the paths

#### Scenario: No relevant paths declared
- **WHEN** the record does not declare relevant paths and any path changes
- **THEN** all your obligations are `affected`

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

### Requirement: Explicit retention
Local records SHALL be kept until explicit removal (`prune` by age or by `evidence_id`, with simulation by default) or checkout checkout checkout checkout checkout checkout checkout; helper MUST NOT delete records automatically during registration or verification.

#### Scenario: Simulated Prune
- **WHEN** `prune --older-than 30` runs without confirmation
- **THEN** helper lists what it would remove and does not remove anything

### Requirement: Producer independence
The record SHALL bear any test command by the same concept, without requiring Magento or M2T. The block `producer` is provisional and MUST be null or absent and not validated in this version; unknown fields and `extensions` MUST be preserved in reading and rewriting.

#### Scenario: Non-M2T command
- **WHEN** a project without M2T registers `npm test`
- **THEN** registration and verification work without any production field

#### Scenario: Unknown extension preserved
- **WHEN** a manifest contains `extensions.example_tool` created by another version
- **THEN** the reading accepts the manifest and export preserves it intact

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
