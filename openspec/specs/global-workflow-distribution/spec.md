# global-workflow-distribution Specification

## Purpose

Define how a fresh global installation provides the AI Engineering Workflow to OpenCode and Codex.

## Requirements

### Requirement: Global installation through skills.sh
The package SHALL install globally with one `skills add` invocation targeting OpenCode, Codex, or both. The installed skill directories MUST include their scripts, templates, and protocols as applicable. Git, GitHub authentication, the selected agent, Python, and OpenSpec are separate prerequisites.

#### Scenario: Fresh installation
- **WHEN** an operator adds the repository globally through skills.sh for OpenCode, Codex, or both
- **THEN** the selected runtimes can discover `create-issue`, `refine-issue`, `develop`, `solution-review`, `engineering-judgment`, `simplify`, and `update-changelog` using their native skill discovery
- **AND** the installation leaves project configuration, GitHub and agent credentials, and OpenSpec artifacts untouched

#### Scenario: Use bundled resources from an unrelated checkout
- **WHEN** the `develop` skill is loaded in a target repository or worktree
- **THEN** it reads its templates and protocols and invokes Python helpers from the resolved installed skill directory, with the working directory set to the target checkout
- **AND** sibling Python modules are available beside the bundled helpers

### Requirement: First use of OpenSpec per project
OpenSpec 2.x is a prerequisite supplied separately. On the first authorized use, the official OpenSpec integration SHALL provide the native skills for the selected profile. Local preparation MUST NOT occur in the global installation and MUST preserve existing configurations, artifacts and integrations. The proof MUST verify real discovery and invocation in the agent in new session, without requiring missing legacy commands.

#### Scenario: Repository still without OpenSpec
- **WHEN** the agent starts a workflow that requires OpenSpec in a repository with no configured root
- **THEN** verifies desired root, `context/list`, profile and local and global waste; obtains specific authorization before initializing by the official interface of the profile, confirms official skills and preserves previous files or blocks without writing when preservation cannot be demonstrated

#### Scenario: Repository with existing OpenSpec
- **WHEN** the agent starts the flow in already configured repository
- **THEN** reuses the integration if complete; otherwise inventory config, specs, changes, instructions and integrations of all configured tools and global effects, inspect dry-run/differences before requesting specific authorization for update or tool inclusion, preserving the union of existing tools, without `--force` or implicit cleaning

#### Scenario: OpenCode newly opened after first authorized use
- **WHEN** the agent prepares OpenSpec with authorization in new or existing project and a new OpenCode session is opened in the project
- **THEN** Official skills Explore, Propose, Apply and Archive of the native interface of the active profile are discovered and invocable, or a specific lock is reported without claiming complete integration; the absence of commands `/opsx-*` that the 2.0 does not generate does not fail

#### Scenario: Waste generated and customisations
- **WHEN** a migration finds old commands/skills, links, custom instructions or modified content in potentially generated paths
- **THEN** identifies property and changes before replacing or removing; only proven generated enter the approved cleaning, customizations survive, and conflicts prevent unsafe publication without unutilizing the previous version

#### Scenario: Non-conclusive evidence
- **WHEN** the new session does not discover or cannot invoke one of the official skills required
- **THEN** the flow informs the precise lock and does not release proposal, Apply or installation as proven integration

### Requirement: Isolation of execution data
The global package SHALL only share tools and guidance. Status helpers, bookings, logs and evidence MUST continue writing within the scope of the repository/worktree defined by their existing contracts and MUST NOT use the installation directory as shared execution storage.

#### Scenario: Worktree execution and path with spaces
- **WHEN** a helper with accompanying module rotates in a worktree whose path contains spaces
- **THEN** solves the module in the global package, operates on the correct worktree and maintains state/evidence in the corresponding Git common dir

#### Scenario: Independent repositories
- **WHEN** workflow runs on two different Git identity repositories
- **THEN** reserves, logs and evidence of one do not appear as execution status of the other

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
