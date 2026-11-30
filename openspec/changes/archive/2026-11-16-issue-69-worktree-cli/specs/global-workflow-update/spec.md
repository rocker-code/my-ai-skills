# Spec Delta

## ADDED Requirements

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
