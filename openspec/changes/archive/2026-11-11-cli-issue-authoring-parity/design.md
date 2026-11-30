# Design

## Context

See proposal.md. Review inspected: ebb58afb6b07ac17a39ad9aa89d17b15eed0c34e. create-issue does not exist; refine-issue is generic; the detailed protocol is Web. The global installer lists skills with SKILL.md, without fixed list.

## Goals / Non-Goals

Forward creation/refining CLI to the existing quality source. Do not change the Web, migrate installations, modify #451/#445 or perform features of the produced issues.

## Decisions

Add create-issue exclusive CLI for discovery by natural requests. In refine-issue, add only conditional forwarding CLI, preserving your Web path.

Reuse CHATGPT_WEB_ISSUES.md without editing your text. CLI entries state that they apply their authorship/template rules and that the web label does not prohibit this use; they do not invoke chatgpt-web-* nor assume Web connector. This avoids doubling and letting two templates diverge. References are generated with the existing mechanism.

## Risks / Trade-offs

- Protocol text mentions Web → CLI input explicitly clarifies the adaptation of runtime and the maintenance of execution barriers.
- Discovery varies by agent → explicit description with natural requests; no promise of actual execution in OpenCode not available in this environment.

## Migration Plan

After merge, explicit package update and new agent session make the entry available. No user computer update occurs in this PR. Reverting the files restores the previous behavior.

## Verification

Plan validated strictly in the review 187cc7d before implementation; local review without new architecture decision.

| Requisito | Implementation | Evidence |
| --- | --- | --- |
| Authorship and refinement CLI | create-issue and CLI block of refine-issue | Independent evaluation with request for migration generated abstract, evidence/limitations, behavior, Mermaid, criteria, table with layer and non-objectives; nothing published |
| Web Preservation and Execution | Restricted forward to CLI and backlog limit | Empty diff against ebb58af for Web skills and Web/visual protocols; inspection of execution limits |
| Portable references | sync-skill-references and entries in the existing test | 3 distribution tests passed, including equality with sources and idempotence; links of solved entries |
| Global distribution | Existing automatic discovery | 26 installation tests: 24 passed, 2 jumps; 7 launcher tests passed |

The global suite initially had two failures because it inherited XDG_STATE_HOME from the environment, while its fixtures use ~/.agents. Reexecution with `env -u XDG_STATE_HOME` passed; there was no product/test change to hide the problem. No real OpenCode session or local user migration was performed. In the evaluation link was identified for local review only; the input now requires checking remote presence before using commit links.
