# preflight-check-cli Specification

## Purpose
Offer an optional, deterministic and read-only helper that anticipates two pre-flight preconditions — adherence of installed dependencies to the lockfile and policy change from the plan commit — with readable output and machine-readable.

## Requirements

### Requirement: Shared execution contract

The helper SHALL be read only, without access to the network and without credentials, and SHALL only use the standard Python library and the local `git`. It MUST return code 0 when no divergence is found, 1 when there is divergence or failed precondition, and 2 for invalid use, illegible entry or unsupported ecosystem. It MUST accept `--root <dir>` (default: current directory) and `--format text|json`; the output JSON MUST contain `check`, `status` and the list of findings.

#### Scenario: Invalid usage
- **WHEN** the helper is called without subcommand or with unknown argument
- **THEN** it prints the use in stderr and returns 2 without reading or changing files

### Requirement: Lockfile versus installed dependencies check

The subcommand `lock` SHALL detect in the root the supported lockfiles — Composer (`composer.lock` versus `vendor/composer/installed.json`) and npm (`package-lock.json` versus `node_modules/.package-lock.json`) — and compare the name and version of each package. It MUST report, by package, version of the lock and installed version for divergences, lock packages missing in the installation and installation manifest. It MUST return 2 when no supported lockfile exists.

#### Scenario: Installed version differs from lock (T3)
- **WHEN** `composer.lock` fixed `phpmd/phpmd` in `3.x-dev` and `vendor/composer/installed.json` records `2.15.0`
- **THEN** the helper returns 1 and the finding indicates `phpmd/phpmd`, lock version `3.x-dev` and installed version `2.15.0`

#### Scenario: Adherent installation
- **WHEN** all lock packages are installed with the same version
- **THEN** helper returns 0 with status `ok`

#### Scenario: Non-installed dependencies
- **WHEN** there is lockfile but the corresponding installation manifest does not exist
- **THEN** the helper returns 1 with finding `not-installed` for this ecosystem

#### Scenario: Unsupported ecosystem
- **WHEN** root does not contain any lockfile supported
- **THEN** the helper returns 2 with status `unsupported`, indicating that the check must be done manually by the procedure

### Requirement: Policy check since the planning commit

The `policy --since <commit>` subcommand SHALL list policy files changed, added, or removed between the supplied commit and the current checkout state, including uncommitted changes and untracked files. The default set MUST include `AGENTS.md`, `CLAUDE.md`, `.github/workflows/`, `openspec/config.yaml`, and `.ai-workflow/protocol/`. Repeated `--path <p>` options MUST add paths. A nonexistent commit MUST return 2.

#### Scenario: Amended policy between plan and Apply (T2)
- **WHEN** a default policy file was modified after the plan commit
- **THEN** the helper returns 1 and lists the changed path with the change type

#### Scenario: Policy unchanged
- **WHEN** no policy path has changed since the plan commit
- **THEN** helper returns 0 with status `ok`

#### Scenario: Unknown commit
- **WHEN** `--since` points to a non-existent review
- **THEN** helper returns 2 without reporting policy as unchanged

### Requirement: Optional use and distribution

The pre-flight procedure MUST remain executable without the helper; the absence of the helper MUST be treated as manual verification, not as approval. The helper SHALL be distributed by the plugin package with the other helpers and documented in the parity READMES.

#### Scenario: Helper unavailable
- **WHEN** the consumer did not install the helper
- **THEN** the agent performs the equivalent checks manually and records the method used
