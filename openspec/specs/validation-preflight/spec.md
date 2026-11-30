# validation-preflight Specification

## Purpose
Set the pre-flight of impact and validation that the flow applies before expensive executions, to early detect cross-sectional changes of configuration, invalid technical preconditions, outdated policy instructions and pre-existing failures, without replacing the wide proof or the required gates.

## Requirements

### Requirement: Shared configuration inventory during Explore

During Explore, the flow SHALL identify whether the change changes shared configuration, global defaults, toolchain or test infrastructure consumed outside the changed module. When there is, the flow MUST list the actual consumers found in the code, with file path, and the fixture assumptions that depend on the previous value.

#### Scenario: Troca de defaults regionais (T1)
- **WHEN** o plano altera defaults en_US/US/USD para pt_BR/BR/BRL
- **THEN** the requirement matrix→test lists the actual consumers affected (e.g. address fixtures US, values in USD, English texts, import labels/CSV) with evidence path and the fixture premise of each

#### Scenario: Consumer not found
- **WHEN** the search for consumers does not find use outside the modified module.
- **THEN** the plan records the search performed and the conclusion "without transversal impact", without creating additional matrix lines.

### Requirement: Magento boundaries in the inventory

In Magento repositories, the shared configuration inventory MUST consider country, locale, currency, timezone and other defaults that affect fixtures, importers, Admin, payments and e-mails.

#### Scenario: Changed currency default
- **WHEN** change changes base currency or display currency
- **THEN** the inventory evaluates fixtures with monetary values, importers, admin, payments and e-mails and records which were found in the code of

### Requirement: Representative sample before the full run

For change with transversal impact, the plan SHALL choose, in the same required matrix→test, a representative sample by affected border, justified by the actual consumer in the code, to run before the wide round. MUST reuse existing tests when they cover the border. MUST NOT treat the approval of the sample as equivalent to the large suite or local gate/hosts required by the consumer.

#### Scenario: Focal sample passes and large suite remains mandatory
- **WHEN** the representative sample passes through
- **THEN** the validation record identifies it as a focal round and the large suite and the required gates remain pending until they are executed.

#### Scenario: New mapped and reused obligation
- **WHEN** pre-flight adds a line to the matrix
- **THEN** the line indicates the criterion of acceptance or concrete risk and the existing reused test, or the justification for a new test

### Requirement: Technical checklist before the first expensive run

Before the first expensive execution (integration, functional, large or hosted suite), Apply SHALL verify and record: discovery and paths of the tests, fixtures and rollback, phase and scope of application of the configuration, mounted checkout, vendor/toolchain adherent to the lockfile and isolation of the sandbox. Pre-condition disapproved MUST block the face round until correction or lock reported.

#### Scenario: Invalid path or fixture (criteria 2)
- **WHEN** a planned test points to nonexistent path, is not discovered by runner configuration or depends on fixture absent
- **THEN** the pre-flight records the failed pre-condition and the wide round is not started until the correction.

#### Scenario: Toolchain divergente do lock (T3)
- **WHEN** the installed version of a tool differs from the lockfile version (e.g. PHPMD 2.15 installed against 3.x-dev in lock)
- **THEN** the technical precondition blocks the proof and the record indicates package, installed version and lock version.

### Requirement: A divergent environment does not count as evidence

The flow MUST NOT present as evidence the result obtained in environment whose technical precondition was failed.

#### Scenario: Result in a divergent environment
- **WHEN** a suite is executed with diverging lockfile vendor
- **THEN** the result is recorded as non-comprobatory and the execution is remade after correcting the environment.

### Requirement: Policy reconciliation on resume

In the resumption (Apply or correction in new session), the flow SHALL compare the policy references recorded in the plan (paths and reading commit) with the current instructions and record reconciliation in the handoff or issue. Ancient instruction MUST NOT be applied silently against the current policy.

#### Scenario: Heavy Tests Policy has changed between proposal and Apply (T2)
- **WHEN** the plan prohibits hosted Heavy Tests and the current policy of the repository has gone to exigi-los
- **THEN** Apply records the divergence, applies the current gate and does not treat the old prohibition as valid

#### Scenario: Policy unchanged
- **WHEN** no policy reference has changed since the plan commit
- **THEN** the record indicates "unchanged policy" and no reconciliation is necessary

### Requirement: Precedence during reconciliation

Gates required by the current repository policy SHALL if applicable even if the plan omits or prohibits them. Explicit obligations validated in OpenSpec that the current policy does not require MUST stay until revision by OpenSpec flow. Divergence that alters behavior, contract or criterion of acceptance MUST follow the existing OpenSpec revision gate.

#### Scenario: Plan requires extra verification that policy no longer requires
- **WHEN** validated OpenSpec requires a check that the current policy no longer requires
- **THEN** verification remains mandatory until a validated OpenSpec review removes it

### Requirement: Distinguish baseline failures from regressions

When a suite fails, the flow SHALL be compared with evidence of the base in equivalent environment before classifying the failure as preexisting, recording comparable evidence, probable origin and defined action. A required suite that fails MUST NOT be declared approved because it is pre-existing failure.

#### Scenario: Preexisting failure (criteria 6)
- **WHEN** the same failure occurs in the base review in equivalent environment.
- **THEN** the failure is recorded as preexisting with evidence, origin and action, and the required gate remains failed or blocked, not approved.

#### Scenario: Return introduced
- **WHEN** failure does not occur at the equivalent base
- **THEN** the failure is treated as regression of change and corrected in the scope of this study.

### Requirement: Scope agreement before changing external tests

Before changing tests outside the files of the change to correct a failure, the flow MUST check whether the correction fits in the authorized scope; otherwise, it MUST report block or follow-up by the existing flow.

#### Scenario: Correction out of scope
- **WHEN** the pre-existing failure requires changing tests of another module not covered by the issue
- **THEN** the flow records the lock or follow-up instead of silently changing these tests

### Requirement: Proportionality

The extended pre-flight SHALL be applied only when there is a cross-sectional impact or expensive execution. Change without cross-sectional impact MUST NOT receive extensive matrix by default; documental only change MUST use documental/proportional package validation.

#### Scenario: Documentary amendment (T4, criterion 4)
- **WHEN** the change changes only documentation
- **THEN** the plan records in one line the absence of cross-sectional impact and the applicable document/package validation, without consumer inventory and representative sample.

### Requirement: Integration with the workflow and review

The planning and implementation/delivery sessions in `develop` and the independent reviewer, when required, SHALL use the pre-flight of the shared test policy, without step, command or new approval checkpoint. The reviewer MUST verify that the focal round was not worth as a large suite, policy divergences were reconciled and pre-existing failures were classified without approving required suite failing. The distributed copies MUST remain identical to the source.

#### Scenario: Synchronized distribution
- **WHEN** the source policy is changed
- **THEN** all copies embedded in the skills and the current global package are identical to the source after synchronization.
