# skill-reference-distribution Specification

## Purpose

Sets the distribution of official skill sources and their embedded references without relying on a personal plugin or your catalog in the repository.

## Requirements

### Requirement: Independent bundled references
The maintenance of the skills SHALL generate the necessary shared references within the respective skills without requiring directory, manifest or personal plugin catalog.

#### Scenario: Generate references without plugin scaffold
- **WHEN** maintenance is performed in checkout with official fonts, but no directory or plugin manifest
- **THEN** the declared references of skills are generated with the content corresponding to their sources and the operation ends successfully.

#### Scenario: Repeat generation
- **WHEN** maintenance is performed twice without changes in the sources.
- **THEN** the second execution preserves the same bytes and produces no differences in checkout.

#### Scenario: Compulsory source unavailable
- **WHEN** a source required for a reference is missing
- **THEN** maintenance informs error and does not declare full generation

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
The active documentation SHALL explain the independent generation of references without instructing the installation or updating of the personal plugin and SHALL maintain the equivalent variants PT-BR and EN.

#### Scenario: Follow current instructions
- **WHEN** a maintainer consults the READMEs or update orientation
- **THEN** find the current procedure for references and official installation without marketplace/plugin commands
