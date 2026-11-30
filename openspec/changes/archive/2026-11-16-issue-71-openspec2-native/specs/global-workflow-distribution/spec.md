# Spec Delta

## MODIFIED Requirements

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
