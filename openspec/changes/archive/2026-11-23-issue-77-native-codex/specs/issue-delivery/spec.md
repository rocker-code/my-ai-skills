# Spec Delta

## ADDED Requirements

### Requirement: Equivalent native execution without cross-dependencies
OpenCode and Codex SHALL consume the same entrypoints and canonical policies for issue, milestone, PR and progress. Each agent SHALL only use its proven native execution. It MUST NOT require OpenCode user Codex, duplicate the OpenSpec cycle, add mandatory dispatcher or process two issues simultaneously.

#### Scenario: Full Issue from Codex
- **WHEN** Codex receives an issue with sufficient contract and available capabilities
- **THEN** use Explore/Propose, Apply in new context after handoff, Official Verify, tests, Archive and revision/delivery according to the same policies, without parallel gateway/ready

#### Scenario: Milestone de duas issues independentes
- **WHEN** Codex coordinator receives one milestone of two eligible issues
- **THEN** keeps one active even in planning, only starts the other after delivery or explicit parking and restricts subagents to active issue

#### Scenario: Status query on any runtime
- **WHEN** user asks current progress of issue or milestone
- **THEN** both consult current sources in a read-only way, show block and next step and do not create time metrics or start work.

### Requirement: Runtime-verified identity and independence
Workers SHALL have real native identity and match of issue, checkout, immutable input and output. New context and independent review SHALL have distinct proof of execution and appropriate isolation. It MUST NOT reuse ID of the owner, confuse process with session, assume API OpenCode in Codex or certify independence for paper exchange.

#### Scenario: New execution Codex
- **WHEN** runtime starts a Worker Codex for Apply or Review
- **THEN** confirms ID and ends by the supported mechanism, without loading the previous conversation as inherited context, and checks the artifacts received and ownership before writing

#### Scenario: Insufficient capacity
- **WHEN** there is no verifiable mechanism for a new context, independent review or worker completion
- **THEN** only the dependent action is blocked with next concrete action, without simulating success, require exchange to OpenCode or dispense review

#### Scenario: ID or callback of another execution
- **WHEN** a result belongs to a different issue, checkout, worker, or SHA
- **THEN** the flow rejects its use as approval of the current execution and preserves the unknown state.

### Requirement: Cross-agent recovery from durable evidence
The recovery between Codex and OpenCode SHALL reuse branch/worktree/change/PR and verifiable evidence, reconciling previous writer and reservation before transferring. It MUST NOT claim chat portability, live session or incomplete results; no accessible history MUST remain explicit.

#### Scenario: Change of agent after interruption
- **WHEN** the previous writer has proven to have stopped and Git/GitHub/OpenSpec and ownership identify partial work
- **THEN** the new agent resumes the same artifacts after explicit transfer, reexecuts incomplete/unvalidated obligations and does not create duplicates.

#### Scenario: Unknown or active previous writer
- **WHEN** the new agent cannot verify termination or finds a competing reservation
- **THEN** preserves work and blocks writing without takeover by age, PID absent or branch name

### Requirement: Shared policies without operational events
Both runtimes SHALL preserve minimal GitHub communication, evolution criteria and existing test/revision/merge guards. You MUST NOT add routine or hidden comments, event collector, workflow metrics, cosmetic/duplicate improvement or silent merge mode change.

#### Scenario: Transitions and preparation of PR
- **WHEN** Codex flow passes through workers and prepares a normal delivery
- **THEN** requirements and evidence remain in existing artifacts and PR/commits/checks/reviews, without operational comments or substitute registration

#### Scenario: Improving already tracked or trivial
- **WHEN** an agent finds cosmetic suggestion, speculative or already present in the backlog
- **THEN** does not create redundant issue or mandatory improvement gate

#### Scenario: Merge without necessary proof
- **WHEN** lack of test, independent review, required approval, check or confirmation of the current HEAD
- **THEN** no runtime declares eligible merge; the auto-if-green mode does not dispense existing guards
