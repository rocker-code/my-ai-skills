# GitHub issue authoring

Use this standard for `create-issue` and `refine-issue` in Web and CLI agents. GitHub holds the durable record. Use the available authorized connector, CLI or MCP integration for writes. If writing is unavailable, provide a copy-ready draft and report the missing capability.

## Ground the issue in evidence

- Read target project instructions, relevant issues and comments, linked PRs, and the current code, schemas and tests that bear on the change. Check for duplicates, and cite the inspected revision and paths when implementation is relevant. Use remote links only for verified remote revisions. Distinguish verified facts, approved decisions, proposals and unresolved questions. State which evidence you could not inspect.
- Use the project's domain language and existing conventions. Identify reusable behavior, fixtures and components when verified. Resolve routine details from evidence. Ask only about material choices that block agreement or readiness.
- Give an agent starting a fresh session one verifiable outcome, with enough context to understand why it matters. Split only for independently deliverable outcomes, real ownership boundaries or hard dependencies. For new capabilities, use [incremental delivery](INCREMENTAL_DELIVERY.md) to identify a complete first delivery and optional follow-up. Register deferred issues only when authorized by the request or standing project policy. Link them and verify any future milestone assignment. Preserve approved requirements.
- OpenSpec Explore and Propose handle solution planning. Capture approved constraints and meaningful boundaries in the issue. Leave design choices and implementation tasks open where they have yet to be decided.

## Write the smallest issue that is complete

Start with a short, action-oriented title and an opening summary that says what changes, where, why and what it depends on. Describe expected observable behavior, approved rules, scope and explicit non-goals. Include current behavior when it helps explain the change. Link prerequisites and their delivery order when applicable.

Write checkable acceptance criteria and the representative scenarios that prove them. Use `ID | Preparation/action | Expected result | Suggested layer` for the scenario table, in the project's language. Cover the main path and material risks, reuse existing fixtures and choose the lowest effective proving layer. A small change can combine context, scope and behavior in a few lines and use one scenario. Skip empty sections and exhaustive matrices.

### Add detail when the change requires it

- **Integration**. Identify producer and consumer, verified current signature and expected change, representative request and response examples, inputs, outputs, types, nullability, relevant states/errors, authorization and compatibility. Include ordering, pagination and timezone where they affect behavior. Mark proposed shapes as unimplemented and unfrozen. Cross-link producer and consumer issues and record the effective signature and examples after delivery, before final integration. Use the project's contract handoff when available.
- **Backend, integration and architecture**. Use a compact Mermaid diagram of relevant responsibilities, boundaries and data flow. Show access checks and read/write boundaries when they matter. Identify observed components and any proposed changes.
- **Interface**. Read [the visual artifact protocol](VISUAL_ARTIFACTS.md). Include a fenced `text` wireframe with affected views, primary actions and material states, such as loading, empty and error. Label mock values and proposed layouts. Link the approved, accessible and versioned design export and exact views when available. Check access and record which baseline is approved. Ask for visual comparison in the PR when tooling permits and report gaps in verification.
- **User-facing content**. Include i18n using the project's verified locales, catalogs and helpers. Specify who localizes API text and how the consumer maps stable codes to translated states, errors and accessible labels. Show translated labels and messages to users. Keep raw enums, keys and internal errors out of the interface. Define a neutral translated fallback for unknown codes and preserve domain names and data. Specify relevant locale-aware dates, timezones, numbers, currencies and plurals. Include representative acceptance and tests for the affected content.

Before publication, reconcile behavior, contracts, diagrams, wireframes, acceptance and scenarios. Use repository labels, milestone and assignee conventions only when verified and authorized. When recording decisions, distinguish `[QUESTION]`, `[DECISION]`, `[IMPLEMENTATION NOTE]` and `[RESOLVED]`. Record approval only when the user or established policy has actually settled it. Read back any GitHub mutation and report its link and any remaining blocker.
