# Spec Delta

## Purpose

Allow explicit global update of the workflow package with integrity, conservation of the previous state and honest diagnosis of legacy facilities.

## ADDED Requirements

### Requirement: Explicit and complete global update
Workflow SHALL update by explicitly requested invocation all managed components of the global agent package supported for a single approved full Git review. You MUST NOT automatically update when signing in, issue or milestone.

#### Scenario: New revision for two projects
- **WHEN** the person requests update of the global OpenCode installation for an approved review that includes new skill and modified helper
- **THEN** skills and references, protocols, templates and scripts begin to match the same revision and are available in two projects without repeating the update in each

#### Scenario: Common task without update request
- **WHEN** the agent starts development task or status query without explicit request to update the package
- **THEN** no package update is started

### Requirement: End-to-end chain of trust
The public update command SHALL authenticate the executable entry by published digest regardless of the download and SHALL obtain the package by the approved full Git revision, linking the manifest to the same revision before activating the package. It MUST NOT execute received entry only from the download channel or silently resolve a changeable reference as approved version.

#### Scenario: Verified input and snapshot
- **WHEN** the entry corresponds to the independent digest and the snapshot corresponds to the approved revision.
- **THEN** the package can be activated and the verified review is reported

#### Scenario: Input tampered or SHA divergent
- **WHEN** the download of the input differs from the digest or the snapshot differs from the approved review.
- **THEN** the execution or activation is refused, respectively, and the previous installation remains functional.

### Requirement: Consistent revisions and recovery
The update SHALL validate the property and integrity of the previous version and the new one before the active version change. It SHALL preserve a previous functional installation in the face of error and MUST NOT delete versions or files of unknown property.

#### Scenario: Failed to prepare or publish
- **WHEN** failure occurs before activation, including after creating new links or changing managed guidance
- **THEN** the previous review remains active and functional and the managerial effects are reversed or marked as pending without claiming success.

#### Scenario: Repeating the same revision
- **WHEN** the requested review is already active and all managed links/files are intact.
- **THEN** the operation informs `already current` and does not duplicate guidelines, links or content

#### Scenario: Previous state was modified or its provenance cannot be verified
- **WHEN** the manifest, the bytes or managed permissions of the previous active installation do not match the verifiable origin
- **THEN** the update blocks before changing the active installation and informs the need for reconciliation

### Requirement: Preservation and diagnosis of previous installations
Update SHALL preserve unmanaged local and global files and customizations. SHALL inventory global skills bequeathed from `skills.sh` in the user's OpenCode Skills directory and diagnose local shadows/copies only in the identified/accessible project, comparing source, baseline and content without assuming ownership by name. MUST NOT declare migrated projects not inspected.

#### Scenario: Legacy global skill of skills.sh with conflicting name
- **WHEN** the OpenCode global directory contains a homonymous skill installed by `skills.sh`, with verifiable or uncertain source/baseline
- **THEN** the workflow compares metadata of origin, reliable baseline and current content, informs conflict and migration path, without overwriting unknown entry, custom or from another source nor declare complete update of integration

#### Scenario: Global Skill Legacy Without Collision
- **WHEN** a global `skills.sh` skill does not collide with the official package
- **THEN** it remains untouched, is distinguished from the managed bonds and is not declared migrated without proof.

#### Scenario: Local custom skill shades the global
- **WHEN** the identified project contains a homonymous local skill modified or of unknown origin.
- **THEN** the local skill remains untouched, the precedence is informed and its migration remains pending

#### Scenario: Legacy copy proven to be identical
- **WHEN** a skill or copy `.ai-workflow/` in the identified project has reliable baseline and is proven identical to the previous official artifact
- **THEN** the workflow reports diagnostics by default and reconciles verified artifacts only after explicit opt-in for that project and those paths, preserving unmanaged local rules and files

#### Scenario: Natural request without local opt-in
- **WHEN** the person asks “update the my-ai-skills” for the global package without authorising project and migration paths
- **THEN** the global package can be updated, but copies and instructions of the current repository are untouched, even if they coincide with the baseline, and their reconciliation is reported as pending

#### Scenario: Opt-in local for delimited paths
- **WHEN** the person separately authorizes to reconcile paths listed in a project identified after reliable inventory and comparison
- **THEN** only these paths proven to belong to the workflow can be changed without modifying unmanaged rules or other projects.

#### Scenario: Copy without baseline or closed project
- **WHEN** an existing copy has no proven property or the consumer design has not been inspected
- **THEN** no local file is replaced/deleted and the report leaves migration explicitly pending

### Requirement: Verifiable update report
The operation SHALL inform agent, scope, previous SHA and SHA really active after the attempt, state of the components (`updated`, `already current`, `partial`, `blocked`) and pending reconciliation, without revealing secrets or confusing updated global package with project migration.

#### Scenario: Update bem-sucedida with local shadow
- **WHEN** the global package is updated but a local skill still shades it
- **THEN** the report shows the new global SHA and the pending local conflict, without declaring full migration

#### Scenario: Collision with legacy global skill
- **WHEN** a global skill `skills.sh` takes a path required by the managed package and there is no secure migration authorized
- **THEN** the report distinguishes effectively active global review, integration conflict and pending steps, without declaring fully usable package

#### Scenario: Failed before activation
- **WHEN** update fails before active package exchange
- **THEN** the report shows SHA previous still active, SHA desired and cause/dependencies, without declaring full update

#### Scenario: Natural request in web environment
- **WHEN** the person asks “update my-ai-skills” without access of the agent to the computer where it is installed
- **THEN** the agent informs the limitation and the CLI reliable procedure without claiming to have updated the machine.
