# Spec Delta

## ADDED Requirements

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
