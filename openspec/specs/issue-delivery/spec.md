# issue-delivery Specification

## Purpose

Set the verifiable delivery of issues with the native OpenSpec cycle, minimal GitHub integration and recoverable sequential execution.

## Requirements

### Requirement: Native lifecycle without duplicate gates
`develop` SHALL select and supervise the work; the main session MUST NOT explore or implement. Two distinct and sequential native sessions SHALL plan and deliver at the same isolated checkout, with transfer of possession, OpenSpec artifacts and minimum context. The first worker finishes before the second; the flow MUST reexplore only material changes and validate the exact pin before Apply, without routine human approval.

#### Scenario: Full issue or recovered planning
- **WHEN** an issue has complete requirements or validated existing proposal compatible
- **THEN** the first session runs Explore, `solution-review` and Propose where needed, or recovers the proven planning; delivers the validated pin and finishes without separate audit/ready, second mandatory exploration or duplicate plan
- **AND** the second session starts in a new context, checks the checkout, possession and the same pin, performs Apply, checks, Verify according to politics and Archive, calls `update-changelog` and conducts the PR, feedback, CI and authorized merge

#### Scenario: Material change
- **WHEN** new evidence alters behavior, authorization, data or validated contract
- **THEN** only the affected action stops, the proposal is reviewed and validated again, and unresolved material decisions are escalated

### Requirement: Official verification and actual evidence
The agent SHALL verify official support and enable `openspec-verify-change` by the official mechanism when supported before using it by default. MUST distinguish ungenerated skill from runtime/profile without support and report actual limitations without simulating audit. Tests, static analysis, CI and review remain mandatory; endings MUST be resolved or documented according to severity and policy.

#### Scenario: Verify available
- **WHEN** Apply finishes and official skill Verify is available
- **THEN** the agent to invoke, treats completions and preserves execution of mandatory checks/tests before delivery

#### Scenario: Verify supported but not yet generated
- **WHEN** official support exists but local integration has not yet generated the skill Verify
- **THEN** the agent enables it by the official mechanism preserving existing configuration and verifies the skill generated before summoning it, without declaring unavailability only by the absence of the file.

#### Scenario: Unsupported runtime or profile
- **WHEN** official inspection confirms that runtime/profile does not support Verify or its license fails
- **THEN** the agent reports the exact capacity or failure and the next action, without manufacturing a verifier or invocation bem-sucedida

#### Scenario: Unknown execution
- **WHEN** a test has no reliable termination or report
- **THEN** the agent reports incomplete evidence and does not use unknown signs as approval

### Requirement: Proportionate engineering and simplification
The agent SHALL prioritize clear code with existing architecture, effective verification and relevant improvements. Simplification MUST be optional, motivated by demonstrable problem or explicit request, restricted to the scope and preserve entries/outputs, effects, order, authorization, errors and contracts with relevant tests.

#### Scenario: Code already clear
- **WHEN** implementation works and has no demonstrable maintenance problem
- **THEN** the flow continues without a mandatory stage of simplification, approval or second audit

#### Scenario: Concrete problem in the changed code
- **WHEN** there is unnecessary duplication or complexity proven in the files of the issue
- **THEN** the agent inspects callers and tests, applies small reversible changes and reexecuts the affected evidence without expanding behavior.

### Requirement: Reusable independent review for an immutable revision
The flow SHALL require genuinely independent review when applicable and reuse valid review of the same HEAD and context. It MUST revalidate affected areas and evidence after changes, without two complete mandatory audits of the same candidate.

#### Scenario: HEAD and context unchanged
- **WHEN** the independent review approves the final HEAD and the decisions/checks remain valid
- **THEN** eligibility for merge reuses review without requiring new full reviewer

#### Scenario: Correction invalid proof
- **WHEN** a push changes relevant surface or a mandatory check fails
- **THEN** the merge remains blocked until correction, affected review/tests and valid current checks

### Requirement: Sequential queue by issue
The coordinator SHALL select an exact issue or milestone, preserve dependencies and keep at most an active issue in the authorized queue. MUST wait for confirmed merge and closing, then update the base before starting the following one, including Explore/Propose. Workers only act on the active issue, with isolation, limits and a writer by checkout.

#### Scenario: Issues independentes e dependentes
- **WHEN** one milestone contains independent issues and a dependent consumer
- **THEN** the next issue only begins after the current delivery and the update of the base; the consumer also waits for the producer's effective contract and satisfied dependence.

#### Scenario: Blocked issue
- **WHEN** the active issue requires material action of the owner, waits manual merge, depends on a prerequisite not satisfied or has no proven delivery.
- **THEN** the agent preserves its status, informs the lock and queue, without Explore or Propose the following

### Requirement: Verifiable recovery and safe delivery
`develop` SHALL resume Git/GitHub/OpenSpec, verifiable possession and proof, without duplicate branch/change/PR. MUST maintain isolation, protection of credentials, producer/consumer contracts, authorization and branch protection. Absence of capacity or signal MUST remain unknown or blocked.

#### Scenario: Existing interruption or PR
- **WHEN** the staff member finds a halted execution or PR corresponding to the issue
- **THEN** reconciles scope, review, checkout, possession, execution and current checks, preserves work and reuses the same change or PR in the next proven step
- **AND** in case of ambiguous scope or possession, blocks writing and reports the required minimum; non-verifiable tests become unknown. Repeats only incomplete or invalidated obligations after pre-flight, including the mandatory final suite whenever HEAD changes, and preserves the blockage of PR preparation when there is an unresolved active attempt

#### Scenario: Natural resume after validated proposal
- **WHEN** a new session receives natural request to resume with a single interrupted issue and revised and validated proposal in SHA immutable
- **THEN** `develop` reconciles checkout, pin and end of writer for independent evidence, identifies Apply as next action without repeating planning and requires verified possession before performing it

#### Scenario: Resumption of milestone with existing PR
- **WHEN** the request for resumption corresponds to one milestone with PR existing and blocked consumer
- **THEN** `develop` checks the PR, HEAD and effective checks, respects the manual mode when applicable and preserves both works, without duplicated PR or early dispatch of the consumer

#### Scenario: Ambiguous resume candidates
- **WHEN** the request for resumption may correspond to more than one plausible execution
- **THEN** `develop` identifies candidates in visible neutral question and expects explicit choice, without choosing by recent, invoke or read native OpenSpec skill content, take possession, write or dispatch worker; listing read-only remains allowed

#### Scenario: Explicit choice after pause for ambiguity
- **WHEN** user explicitly chooses one of the candidates in the same session
- **THEN** `develop` concludes the reinvention of both checkouts, reservations and durable fonts and confers proof of the writer chosen before any attempt to access content or invocation of native OpenSpec skill; keeps the other candidate intact and does not infer possession or writing authorization of the choice
- **AND** the proof MUST reject any premature attempt, even denied, failed or cancelled, and only passes with native invocation bem-sucedida of Explore read-only in the same ID, linked to the solved canonical path and the official skill hash effectively invoked

#### Scenario: Authorized merge
- **WHEN** auto-if-green mode is authorised and revision, HEAD and repository requirements are satisfied
- **THEN** the agent can merge and confirm the actual result; manual mode preserves the PR and any pending mandatory signal prevents merge

### Requirement: Minimal GitHub communication
The flow MUST NOT publish automatic progress comments, transitions, handoff, internal approval, retry, routine audit or hidden events. SHALL use issue/OpenSpec body for requirements and decisions and PR/commits/checks/reviews for delivery. Comments are restricted to material issue, block that requires owner action or actionable review discussion.

#### Scenario: Normal execution and resumption
- **WHEN** the issue advances between stages or is resumed
- **THEN** no operational comments are created nor hidden substitute record and historical comments are preserved

#### Scenario: Royal decision pending
- **WHEN** a material question cannot be properly represented in the body of the issue.
- **THEN** the agent can publish a concise question without repeating existing content

### Requirement: Evolutions and Kaizen stay off the critical path
The agent SHALL record only actionable, independent, valuable and yet untraceable developments under existing policy. He MUST keep Kaizen on demand or periodic, without blocking merge or next dependent issue, and justify any new layer by real gap in existing tools.

#### Scenario: Cosmetic or duplicate hint
- **WHEN** a possible improvement is just style, speculation or already in the backlog
- **THEN** no new issue or milestone is created by this suggestion

#### Scenario: Delivery completed
- **WHEN** merge and lock are checked
- **THEN** safe housekeeping and the next eligible issue can follow without waiting Kaizen or collecting workflow performance metrics

### Requirement: Consistent consumer migration
Simplification SHALL migrating callers, distribution, docs and references before removing components. MUST preserve existing historical and invariant files; kept entrypoints need to forward explicitly to effective capabilities, without broken aliases or new parallel cycle.

#### Scenario: Install and consult flow after migration
- **WHEN** the distribution is installed and the references synchronized
- **THEN** active links resolve and agents find only current responsibilities without contradictory Gate instruction removed

### Requirement: Equivalent native execution without cross-dependencies
OpenCode and Codex SHALL consume the same skills and canonical policies. Each agent SHALL use only proven native execution. it MUST NOT require the other CLI, duplicate the OpenSpec cycle, add mandatory dispatcher or process two issues at the same time.

#### Scenario: Full Issue from Codex
- **WHEN** Codex receives an issue with sufficient contract and available capabilities
- **THEN** starts planning and delivery in different native contexts, uses the same change after verified transfer and maintains tests, official Verify, Archive and review/delivery according to the same policies, without gate audit/ready parallel

#### Scenario: Full Issue from OpenCode
- **WHEN** OpenCode receives an issue with sufficient contract and available capabilities
- **THEN** complies with the same division of workers and the same policies through native OpenCode execution; each CLI explicitly blocks any action for which it does not prove native capacity

#### Scenario: Milestone de duas issues independentes
- **WHEN** the coordinator receives one milestone of two eligible issues
- **THEN** only starts the second after merge and closed confirmed the first and update of the base, including for planning

#### Scenario: Status query on any runtime
- **WHEN** user explicitly asks current progress of issue or milestone
- **THEN** the agent consults current sources in a read-only way, informs block and next step, without starting development, creating metrics or relying on a skill status.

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

### Requirement: Solution review during planning
The planning session SHALL call `solution-review` after Explore and before Propose. The analysis MUST confront the scope with evidence, reuse, simplicity, architecture, security, regressions and proportional tests, without writing code or creating another plan.

#### Scenario: Affected platform with expert installed
- **WHEN** files, configuration or contracts demonstrate an affected platform and the native discovery finds an installed external skill whose capacity is relevant
- **THEN** the review invokes this skill only for analysis and consolidates its findings with the review of the solution.

#### Scenario: Absence of relevant expert
- **WHEN** no relevant external skill is available
- **THEN** the review continues with local evidence, without installing skills, simulate specialization or block for this absence.

### Requirement: Native update before a material change
`simplify` SHALL be usable outside OpenSpec and MUST preserve behavior and signal material change before editing. In `develop`, the implementation session SHALL use native Update before editing against an approved artifact that needs to change, with the approval of the controller if the change changes requirements.

#### Scenario: Compliant local refraction
- **WHEN** simplification fully preserves the contract and the approved plan
- **THEN** the session preserves the artifacts and reexecuts the affected evidence.

#### Scenario: Correction or simplification with material impact
- **WHEN** an approved change in the design, contract or plan invalidates an artifact, including after feedback from PR
- **THEN** the session invokes Native Update, reconciles and validates the artifacts before applying the change, and updates the affected evidence

#### Scenario: Change of requirement not yet approved
- **WHEN** the proposed amendment changes a requirement and the person responsible has not yet approved it.
- **THEN** the affected action is suspended until the decision, without editing the requirement or implementing the new behavior.

### Requirement: Proportionate judgment during implementation
The `develop` delivery session SHALL load `engineering-judgment` before the Native Apply and use the approved scope and system evidence to decide which scenarios to handle. Guidance MUST preserve mandatory checks and native flow without creating another routine step or approval.

#### Scenario: Concrete requirement or risk of change
- **WHEN** a scenario is required by the accepted or can break a supported behavior in the affected flow
- **THEN** the agent uses the smallest solution and checks the affected behavior

#### Scenario: Independent improvement
- **WHEN** the agent finds a concrete improvement that the delivery can delay safely
- **THEN** records the opportunity in the existing handoff as the incremental delivery policy and continues the work

#### Scenario: Speculative scenario
- **WHEN** a hypothesis depends on conditions without evidence in the current flow and outside the approved scope.
- **THEN** the agent follows without adding code, test or backlog item for this hypothesis
