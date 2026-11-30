# Proposal

## Why

The legacy infrastructure measures the workflow itself and records operational comments, contrary to the simplification approved in the #75. Its removal must preserve verifiable facts of execution, testing tests and possession of the checkout without creating another collector.

## What Changes

- **BREAKING:** remove workflow-event, workflow-report and its modules, unique tests and distribution inputs; old comments become historical.
- Update installation, smoking tests and documentation without weakening integrity, upgrade or customizations.
- Withdraw active contracts from metrics/events; maintain reliable status by native runtime, Git/GitHub/OpenSpec, workflow-evidence and worktree-reservation already existing.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `workflow-metrics`: Retire all removed capacity requirements.
- `workflow-execution-state`: replace collector contracts with minimum correlation and reconciliation requirements from existing native sources without new storage.
- `checkout-write-reservation`: refer to the SAFE_ID pattern itself instead of the removed command, preserving its semantics.

## Impact

Scripts of metrics/events and their tests; helper requirements in the installer; fixtures and installation smoke; active specs and references. The sequential cycle, revision/merge, runtime, test evidence and registry remain existing. Do not change applications, M2T or archived history; Codex support belongs to #77 and wide cleaning to #78.
