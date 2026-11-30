# cli-issue-authoring Specification

## Purpose
Ensure that natural requests for authorship on the Web and on CLI produce verifiable issues with a shared standard and preserve the implementation cycle.

## Requirements

### Requirement: CLI issue authoring uses the shared standard
Web and CLI SHALL use the skills `create-issue` and `refine-issue` and apply a single authorship pattern to an agent who receives the issue in a new session.

#### Scenario: Natural request for creation in CLI
- **WHEN** user asks to create an issue in CLI
- **THEN** the issue presents context, behavior, scope, decisions, applicable dependencies, observable criteria and scenarios proportional to the risk of the
- **AND** a simple issue can group items and omit sections without applicable content
- **AND** a contract, system design, wireless, approved design or i18n applicable remains explicit

#### Scenario: Natural request for creation on the Web
- **WHEN** the user asks to create the same issue on the web
- **THEN** the agent follows the same behavior pattern, accepted and scenarios used in CLI

#### Scenario: Punctuary refinement
- **WHEN** the user asks for a point review of issue
- **THEN** the agent updates the affected points and preserves decisions and content outside the scope

### Requirement: Compatibility and execution boundary
Authorship SHALL close in the backlog, use GitHub access authorized to publish, verify the change and report gaps in access or evidence.

#### Scenario: Migration of instructions without changing the web
- **WHEN** the distribution is updated and the web project consults the current instructions
- **THEN** there are two authorship entries and the web configuration references these same entries
- **AND** execution requests continue in the existing stream, with Explore and Propose responsible for solution planning

#### Scenario: Unavailable Writing Integration
- **WHEN** the user requests publication and the agent does not have authorized writing access
- **THEN** the agent delivers a draft and informs that the publication did not occur

### Requirement: Portable references
Authors SHALL receive copies of the necessary references when distributed in isolation.

#### Scenario: Repeated sync
- **WHEN** the references are generated twice.
- **THEN** correspond to official sources and the second execution produces no differences
