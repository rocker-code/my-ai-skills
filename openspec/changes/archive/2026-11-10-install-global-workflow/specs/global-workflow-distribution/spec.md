# Spec Delta

## Purpose

Allow one person to install and use the full workflow in multiple repositories, keeping shared tools and run data isolated in each project.

## ADDED Requirements

### Requirement: Global installation in one invocation
The installer SHALL accept one or more supported agents explicitly chosen and SHALL install all the parts necessary for the workflow within the user's scope in a single invocation, without requiring clone, copy or activation in each repository.

#### Scenario: OpenCode installation in supported environment
- **WHEN** the person invokes the public command by selecting OpenCode in environment with prerequisites available
- **THEN** Skills, references, protocols, templates and helpers are globally accessible and the installer informs the installed revision and how to verify it

#### Scenario: No agent chosen or unsupported agent
- **WHEN** invocation does not select agent or choose an agent without proven integration
- **THEN** installer fails with display of supported agents and does not silently configure other agents

### Requirement: Immutable source authenticated before execution
The installer SHALL obtain the public entry by previously approved immutable Git review and check its digest against reliable download independent reference before executing the input. SHALL link the snapshot and manifest to the same approved revision and MUST NOT rely on hash received only from the same channel of the artifact.

#### Scenario: Script and snapshot match the approved revision
- **WHEN** the downloaded script corresponds to the independently published digest and snapshot corresponds to the approved commit
- **THEN** the installation can proceed and register the review effectively verified

#### Scenario: Divergence of origin, hash or revision
- **WHEN** the script or snapshot differs from the expected digest/review, including redirection to another revision
- **THEN** the execution is refused before running the divergent script or publishing the package, and the previous installation remains usable

### Requirement: Complete and traceable package
The installation SHALL contain the official components necessary for execution and SHALL register the origin, exact revision and inventory of the files it manages, without including local project data or operational dependency of the personal plugin.

#### Scenario: Integrity of the installed package
- **WHEN** installation ends successfully
- **THEN** all necessary skills and references, protocols, templates, executable helpers and accompanying modules exist in the registered review without broken internal references.

#### Scenario: Consumer consults inventory
- **WHEN** a later update examines the installation
- **THEN** can identify source, revision, agent(s) and managed files without inferring ownership of unknown files

### Requirement: Global discovery without changing local rules
The selected agent SHALL discover the skills and overall orientation to access the package, without requiring change of instruction files for each project. Guidance MUST respect local and user restrictions; the installation MUST preserve pre-existing instructions/configurations and MUST NOT grant new execution permissions.

#### Scenario: Two repositories and a worktree
- **WHEN** the person starts the selected agent in two different repositories and in a worktree
- **THEN** the agent discovers the same skills and global paths usable in all, without local copy of the workflow

#### Scenario: Pre-existing custom instructions
- **WHEN** there are existing global and local instructions, including project restrictions
- **THEN** the installation preserves its contents and new orientation conditions the use of workflow to applicable restrictions.

### Requirement: Declared dependencies and explicit failures
The installer SHALL check dependencies and capabilities of the agent before declaring success, install in the same stream only missing own dependencies whose installation is supported and explain the action required for unavailable external dependencies, authentication or platform. MUST NOT update existing runtimes silently or install stack of consumer applications.

#### Scenario: Absent own dependence with supported installation
- **WHEN** lacks an installable own dependency in the user scope
- **THEN** the installer prepares it and checks in the same invocation or failure with cause and action, without declaring complete installation

#### Scenario: System request or unavailable authentication
- **WHEN** lack non-installable external requirement with security or interactive authentication
- **THEN** the execution fails with requirement and concrete action, preserves previous functional installation and does not report success.

### Requirement: Repeated runs and failures preserve the previous state
The installer SHALL be idempotent for the same revision and agent selection. It MUST NOT delete unknown files or replace unreconciled customizations; failure to prepare, obtain or publish MUST NOT render a previously functional installation useless.

#### Scenario: Repeat installation
- **WHEN** the same revision is installed again with the same agents.
- **THEN** components remain equivalent, without duplication of instructions, skills or managed files

#### Scenario: Download or post failed
- **WHEN** obtaining the package or a failed publication step
- **THEN** the failure is informed and the previous functional installation remains usable without erasing unmanaged files

#### Scenario: Conflict with customization
- **WHEN** a destination path already has content from another source or has been customized
- **THEN** installer preserves content, informs conflict and does not replace file silently

### Requirement: First use of OpenSpec per project
The installation SHALL make CLI OpenSpec available when supported; in the first use authorized by the agent the official integration for the selected agent SHALL make available the `/opsx-*` skills and commands applicable to the project profile. Local preparation MUST NOT occur in the global installation and MUST preserve existing configurations, artifacts and integrations.

#### Scenario: Repository still without OpenSpec
- **WHEN** the agent starts a stream that needs OpenSpec in a rootless repository configured
- **THEN** checks authorization and correct location, boot by official command for OpenCode and proves official files of skills and commands before any proposal or Apply

#### Scenario: Repository with existing OpenSpec
- **WHEN** the agent starts the flow in already configured repository
- **THEN** verifies effective integration, uses the existing when complete and only proposes update/addition necessary with inspection of changes and authorization, without overwriting custom settings or integrations

#### Scenario: OpenCode newly opened after first authorized use
- **WHEN** the agent prepares OpenSpec with authorization in new or existing project and a new OpenCode session is opened in the project
- **THEN** commands `/opsx-explore`, `/opsx-propose`, `/opsx-apply` and `/opsx-archive` of the active profile and their official skills are discovered and invoked, or a specific lock is reported without claiming full integration

### Requirement: Isolation of execution data
The global package SHALL only share tools and guidance. Status helpers, bookings, logs and evidence MUST continue writing within the scope of the repository/worktree defined by their existing contracts and MUST NOT use the installation directory as shared execution storage.

#### Scenario: Worktree execution and path with spaces
- **WHEN** a helper with accompanying module rotates in a worktree whose path contains spaces
- **THEN** solves the module in the global package, operates on the correct worktree and maintains state/evidence in the corresponding Git common dir

#### Scenario: Independent repositories
- **WHEN** workflow runs on two different Git identity repositories
- **THEN** reserves, logs and evidence of one do not appear as execution status of the other
