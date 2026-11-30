# Spec Delta

## Purpose

Ensures that the workflow monitoring only reports the confirmed execution status in runtime, correlate each step/worker with the observed execution and maintain progress, waits and unknown results separated by issue.

## ADDED Requirements

### Requirement: Execution correlation
The registration of events SHALL allow the association of run, issue, step and worker with a typed execution identifier (`worker`, `process`, `job`, `test_run`, `ci_run`) in dispatch, observation and step ending events. The identifier MUST be a safe identifier without spaces or query characters.

#### Scenario: Observation linked to the stage and to the worker
- **WHEN** the orchestrator records an observation with step `tests`, worker `worker-1`, type `test_run` and identifier `junit-42`
- **THEN** the record of the issue contains this correlation and the report shows it next to the stage and the worker

#### Scenario: Unsecured identifier is refused
- **WHEN** an event informs execution identifier with space, `?`, `=` or `&`
- **THEN** the command fails with validation error and the record is not changed

### Requirement: Closure preserves execution identity
An opening with typed execution SHALL be closed only by `stage-end` with the same pair `(kind, id)` and the same step/worker pair. An end without execution SHALL be closed only without execution, preserving the legacy pairing. Typed executions of the same pair MUST have distinct IDs throughout the run, including after closing. Disparate termination and opening that reuses a ID MUST fail without changing the record.

#### Scenario: Termination of another rejected execution
- **WHEN** the step/worker opens execution A and receives `stage-end` with execution B or without identifier
- **THEN** command fails without changing log or closing A

#### Scenario: ID of execution is not reused
- **WHEN** the same step/worker pair tries to start another execution with the same `(kind, id)` in the same run
- **THEN** command refuses new opening without changing record

### Requirement: Source and time of observation
Every observation SHALL record status (`running`, `completed`, `failed`, `interrupted`, `unknown`, source, observed time and recording time. An informed time MUST be ISO-8601 with spindle (`Z` or offset), standardised to UTC, not later than the recording time and not earlier than the start of the run; otherwise the command MUST fail.

#### Scenario: Schedule informed by callback
- **WHEN** an end callback informs conclusion to 10:20 and the orchestrator records to 10:25 with this time
- **THEN** the observation keeps 10:20 as observed time and 10:25 as recording time, and the metrics use 10:20

#### Scenario: Future or previous runtime
- **WHEN** the time reported is future or before the start of the run
- **THEN** command fails without changing log

#### Scenario: Termination prior to dispatch
- **WHEN** the observation or termination informed for a worker precedes the corresponding order
- **THEN** command fails without changing log

### Requirement: Insufficient signals do not confirm state
Sources SHALL be classified as confirmatory (a runtime termination event, a supported runtime query, a CI API, a process exit code, or a test report) or insufficient (agent prose or a running container). An insufficient source MUST NOT by itself mark a stage as active or complete in verified state.

#### Scenario: Agent Prose claims the suite rotates
- **WHEN** the only observation after the start of the step is `running` with prose agent source or container connected
- **THEN** the state of the stage is not confirmed and the abstract shows the signal as insufficient.

### Requirement: Asynchronous dispatch preserves causality
An asynchronous order SHALL open the worker's stage at the time of dispatch and MUST NOT be treated as a conclusion. The duration of the worker's stage SHALL go from the dispatch to the confirmed termination of the worker himself, regardless of the immediate return of the dispatch call.

#### Scenario: Worker returns immediately and concludes later
- **WHEN** the worker is dispatched to 10:00, the call returns to 10:00:02 and the callback of termination confirms conclusion to 10:30
- **THEN** the worker stage records 30 minutes of work, the dispatch and the completion are linked to the same execution identifier, and no duration of 2 seconds is reported as work of the worker.

### Requirement: Terminated or unknown executions are reconciled
When a confirmatory observation correlated to a stage incarnation indicates `completed`, `failed`, `interrupted` or `unknown`, a stage still open SHALL appear as a pending of reconciliation, never as active. A later observation `running` of the same incarnation MUST NOT reactivate it without a new opening. Steps without correlated observation SHALL maintain the legged measurement until closing or reporting, marked as unobserved.

#### Scenario: Case disappears without report
- **WHEN** an open step receives confirmatory observation `unknown` or `interrupted` at 10:10 and the report is generated at 11:00
- **THEN** the registered work of the stage ends at 10:10, the state verified is unknown/interrupted and the summary indicates pending reconciliation.

#### Scenario: Case closed before further notice
- **WHEN** the most recent confirmatory observation is `completed` but the step has not yet been completed.
- **THEN** the verified state is not `working` and the displayed lock is pending reconciliation

### Requirement: Work ends at the observed termination time
The open or closed interval work SHALL end in the first correlated confirmatory terminal observation, or rather if the step closes first. Its effective end SHALL be the smallest between terminal observation, `stage-end` (if closed) and report time (if open). The overlap of waits used to discount work SHALL respect this end. `elapsed_seconds` of closed step SHALL continue to measure the wall time until the administrative closure.

#### Scenario: Late closing after terminal callback
- **WHEN** the step begins at 10:00, receives confirmatory callback `completed` at 10:30 and `stage-end` is registered at 10:40
- **THEN** the work of the stage is 30 minutes, including after its closure; `elapsed_seconds` can show 40 minutes of wall, and a wait after 10:30 does not reduce the already closed work

### Requirement: Observations belong to the execution instance
Each step/worker opening SHALL be a distinct incarnation. Typed observation SHALL confirm only the incarnation of the same step, worker, type and ID; absence of ID MUST NOT act as a joker for tipped opening. Late callback of another execution MUST NOT change state, duration, incomplete evidence, `last_confirmed`, `verified_at` or next step of the current incarnation, even if it arrives after its beginning; MAY update only the identifiable anterior incarnation.

#### Scenario: A Callback arrives after opening B in the same pair
- **WHEN** A and B use the same step/worker with different IDs, A opens to 10:00 and closes to 10:40, B starts to 10:45 and a callback of A observed to 10:30 is recorded to 10:50
- **THEN** the observation is attributed only to A; B keeps its state without observation, its duration, next step and last confirmation fields without data from A.

#### Scenario: Observation without ID does not confirm typed execution
- **WHEN** B is open with ID typed and an observation arrives without ID or with ID not corresponding to the execution of B
- **THEN** B remains unconfirmed, even if the step and the worker coincide

### Requirement: Observations without an execution require an unambiguous window
An observation without an execution ID SHALL confirm only an opening without an execution ID for the same stage and worker. Its observed time must fall between that opening and its closure, before the next opening of the same pair. If there is no unambiguous match, the observation SHALL remain historical and leave the state and duration of every execution instance intact. Legacy records without observations SHALL retain the previous pairing and metrics.

#### Scenario: Effective time does not identify a single opening without ID
- **WHEN** an observation without an execution ID falls outside every opening window without an execution ID, or falls in an ambiguous window
- **THEN** no incarnation receives confirmation, and the event remains in history

### Requirement: Wait classification
The record SHALL accept the waiting reasons `owner_input`, `dependency`, `ci`, `tests`, `review`, `environment`, `runtime_capacity`, `external` and `other`. Time waiting MUST be excluded from the work of the stage and added to the corresponding reason; when the waiting step returns to the previous observed state, or remains unconfirmed when there is no confirmatory observation.

#### Scenario: User responds decision after waiting
- **WHEN** a phase with confirmed execution in progress goes on hold `owner_input` at 10:00, the wait ends at 10:40 and the step ends at 11:00, having started at 09:50
- **THEN** the waiting `owner_input` sums up 40 minutes, the recorded work adds 30 minutes and, between 10:40 and 11:00, the state verified is work

#### Scenario: CI In progress
- **WHEN** there is `ci` wait open
- **THEN** the verified state is expected by CI and the displayed lock is `ci`

#### Scenario: Unavailable Environment
- **WHEN** there is `environment` wait open
- **THEN** the state verified is expected by environment, distinct from waiting for tests, decision and unknown.

### Requirement: Incomplete evidence does not establish approval
A test execution without confirmed termination, or with confirmed termination but missing or unknown report, SHALL be displayed as incomplete evidence. The closure of the step as completed MUST NOT hide this marking.

#### Scenario: No JUnit
- **WHEN** the observation of an execution `test_run` confirms termination with missing report and the step is closed as completed.
- **THEN** the summary lists the execution as incomplete evidence and the last confirmed proof does not present it as approval.

### Requirement: A runtime observation does not establish a verification verdict
Observed state and presence of report SHALL be treated only as Runtime facts. The summary MUST NOT label a test execution as verified or approved on the basis of `--report present` or mere reference `evidence:<id>`; it SHALL display the linked or "not verified" reference. The verdict on the proof belongs to the verification of the evidence record.

#### Scenario: Present report without linked evidence
- **WHEN** an execution `test_run` has ended confirmed with present report and no reference `evidence:` linked
- **THEN** the summary shows the execution as "not verified", without approval label

#### Scenario: Observation linked to recorded evidence
- **WHEN** an observation informs `--evidence evidence:ev-20261104T031855Z-8da5fbe0`
- **THEN** the observation is accepted and the last confirmed observation shows this reference without stating that the proof was verified.

### Requirement: Progress tracked separately by issue
Each issue SHALL maintain its own cycle, steps and metrics, even when several deliveries take place in the same session or run. The registration MUST refuse to open step, dispatch or wait in an already completed record, requiring a record of the correct issue.

#### Scenario: Issue The Mergeada, conversation continues on issue B
- **WHEN** the run of issue A is completed and the work continues on issue B with the same run ID
- **THEN** the cycles and metrics of A and B are independent in the report and an attempt to open step in the finalized record of A failure.

### Requirement: Repeated observations do not create redundant events
An observation identical to the latest of the same execution (even state, source, result, report, log reference, evidence and next step) SHALL only update the last confirmation time, without adding a new event. New proof information MUST be registered, never deduplicated as identical.

#### Scenario: Runtime provides end callback
- **WHEN** the end callback is recorded and the same observation is repeated next.
- **THEN** the record contains a single end observation for the execution, with time of last confirmation updated, and the metrics derive from callback.

#### Scenario: New evidence for the same state
- **WHEN** a later observation keeps state and source, but adds `evidence:<id>`
- **THEN** the new reference is recorded and appears in the last confirmed observation.

### Requirement: Simple progress summary
The report SHALL present, by issue, current stage, state verified, last confirmed proof (state, source, reference), block, next informed step and time of the last confirmatory check. Fields without data MUST appear as unavailable, never estimated.

#### Scenario: Summary with proof and next step
- **WHEN** the issue has confirmatory observation with log reference and a next informed step.
- **THEN** the Markdown and JSON summary displays these values and the check time

#### Scenario: No observation
- **WHEN** the issue has no observations
- **THEN** the abstract shows state without observation and proof and verification unavailable, without changing the legacy metrics.

#### Scenario: Previous record to runtime observation
- **WHEN** the report reads a `schema_version: 1` record created before this change
- **THEN** durations, waits, rework, evidence and existing cycle remain readable with the same values, and only the new state verified appears as without observation

### Requirement: Safe log references
`--log-ref` SHALL accept URL HTTPS from host `github.com`, SHA from commit or typed reference `<esquema>:<identificador-seguro>`. URLs MUST refuse userinfo, port, query, fragment, percentage escapes and unsafe path; typed references MUST refuse `http`, `https`, `file`, `@`, `//`, space and `?`, `=`, `&`, `#`. The validation of `--evidence` MUST remain independent of this rule.

#### Scenario: Typed reference accepted
- **WHEN** an observation informs `--log-ref runtime:task-7f3a`
- **THEN** the reference is registered and displayed in the report

#### Scenario: Reference with query or refused space
- **WHEN** the reference contains `?token=` or space
- **THEN** command fails without changing log

#### Scenario: Inline or http credentials refused
- **WHEN** the reference is `https://user:pass@example.com/x` or `http://evil.example/x`
- **THEN** command fails without changing log

#### Scenario: URL GitHub with credentials in query or userinfo refused
- **WHEN** `--log-ref` receives `https://github.com/o/r?token=secret`, `https://github.com/o/r#fragment` or `https://github.com/user:pass@evil.example/x`
- **THEN** command fails without changing log

### Requirement: Orchestrator reconciliation and continuity
The orchestrator SHALL reconcile the state with runtime and evidence before announcing activity or conclusion, including after interruption, compaction or resumption, preserving unknown results. He MUST prefer end notifications of runtime to no purpose polling, follow the steps without requiring user command by step and only broaden scope when authorized.

#### Scenario: Resume after compression
- **WHEN** the orchestrator resumes an issue with open stage whose execution has not been observed
- **THEN** it consults the supported source or records unknown state before reporting progress, and continues the next step without asking the user for new command
