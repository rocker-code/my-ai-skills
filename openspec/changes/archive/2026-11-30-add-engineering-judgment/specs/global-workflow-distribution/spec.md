## RENAMED Requirements

- FROM: `### Requirement: Catalog of six project skills`
- TO: `### Requirement: Catalog of project skills`

## MODIFIED Requirements

### Requirement: Catalog of project skills
The overall distribution SHALL offer exactly `create-issue`, `refine-issue`, `develop`, `solution-review`, `engineering-judgment`, `simplify` and `update-changelog` as its own skills. It MUST keep the official OpenSpec integration separate and not distribute own platform experts.

#### Scenario: Installation or updating of one or both LICs
- **WHEN** the installation or update verifies OpenCode, Codex or both according to the authorized selection
- **THEN** each CLI selected discovers the same seven skills by managed paths and keeps the official skills of the local profile; proven old entries are removed and files or skills from another source are preserved or treated by the explicit conflict procedure

#### Scenario: Development or resumption command
- **WHEN** a user of one of the selected CLIs asks to take care of an issue or milestone or resume interrupted development
- **THEN** the overall orientation points to `develop`, respects local rules and does not grant new authorization or forward to withdrawn entries.
