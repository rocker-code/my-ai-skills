# Design

## Context

The implementation session receives the validated proposal, but you can find new scenarios when reading the code.

## Decisions

- The supervisory session instructs the delivery session to load `engineering-judgment` before Apply. The skill guides decisions during implementation and uses the existing handoff for justified evolutions.
- The current installer discovers the skill through the `skills/` directory. The documented catalog and fixtures include the new entry.
