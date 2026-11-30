# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: Native lifecycle without duplicate gates
`develop` SHALL select and supervise the work; the main session MUST NOT explore or implement. Two distinct and sequential native sessions SHALL plan and deliver at the same isolated checkout, with transfer of possession, OpenSpec artifacts and minimum context. The first worker finishes before the second; the flow MUST reexplore only material changes and validate the exact pin before Apply, without routine human approval.

#### Scenario: Full issue or recovered planning
- **WHEN** an issue has complete requirements or validated existing proposal compatible
- **THEN** the first session runs Explore, `solution-review` and Propose where needed, or recovers the proven planning; delivers the validated pin and finishes without separate audit/ready, second mandatory exploration or duplicate plan
- **AND** the second session starts in a new context, checks the checkout, possession and the same pin, performs Apply, checks, Verify according to politics and Archive, calls `update-changelog` and conducts the PR, feedback, CI and authorized merge

#### Scenario: Material change
- **WHEN** new evidence alters behavior, authorization, data or validated contract
- **THEN** only the affected action stops, the proposal is reviewed and validated again, and unresolved material decisions are escalated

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
