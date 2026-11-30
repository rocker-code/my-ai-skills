# Spec Delta

## ADDED Requirements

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
