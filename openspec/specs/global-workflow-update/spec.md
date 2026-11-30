# global-workflow-update Specification

## Purpose

Define how to refresh a skills.sh installation from the workflow repository.

## Requirements

### Requirement: Explicit repository refresh
The same `skills add` command SHALL install or refresh the repository's current skill catalog for the explicitly selected agents, including new skills and changes to bundled resources. The workflow MUST NOT schedule an update or write to project-level OpenSpec configuration during refresh.

#### Scenario: Refresh after the repository changes
- **WHEN** the operator repeats the documented global command after a change to a bundled resource or the addition of a skill
- **THEN** the refreshed installation contains the updated resource and the newly added skill for the selected runtime
