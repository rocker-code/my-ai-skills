# Proposal

## Why

Today `skills add -g` distributes the skills, but not the protocols, templates and helpers; README still requires clone, copies and instructions per repository. #50 makes the personal installation complete and usable in multiple projects from a single invocation, without mixing global tools with local execution status.

## What Changes

- Introduce public entry of global installation with explicit agent selection, discovery of skills and non-destructive global bootstrap; OpenCode is the main way to prove it.
- Distribute in a review identified all skills, references, protocols, templates, executable scripts and accompanying Python modules; register source, revision and inventory managed for future update (#51).
- Solve references and helpers from the global package at any checkout; in the first authorized use, also make official OpenSpec (`/opsx-*`, Skills and OpenCode commands) integrations available in new or existing projects without recreating settings.
- Link the public input and snapshot downloaded to the unchangeable revision approved with independent hash, verificando-os before running remote code.
- Treat prerequisites, partial failures, repetition and pre-existing customizations without silent loss; preserve local rules and state/evidences per repository.
- After implementation, update instructions and README PT-BR/EN with the actual command and checks. No README will be edited at this planning phase.

## Capabilities

### New Capabilities

- `global-workflow-distribution`: Complete global installation, discovery, integrity and isolation of the workflow package.

### Modified Capabilities

None. Contracts of reserve helpers, evidence and execution remain unchanged; only the mode of distribution and invocation changes.

## Impact

New installer in `scripts/`, skills that reference local paths, installation documentation, distribution tests and agent bootstrap. Runtime dependencies: Git, Python 3.10+ POSIX, `gh`, `jq`, OpenSpec and agent discovery mechanism. #51 consumes inventory; #52 removes personal plugin and separates reference generation, with integration of shared paths only in coordinated implementation.
