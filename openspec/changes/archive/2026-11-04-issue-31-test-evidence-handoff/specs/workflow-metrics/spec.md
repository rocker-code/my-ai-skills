# Spec Delta — workflow-metrics

## Purpose

Keep structured record of workflow executions by issue (hidden comment on GitHub) and its reading by reports, preserving compatibility with previous records.

## ADDED Requirements

### Requirement: Evidence references in the run record
`workflow-event --evidence` SHALL accept URL from GitHub, SHA commit or reference `evidence:<evidence_id>` and MUST reject other values; the run record remains with `schema_version: 1` and `evidence` as string list.

#### Scenario: Accepted evidence reference
- **WHEN** an event is registered with `--evidence evidence:ev-20261104T030000Z-1a2b3c4d`
- **THEN** the reference is recorded in the event and in `record.evidence` as string

#### Scenario: Invalid value rejected
- **WHEN** an event is registered with `--evidence /tmp/run.log`
- **THEN** command fails without changing comment

### Requirement: Backward-compatible reading of earlier records
Parser and reports SHALL read records `schema_version: 1` recorded before this change, with `evidence` containing only URLs/SHAs or absent, producing the same summaries as before.

#### Scenario: Old record (T5)
- **WHEN** `workflow-report` reads a previous run comment without references `evidence:`
- **THEN** the report is generated with the same metrics and evidence as before.

#### Scenario: Mixed record
- **WHEN** a record contains URLs, SHAS and references `evidence:`
- **THEN** report lists all references without error
