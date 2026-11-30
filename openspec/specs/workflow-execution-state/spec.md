# workflow-execution-state Specification

## Purpose
Maintaining the state of execution and resumption verifiable by native sources and existing evidence, preserving correlation, possession and unknown results without collector, metrics or operational comments.

## Requirements

### Requirement: State confirmed by existing sources
Accompaniment SHALL use supported runtime, Git/GitHub/OpenSpec, possession of checkout and existing test evidence to distinguish ongoing, completed, failed, interrupted and unknown execution. Agent prose, connected container or no event MUST NOT confirm success. The flow MUST NOT create collector, bank or substitute comment log.

#### Scenario: Worker without confirmed termination
- **WHEN** a retake finds worker without callback, supported query or sufficient proof of termination
- **THEN** the result remains unknown and the dependent action is blocked without losing the job.

### Requirement: Correlation and continuity without telemetry
Resumption SHALL correlate repository, issue, checkout, worker/execution when available and effective SHA in existing sources. Result of another execution or old HEAD MUST NOT approve the current execution. The flow SHALL preserve an active issue by queue and a writer by checkout, without requiring user command at each step.

#### Scenario: Late result and busy checkout
- **WHEN** comes result of previous worker or other session has checkout
- **THEN** the current execution is not approved and the writing is blocked until verifiable reconciliation

### Requirement: Current progress without analytics
Progress queries SHALL present delivery, confirmed activity, blockages and next step of each issue for current evidence. Unavailable data MUST remain unavailable. The flow MUST NOT calculate step times, waits, rework, percentiles or costs, nor read legacy comments as an active source.

#### Scenario: Milestone without metric records
- **WHEN** the person consults a milestone containing issues with PR, CI and known dependencies
- **THEN** the abstract displays current and next step states without columns or time sections and metric coverage.

### Requirement: Test evidence independent of observation
End of process and presence of report SHALL remain facts of runtime, without replacing verification of content, identity and result required by the test policy. Absence of completion or required report MUST NOT result in approval; preserve workflow-evidence and confirmation of CI in effective SHA.

#### Scenario: Conclusion without report required
- **WHEN** a test ends but your mandatory report is missing, or belongs to another HEAD
- **THEN** the proof is incomplete and the delivery is not approved by this signal.
