# skill-reference-distribution Specification

## Purpose

Sets the distribution of official skill sources and their embedded references without relying on a personal plugin or your catalog in the repository.

## Requirements

### Requirement: Independent bundled references
Each skill SHALL contain the protocols and templates it uses. Shared references MUST remain identical across their consuming skills so that each skill can be installed independently.

#### Scenario: Install a skill independently
- **WHEN** an agent installs a skill with skills.sh
- **THEN** that skill contains the files it references, without a separate generation step

### Requirement: Preserve official distribution
The repository SHALL preserve the official skills, protocols, models, helpers and references required for the normal installation and SHALL NOT distribute the ChatGPT/Codex personal package or its catalogue as an active alternative.

#### Scenario: Consume a skill with shared reference
- **WHEN** an agent installs an official skill that references onboard protocol or model
- **THEN** the referenced content is available within the skill without needing the personal plugin

#### Scenario: Inventing active distribution
- **WHEN** the distribution paths and active instructions of the repository are inspected
- **THEN** no package, manifest, catalog, installation command or active update of the personal plugin

#### Scenario: Maintain Agents and Web Flow
- **WHEN** the personal plugin is removed from the repository
- **THEN** Support for Codex Agent Skills and ChatGPT Web Stream Guidelines and Skills remain available

### Requirement: Consistent maintenance instructions
The active documentation SHALL point to the references bundled with each skill without instructing the installation or updating of the personal plugin and SHALL maintain the equivalent variants PT-BR and EN.

#### Scenario: Follow current instructions
- **WHEN** a maintainer consults the READMEs or update orientation
- **THEN** find the current reference paths and installation command without marketplace/plugin commands
