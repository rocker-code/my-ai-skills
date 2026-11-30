# global-workflow-distribution Specification

## Purpose

Allow one person to install and use the full workflow in multiple repositories, keeping shared tools and run data isolated in each project.

## Requirements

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
The installation SHALL make CLI OpenSpec available when supported; in the first use authorized by the agent the official integration OpenSpec 2.0 for the selected profile SHALL make available its native skills. Local preparation MUST NOT occur in the global installation and MUST preserve existing configurations, artifacts and integrations. The proof MUST verify real discovery and invocation in the agent in new session, without requiring missing legacy commands.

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

### Requirement: Global reservation launcher available on PATH
The global installation SHALL make `worktree-reservation` available in PATH as a stable entry of the active version, preserving execution of accompanying modules. It MUST NOT replace existing command of another origin or custom and MUST inform how to make the command accessible when the installation directory is not in PATH.

#### Scenario: Use outside the package directory
- **WHEN** the installation ends and the user invokes `worktree-reservation` an independent checkout
- **THEN** the command executes the active helper with its modules and returns the original code and output

#### Scenario: Busy global name
- **WHEN** the command destination or effective resolution in PATH belongs to another source
- **THEN** the installer blocks with diagnosis and preserves the existing command and the previous installation

#### Scenario: Failed to publish
- **WHEN** installation or update fails after preparing input but before activation
- **THEN** the launcher and the previously functional active version remain usable without taking possession of unknown files.

#### Scenario: Global directory outside PATH
- **WHEN** the launcher cannot be discovered by the effective PATH
- **THEN** the installation does not declare the global command available and indicates the action required without silently changing the PATH user

#### Scenario: Launcher orientation in OpenSpec environment 2.0
- **WHEN** the installation publishes the orientation of the global reserve command in OpenSpec environment 2.0
- **THEN** the use of the launcher is proven regardless of the existence of `/opsx-*` and the orientation retains the native contract of official skills delivered by #71 in the merge `5e33688d2a9db702e6bd0f2027d778f3baebdf35`, without offering legacy commands manufactured nor installation 1.x as a condition to use the reservation; the bootstrap check OpenSpec follows its own contract and is not declared approved by this proof.

### Requirement: Immutable installer pin in the public bootstrap
`scripts/install.sh` SHALL fix the complete SHA Git of a previous A commit with the new `scripts/install-global` and the literal SHA-256 bytes `A:scripts/install-global`, in subsequent B commit. MUST NOT use mobile ref, B digest or dynamic calculus instead of the literal pin.

#### Scenario: Pinned public installation
- **WHEN** user executes documented installation command, without package checkout, with HOME/PATH disposable
- **THEN** the public launcher verifies the SHA-256 literal installer obtained from A, installs the requested revision, and `worktree-reservation` in PATH imports its review modules `active` and preserves output and exit code

#### Scenario: Data directory with shell metacharacters
- **WHEN** `XDG_DATA_HOME` contains quotes, `$()` or other metacharacters and the installer generates managed launcher
- **THEN** the launcher only executes the helper under the literal path `active` without executing path content as shell, and passes arguments and exit code intact.

#### Scenario: Diverging installer digest
- **WHEN** the downloaded bytes of `A:scripts/install-global` differ from the literal SHA-256 in `scripts/install.sh`
- **THEN** documented flow fails before running the installer and maintains previous installation and command

### Requirement: Reachable publication anchor
When publishing B, A SHALL remain reachable at `main`; the distribution MUST NOT be declared complete before evidence of public flows with B.

#### Scenario: A PR delivery A and B
- **WHEN** a PR delivery A and B in the same branch
- **THEN** the integration is by merge commit, without squash/rebase, and A remains reachable in `main`

#### Scenario: Two PRs deliver A and B
- **WHEN** the delivery is divided into two revised PRs.
- **THEN** A is integrated and reachable in `main` before B, with applicable gates in each PR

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

### Requirement: Portable and traceable configuration parser
The distribution SHALL make available full parser TOML in Python 3.10+ without installing package in the user environment, experimental service or additional parser download in the execution. Embedded dependency SHALL register version, origin, digest and redistributable license, with explicit update policy and without silent selection of environment library.

#### Scenario: Bootstrap standalone em Python 3.10
- **WHEN** validated public input runs with Python 3.10 without tollib or third party package TOML installed
- **THEN** interprets config with the embedded dependency, without pip, system change, environmental library import or obtaining parser by the network

#### Scenario: Installed package and most recent Python
- **WHEN** the same revision runs standalone or installed in the latest supported Python
- **THEN** maintains the same semantic contract, provenance and license and does not depend on external files omitted from bootstrap

#### Scenario: Maintenance of dependency
- **WHEN** a future update modifies the version or bytes embedded
- **THEN** origin/digests/license and distribution tests are reviewed with the new installer, without automatic upgrade or replacement by a mobile reference

### Requirement: Dependency covered by the full installer pin
The executable bytes of the dependency SHALL be fully authenticated by the literal installer digest A in later launcher B and verified before loading the parser. Divergence SHALL block without importing unchecked content. It MUST preserve published anchors, installed inventory, rollback and merge commit of existing warranties.

#### Scenario: Embedded Dependence Changed
- **WHEN** Downloading the installer or its embedded payload differs from the expected digest
- **THEN** the execution of the tampered entry or the shipment of the divergent parser is refused before publishing, preserving the previous installation.

#### Scenario: Corrective publication
- **WHEN** correction delivers new dependence and inspection logic
- **THEN** creates new A_R1 and B_R1 with literal pin of the complete bytes, without amending previous A/B, and public tests validate the same distributed parser

#### Scenario: Inventory or adulterated managed files
- **WHEN** an update finds installer or documentation/managed license divergent from reliable snapshot
- **THEN** blocks by the existing guards, without no byte check, mode or ownership because it is built-in dependency

### Requirement: Catalog of project skills
The overall distribution SHALL offer exactly `create-issue`, `refine-issue`, `develop`, `solution-review`, `engineering-judgment`, `simplify` and `update-changelog` as its own skills. It MUST keep the official OpenSpec integration separate and not distribute own platform experts.

#### Scenario: Installation or updating of one or both LICs
- **WHEN** the installation or update verifies OpenCode, Codex or both according to the authorized selection
- **THEN** each CLI selected discovers the same seven skills by managed paths and keeps the official skills of the local profile; proven old entries are removed and files or skills from another source are preserved or treated by the explicit conflict procedure

#### Scenario: Development or resumption command
- **WHEN** a user of one of the selected CLIs asks to take care of an issue or milestone or resume interrupted development
- **THEN** the overall orientation points to `develop`, respects local rules and does not grant new authorization or forward to withdrawn entries.
