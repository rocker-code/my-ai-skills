# Spec Delta

## ADDED Requirements

### Requirement: Independent selection of OpenCode and Codex
The installer SHALL support `opencode`, `codex` or both by explicit repeatable selection. It SHALL require only the runtime of each agent effectively selected and common dependencies. It MUST NOT choose agents by mere presence in PATH or modify an unselected integration.

#### Scenario: Installation only Codex
- **WHEN** an initial installation selects only Codex with available dependencies and without OpenCode in PATH
- **THEN** installation and verification complete without invoking OpenCode or creating its configuration

#### Scenario: OpenCode only installation
- **WHEN** an initial installation selects only OpenCode V2 and Codex is not in PATH
- **THEN** the existing flow remains available without invoking Codex or creating Codex orientation

#### Scenario: Both selected
- **WHEN** the person selects the two agents
- **THEN** each runtime is verified, the two discover the same canonical review and the report lists both

#### Scenario: Missing or invalid initial selection
- **WHEN** no verifiable installation and no agent is selected, or there is unsupported identifier
- **THEN** public entry fails with supported selection and without publication or silent choice

### Requirement: Native discovery from one canonical source
The integrations SHALL expose the same skills/protocols of a single snapshot validated by the documented native paths. The installed selection SHALL be distinguishable from the unchanging inventory of the package. it MUST NOT maintain a second implementation of the workflow or restore the personal plugin.

#### Scenario: Two repositories and worktree
- **WHEN** Selected Codex or OpenCode is started in two projects and in a worktree with spaces on the way
- **THEN** global skills solve for the same active snapshot without copying the workflow for each project

#### Scenario: Effective Codex Configuration
- **WHEN** there is CODEX_HOME custom, user configuration or guidance with superior precedence
- **THEN** the integration uses the effective documented paths, preserves config, credentials and restrictions and informs shadowed orientation without claiming proven loading.

#### Scenario: Homonymous Skill or education without ownership
- **WHEN** any integration destination contains an unknown file or link, customized content, or a block whose provenance cannot be verified
- **THEN** the installation preserves this content and blocks unsafe publication without taking ownership by the name of

### Requirement: Five official skills in the selected runtime
Integration SHALL prove discovery and native invocation of Explore, Propose, Apply, Verify and Archive in new session of the selected agent. Verify SHALL be officially enabled when supported and used by default after Apply. It MUST preserve existing tools/configurations and bootstrap authorization; direct reading of file or stub response MUST NOT be valid as native proof.

#### Scenario: Codex with new design and existing multitool design
- **WHEN** the first authorized use prepares the official integration for Codex in new disposable design or with other tools
- **THEN** five official skills are discovered/invoked in the new Codex, maintaining tool union, config/specs/changes and customizations

#### Scenario: Verify supported still missing
- **WHEN** the official profile supports Verify but has not yet generated its skill
- **THEN** the flow preserves existing choices by officially enabling it and proves its invocation, without substitute checker

#### Scenario: Credential or capacity absent in smoking
- **WHEN** native execution cannot authenticate, discover or invoke a required skill
- **THEN** the proof is explicitly not executed or blocked with cause and action; existence of file, help and success of the units do not approve the smoke

#### Scenario: OpenCode remains proven
- **WHEN** OpenCode smoke runs after zoom
- **THEN** Verify also proves, in addition to the four previous skills, without manufacturing legacy commands or requiring Codex
