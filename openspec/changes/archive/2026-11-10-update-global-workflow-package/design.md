# Design

## Context

No commit base `a722f4c4894e62ba50ff9dd0921d7f03d87664d0`, `scripts/install-global` accepts `--revision` complete and only `--agent opencode`; prepares `versions/<SHA>/{skills,protocol,templates,scripts}`, validates bytes/modes via `manifest.json`, checks the previous `active` against Git and points `active` to the new revision after preparing orientation/links. `tests/test_global_install.py` already uses HOME, Git source and simulated disposable faults. `README.md` and `README.en.md` publish bootstrap with SHA and digest independent of input; `update-ai-workflow` still prescribes `npx skills add` and copies `.ai-workflow`. The personal plugin is not source (#52).

## Goals / Non-Goals

**Goals:** An execution uses an approved revision and has accurate report for package, legacy global skills and visible local copies; maintains front hand/customized files when failure; preserves installation contracts #50.

**Non-Goals:** Discover/rewrite all repositories, delete custom copies, update runtimes or existing OpenSpec, use `npx skills update`, update without request or publish a version service.

## Decisions

### Reuse the verified #50 entry, do not execute it from `active`

The public command will continue to download the unchangeable commit entry and confer the SHA-256 **literal published independently** prior to `python3`; the argument `--revision` is fixed snapshot-alvo in the same command. Do not execute `/active/scripts/install-global` directly: the local manifest is not a root of trust and could be self-declared after tampering. For new version of the input, jointly update the SHA bootstrap and its literal digest in the READMEs after review; do not derive the digest from the same download or use `main` como URL script. Person approves one SHA Git complete as target (possibly discovered in `main` on natural request), not a changeable string `latest`; `git fetch`/`fsck` and equality of SHA validate the objects, but **no** attest that arbitrary commit code is safe. `--source` test never enters public recipe. Rejected alternatives: download by `main` and hash supplied together (without trust anchor), direct execution of the local asset (adulteration), upgrade by skill.sh package (dispersed components).

### Make updating an installer extension

Preserve the API `--agent opencode --revision <SHA>` and existing facilities. Under the current lock, inspect `active` and old manifest, check each property item and origin via old Git snapshot, then prepare/validate new version. Compare lists of skills to add links only if the destination is empty and remove only links whose target is exactly the managed one; conflicts from another source block without replacement. Change only the pointer `active` by atomic rename after preparations, with loopback of links/guided if something fails before; never mix files from the two versions in the published directory. The pointer is atomic, not a filesystem transaction over `AGENTS.md` and all symlinks: document transient windows and revaliate the final state under lock; competing consumers can observe different versions between two readings, but each complete version is consistent. Do not delete old versions or unknown artifacts. If post-troque failure is introduced, treat it explicitly with safe restoration of the pointer or report without actual success.

Before assuming that a busy OpenCode global path is managed, inventory `${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills/` and accessible metadata from `skills.sh` (such as lists/lockfiles of the manager), without executing `npx skills update`. For each relevant entry, compare registered origin, verifiable official revision/baseline and current hashes/content, in addition to the type and destination of the link; only the coincidence of the name does not establish property. Legacy of another origin, changed or no baseline remains intact and blocks collision; inform the exact path and safe action for the operator. An identical and proven entry managed by `skills.sh` does not automatically become our link: display migration by explicitly authorized paths, with backup/rollback preservation; without authorization, keep the entry and report lock. Non-conflicting entries are untouched. Rejective: replace preexisting global skill directories when publishing the new snapshot.

### Reporting states for evidence, not intent

Capture SHA previously validated (or `none`), SHA requested and SHA read from `active/manifest.json` at the end, supported agent, items added/removed and pending. `updated` only when package and managed integration are complete; `already current` when everything is identical; `blocked` when no eligible change reaches activation; `partial` when the global package is coherent but a explicitly requested local migration remains pending (do not distort the global state). Results PT-BR understandable in CLI and equivalent procedures PT-BR/EN in README; no secret or path of credentials on output.

### Diagnostic by default; local reconciliation only with opt-in delimited

The global package is updated without depending on the inspection of all projects. For natural order with identified current design, or explicit option of limited to a root inspection, **read only** `./.opencode/skills/`, `.ai-workflow/` and applicable instructions of this project without following unknown symlinks. Register type/provenness (managed symlink; file with official baseline confirmed by SHA; modified/without baseline), local precedence over global and recommended action. my-ai-skills” for the Global Package **no** authorizes reconciliation, removal or alteration of files or rules in the current repository, even if the copy is byte-identical; report pending. For local writing require explicit additional permission with project root and delimited list of paths, followed by revalidation of property/baseline and content before the change; only officially identified copies and without local editing are eligible, preserving all the rest. Without authorization or without baseline, leave intact and offer comparison/decision later. Do not declare complete migration when other closed projects or partial installations are eligible. `skills.sh` can shade the global. Legacy installation in the global destination as clone `.git` remains blocked and requires relocation/decision, not substitution. HOME and overwrite all projects (scope and unknown property).

### Skill as router, no parallel installer

`skills/update-ai-workflow/SKILL.md` distinguishes global package from the old local/partial installation; for the global, it solves approved target of `main`, confirms bootstrap/digest existing in README, calls the same input and reports, **without editing the current repository**. If there is only legacy installation, does not guess migration or change partial selection: inventory and asks target/scope definition. Local reconciliation requires distinct project request and paths. On the Web, delivery guidance CLI without claiming local effects. Update PT-BR/EN in parity and keep legacy local installation commands clearly separate from the global flow.

## Risks / Trade-offs

- [Old Bootstrap does not understand future layout] → validate revised entry and publish corresponding SHA/digest; set compatible target; do not teach syntax before checking it.
- [Painter changes while a process already uses old files] → keep `versions/<SHA>` immutable and installed; new session of the agent recommended to reload catalog; without removing previous version.
- [Links added before the switch may be temporarily broken] → order of publication and rollback exercised in tests; do not declare multipath atomity; never publish partial bytes in `active`.
- [SHA Git points out malicious code or unreliable remote source] → require approved revision and digest independent of the input; Git SHA guarantees identity, non-endorship of the code; refuse arbitrary source in the public command.
- [Uncertain local baseline or custom instruction] → inspect without overwrite, clear pending, no `rsync --delete` or repository cleaning.
- [Old Global Skills occupy the OpenCode] namespace → compare metadata `skills.sh` and bytes with verified baseline; blockage and explicit migration path without taking possession by name.
- [Natural request interpreted as authorization to edit project] → diagnostic read-only by default; opt-in additional by root and paths before any local writing.
- [Failure/abortion between multiple path changes] → Simulated failure test at existing points `skills`/`guidance` and at new relevant points, immpotent reentry and recovery diagnosis when rollback cannot be confirmed.

## Migration Plan

1. Evolve input and testing in an isolated HOME; validate what existing #50 installations and legacy manifests still update without recreating unknown directories.
2. Publish actual revenue with literal revision/digest of the revised entry and SHA-explicit target, in PT-BR and EN; no automatic promotion of `main`.
3. In the authorised global request, inventory legacy global skills, perform global update only without unreconciled collisions and check end manifest/links. Diagnosing the identified project **without writing**; only in explicit later root authorization and ways to reconcile proven official and unedited copies. Other projects remain untouched and with pending diagnosis.
4. In error, keep `active` previous and report SHA effectively active; previous version remains available for reinstallation with reliable input. Do not remove clones/copys local without authorization and comparison.
