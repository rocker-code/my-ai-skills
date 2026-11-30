## ADDED Requirements

### Requirement: Proportionate judgment during implementation
The `develop` delivery session SHALL load `engineering-judgment` before the Native Apply and use the approved scope and system evidence to decide which scenarios to handle. Guidance MUST preserve mandatory checks and native flow without creating another routine step or approval.

#### Scenario: Concrete requirement or risk of change
- **WHEN** a scenario is required by the accepted or can break a supported behavior in the affected flow
- **THEN** the agent uses the smallest solution and checks the affected behavior

#### Scenario: Independent improvement
- **WHEN** the agent finds a concrete improvement that the delivery can delay safely
- **THEN** records the opportunity in the existing handoff as the incremental delivery policy and continues the work

#### Scenario: Speculative scenario
- **WHEN** a hypothesis depends on conditions without evidence in the current flow and outside the approved scope.
- **THEN** the agent follows without adding code, test or backlog item for this hypothesis
