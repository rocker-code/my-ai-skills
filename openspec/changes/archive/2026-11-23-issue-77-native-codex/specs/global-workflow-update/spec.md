# Spec Delta

## ADDED Requirements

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
