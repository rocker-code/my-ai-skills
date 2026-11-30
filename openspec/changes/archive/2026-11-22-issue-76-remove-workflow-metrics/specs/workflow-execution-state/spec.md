## REMOVED Requirements

### Requirement: Execution correlation
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Closure preserves execution identity
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Source and time of observation
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Insufficient signals do not confirm state
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Asynchronous dispatch preserves causality
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Terminated or unknown executions are reconciled
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Work ends at the observed termination time
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Observations belong to the execution instance
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Observations without an execution require an unambiguous window
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Wait classification
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Incomplete evidence does not establish approval
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: A runtime observation does not establish a verification verdict
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Progress tracked separately by issue
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Repeated observations do not create redundant events
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Simple progress summary
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Safe log references
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

### Requirement: Orchestrator reconciliation and continuity
**Reason**: Event collector/metric contract discontinued by #76.
**Migration**: Preserve history; use native sources and existing proofs without operational comments or calculation of duration.

## ADDED Requirements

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
