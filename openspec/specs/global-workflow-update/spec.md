# global-workflow-update Specification

## Purpose
Allow explicit global update of the workflow package with integrity, conservation of the previous state and honest diagnosis of legacy facilities.

## Requirements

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

### Requirement: Managed launcher follows the global update
The explicit global update SHALL keep the `worktree-reservation` command pointed to the validated active version and SHALL preserve the previous launcher in case of failure. It MUST NOT replace or remove custom command/without proven property.

#### Scenario: New version enabled
- **WHEN** a validated update publishes a new package review
- **THEN** the same global invocation executes the active review helper with compatible accompanying modules, without installing duplicate launcher

#### Scenario: Failed to publish and rollback
- **WHEN** update fails before activation of new revision
- **THEN** the global command continues to perform the previous functional revision and the installer informs the failure without removing the previous launcher

#### Scenario: Ancient Launcher Changed
- **WHEN** the command in PATH has diverging bytes, mode or origin of the managed record
- **THEN** the update blocks before overwriting it and preserves the command and active installation

### Requirement: Public update uses a newly verified pin
`scripts/update.sh` SHALL download `scripts/install.sh` from the revision chosen in `main` and execute installer A by SHA complete Git and SHA-256 literal published in B. MUST NOT declare the new distributed interface while B fixes the old installer.

#### Scenario: Documented Public Update
- **WHEN** the user executes the update command documented with HOME/PATH disposable, starting from previous functional installation
- **THEN** `scripts/update.sh` gets the B launcher, validates the bytes of A by the literal digest, swaps `active` for the chosen revision and the same invocation `worktree-reservation` imports modules from the new review without duplicate launcher

#### Scenario: Collision or failure via public update
- **WHEN** the PATH contains command of others, the managed launcher diverged or there is failure before publishing the new review
- **THEN** the documented update fails without taking possession of the other's command, preserves the previously managed launcher and maintains `active` previous functional

### Requirement: Update preserves verified selection
An update without explicit agents SHALL reuse the established selection with proven origin/ownership, including manifest OpenCode legacy. Explicit agents SHALL extend the selection, never silently disable previous integrations. Inconsistent or unknown state MUST block inference. Unselected Runtimes MUST NOT be required.

#### Scenario: Codex only gets update without flags
- **WHEN** a proven installation contains only Codex and the person performs update without selecting agents
- **THEN** Codex only is maintained, without OpenCode dependency or new configuration of this

#### Scenario: Legacy OpenCode Installation
- **WHEN** manifest legacy, package and OpenCode orientation match verifiable origin
- **THEN** the update recognizes OpenCode as a previous selection, preserves unmanaged instructions, and retains the OpenCode integration

#### Scenario: Add second agent to same review
- **WHEN** an integral installation receives explicit selection of the second agent without changing the review
- **THEN** both integrations remain available using the same immutable package, no manifest conflict or snapshot rewrite.

#### Scenario: Update with explicit subset
- **WHEN** both are installed and the update informs only Codex
- **THEN** effective selection maintains both, informs the union and does not remove OpenCode

#### Scenario: Check-in of adulterated selection
- **WHEN** selection, paths, orientation, links or manifest do not have probable correspondence
- **THEN** update blocks with diagnosis before taking possession or change the previous installation

### Requirement: Transactional integration across agents
The update SHALL validate all destinations, origins and capabilities of the effective selection before publishing. Failure in any integration SHALL preserve active review, selection, links, orientation and previous launcher. MUST NOT leave another integration silently pointing to partially published state or remove unknown content.

#### Scenario: Failed after preparing integration
- **WHEN** a failure is injected after skills, orientation, launcher or before activation with both selected
- **THEN** the previous installation of each agent remains functional and managed preparations are reversed, with explicit failure of the agent.

#### Scenario: Collision in only one agent
- **WHEN** a Codex or OpenCode path contains unknown/personalized skill
- **THEN** the update does not publish to the other agent, preserves all the contents and informs the conflicting path to the

#### Scenario: Previous version or record changed
- **WHEN** bytes, modes, origin, inventory, paths or ownership diverge from reliable baseline
- **THEN** the attempt blocks without accepting self-confirmed manifest as proof or overwriting content to repair

### Requirement: Diagnosis at each agent's effective paths
The flow SHALL diagnose global collisions and local shadows on the documented paths of the selected agent. It MUST preserve unknown files/configurations/credentials and limit local reconciliation to the project and explicitly authorized paths with proven baseline. Report SHALL distinguish package, selection, integration and runtime proof.

#### Scenario: Codex with local skill or global homonymous
- **WHEN** there is native skill homonymous, configuration that disables it or shadowed global orientation
- **THEN** the tool informs precedence/ambiguity and necessary action, preserves personalization and does not declare effective discovery without proof.

#### Scenario: Authorized migration skills.sh
- **WHEN** an entry into conflict has proven origin and bytes and explicitly authorized migration to that entry
- **THEN** only this entry is migrated with backup and rollback, keeping the same refusals of ancestral symlink and divergent filesystem

#### Scenario: Project not inspected
- **WHEN** the global package is updated without opt-in local reconciliation
- **THEN** no project copy is changed and no closed project migration is claimed

### Requirement: Selection through verified public entry points
The public installation and update entries SHALL forward the effective selection without loss or interpretation by shell and check the paths of each selected integration. SHALL preserve literal installer pin A in Launcher B and the existing guarantees of the trust chain.

#### Scenario: Public flows of the three selections
- **WHEN** documented installation and update are exercised in HOME/PATH disposable with Codex, OpenCode or both
- **THEN** SHA/digest of A are checked before running, the selection is maintained, the requested package is active and the global launcher executes its modules

#### Scenario: Download adulterated
- **WHEN** the bytes of A do not match the literal digest in B
- **THEN** no selection is installed and the installer does not run, preserving the previous installation

### Requirement: Semantic inspection of Codex skill configuration
The inspection SHALL interpret the complete TOML document before diagnosing canonical skill rules. Equivalent valid graphics SHALL produce the same result. You MUST NOT use regex or text in comments/strings as a substitute for the TOML structure or change the configuration to bypass a disabling.

#### Scenario: Four spellings of the same rule
- **WHEN** a canonical rule `enabled = false` uses literal table array, indented, key scored with spaces or inline table array
- **THEN** all are recognized as rules and block publication with actionable diagnosis and preservation of bytes/config

#### Scenario: Selectors and unrelated content
- **WHEN** a configuration contains valid selector by name or path, quotes/keys quoted and exhausts TOML
- **THEN** the inspection uses decoded values and applies the same selection criterion, without depending on the spelling of the keys or strings

#### Scenario: Control without canonical disabling
- **WHEN** config is missing or valid and does not contain rule that disables canonical skill, including comment/string with similar text or unrelated skill disabled
- **THEN** the inspection does not create false conflict by textual recognition and the other guards of the installation remain applicable

### Requirement: Configuration errors block without loss or disclosure
TOML malformed, UTF-8 invalid, read error or invalid structure/types in `skills.config` SHALL block the affected action before publishing. The diagnosis SHALL identify path and cause delimited without content/secrets. It MUST preserve configuration, credentials and previous installation, without automatic repair or success by ignoring failure.

#### Scenario: Invalid document or rule
- **WHEN** there is duplicate key, incomplete syntax, invalid UTF-8, relevant structure incompatible or `enabled` with non-boolean type
- **THEN** the attempt explicitly fails and does not consider the inspection approved

#### Scenario: Installation failed with both agents
- **WHEN** Codex inspection fails during installation or upgrade with both selected
- **THEN** active, selection/ownership, previous links, guidelines and launcher remain intact in the same terms as the multiagent transaction

#### Scenario: Sensitive data in the document
- **WHEN** invalid document includes secrets, hooks or commands
- **THEN** none of this information is executed or reproduced in the diagnosis and the bytes/file mode remain equal
