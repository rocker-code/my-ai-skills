# Proposal

## Why

Web creation follows the detailed protocol, but the creation entry prohibits CLI and refine-issue does not require this pattern. Magento #451 (CLI) and #445 (Web) issues exemplify the difference in structure and evidence.

## What Changes

- Create entry create-issue for natural orders in CLI.
- Forward refinement in CLI to the same pattern of authorship already used by the Web.
- Distribute existing references with both skills and check synchronization.
- Preserve fully web skills/protocols and the OpenSpec implementation cycle.

## Capabilities

### New Capabilities

- `cli-issue-authoring`: creation and refinement of issues by CLI with the Web quality standard.

### Modified Capabilities

Nenhuma.

## Impact

Skills create-issue/refine-issue, reference generator and distribution test. Global installer already discovers all skills dynamically, so it does not require change and republish of the fixed installer. It does not modify existing issues or the local installation of the user.
