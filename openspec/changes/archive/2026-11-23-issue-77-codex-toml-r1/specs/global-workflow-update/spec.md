# Spec Delta

## ADDED Requirements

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
