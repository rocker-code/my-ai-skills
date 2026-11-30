# Design

## Context

Ver proposal.md (Why). Estado em `main@5825a9c`:

- `protocol/WORKTREES.md` defines registry, lock, atomicity, lifecycle `RESERVED → ACTIVE → WAITING / HANDOFF → RETAINED / CLEANUP_ELIGIBLE → REMOVED` and prohibition of taking possession by age; no script implements this.
- Existing helper pattern: executable without extension + brother Python module (`scripts/workflow-event` imports `scripts/workflow_metrics.py` via `sys.path.insert`). This import is the origin of `scripts/__pycache__/workflow_metrics.cpython-314.pyc` (reproduced). Tests use `unittest` with `sys.path` pointing to `scripts/`. `workflow-event` valid `run_id`/`worker_id` with `SAFE_ID = ^[A-Za-z0-9][A-Za-z0-9._:-]{0,99}$`.
- `scripts/sync-plugin` copies a fixed list of helpers (`for helper in …`) to `plugins/my-ai-skills/scripts/` and embute `protocol/WORKTREES.md` to `skills/{milestone-orchestrator,milestone-progress,implement-issue,apply-issue,prepare-pr,github-resolution,address-pr-review}/references/`.
- `skills/update-main/SKILL.md` Step 2 to any untraceable.
- There is no `.gitignore` or CI in `.github/`; the local gate is `python3 -m unittest discover -s tests`.
- Lot Rulings #31–#35 (serialized order #35 → #31 → #32 → #33 → #34): R1 — `worktree_registry.py` owns the canonical code state fingerprint and #31 imports it; R5 — local data in `<git-common-dir>/ai-workflow/`; R6 — every new helper turns off bytecode and enters the bytecode test; R9 — #35 owns the "Worktree lifecycle" section of the skills.

## Goals / Non-Goals

**Goals:**
- Operationalize the contract already written in WORKTREES, without concurrent protocol.
- Post a stable API code state reusable by #31/#32.
- Executable proof of T1–T5 scenarios in temporary Git repositories, including creation failure, loss of registry with live writer and refused cleaning.
- Integration of skills by reference to concrete commands, keeping the text short.

**Non-Goals:**
- Create, move or remove workstrees (continues with `git worktree add/remove` by the coordinator; housekeeping unchanged).
- Test evidence recording (#31), execution/progress status (#32), configuration preflight (#33), hypothesis log (#34).
- Prevent agents that do not use the protocol; environmental protection/sandbox (Docker, DB) beyond the `sandbox` field already foreseen.
- Lock on Windows/without `fcntl` (closed, documented failure).

## Decisions

### D1. Module + CLI fine and API public code state
`scripts/worktree_registry.py` (logic and **API] stable public** imported by the tests, by `workflow_evidence.py` of #31 and consulted by #32) and `scripts/worktree-reservation` (argparse). CLI defines `sys.dont_write_bytecode = True` before importing the module. Rejected alternative: single file without extension — would prevent the import of the canonical fingerprint by #31 (R1).

API public, documented in the module docstring and in WORKTREES "Reservation helper" as **canonical code state Fingerprint**. Uncompatible calculation change requires new version in digest; names and fields below do not change without new version:

```python
FINGERPRINT_VERSION = "v1"
SAFE_ID: re.Pattern                        # idêntico ao SAFE_ID de scripts/workflow-event
KNOWN_GENERATED_PATTERNS: tuple[str, ...]  # ("__pycache__/", "*.pyc", "*.pyo")

def is_known_generated(rel_path: str) -> bool
def code_state(checkout, *, exclude_paths=(), include_ignored=()) -> CodeState
def drift_report(baseline: CodeState | dict, current: CodeState, *, checkout) -> dict | None

@dataclass(frozen=True)
class IndexEntry:
    stage: int           # 0 normal; 1/2/3 em conflito
    mode: str            # modo Git do índice (ex.: 100644, 100755, 120000)
    oid: str             # blob do índice (git ls-files --stage -z)

@dataclass(frozen=True)
class PathEntry:
    path: str            # relativo à raiz do checkout, separador "/"
    status: str          # XY de `git status --porcelain=v1`; "??" não rastreado; "!!" ignorado declarado
    sha256: str | None   # conteúdo atual na working tree; None quando deleted
    deleted: bool
    index: tuple[IndexEntry, ...]  # ordenado por stage; vazio para não rastreados/ignorados

@dataclass(frozen=True)
class CodeState:
    head: str | None              # None em repositório sem commits
    digest: str                   # "sha256:v1:<64 hex>"
    entries: tuple[PathEntry, ...]  # ordenado por path
    generated: tuple[str, ...]    # gerados conhecidos vistos (fora do digest)
    def to_json(self) -> dict     # {"head","digest","entries":[{path,status,sha256,deleted,index:[{stage,mode,oid}]}],"generated"}
```

- `exclude_paths` (relative globs) removes input and digest paths (e.g. #31 reports recorded within checkout).
- `include_ignored` (relative paths/globs) includes ignored files **declared** (e.g. `app/etc/env.php`) with status `!!`; ignored undeclared never enter.
- Known generations never enter the digest; they appear in `generated`.
- For each changed path, `git ls-files --stage -z` provides blobs and index modes, including conflict stages; `status` and `sha256` represent the working tree. Change in blob or staged mode while XY and working tree remain equal **muda** digest. Untraceable/ignored declared have `index=[]`; symlinks are hashed by the target without segui-los. Sampling between Git calls is not atomic against external writers (documented limit).
- Digest = JSON canonical sha256 (`sort_keys=True`, compact separators, UTF-8) of `{"v":"v1","head":…,"entries":[…]}` (including `index`), prefixed `sha256:v1:`. It is not `git diff HEAD --binary` hash: consumers need individual paths to invalidate only the affected evidence.

### D2. Esquema do registry (`schema_version: 1`)
```json
{"schema_version": 1, "repository": {"remote": "<origin url normalizada>", "common_dir": "<abs>"},
 "entries": [{"path": "<abs realpath>", "issue_url": "...", "branch": "...", "base_sha": "...",
   "proposal_sha": null, "pr_url": null, "pr_head": null,
   "owner": {"session": "<worker_id>", "run": "<run_id>", "stage": "planning|apply|correction|...", "host": "...", "pid": null},
    "state": "RESERVED|ACTIVE|WAITING|HANDOFF|RETAINED|CLEANUP_ELIGIBLE|RECOVERY_REQUIRED|REMOVED",
    "sandbox": null, "baseline": {"head": "...", "digest": "sha256:v1:...", "entries": []}, "drift": null,
    "recovery": null,
   "last_verified_at": "<UTC ISO>", "verified_for": {"session": "...", "digest": "sha256:v1:..."},
    "generated_provenance": [{"path": "<rel>", "sha256": "<64 hex>", "dev": 0, "ino": 0,
      "uid": 0, "mode": 0, "size": 0, "mtime_ns": 0, "ctime_ns": 0,
      "execution_ref": "<opaque random id>", "session": "...", "run": "..."}],
    "history": [{"at": "...", "event": "...", "session": "...", "detail": {}}]}]}
```
- Input key = absolute real path. `baseline` = `CodeState.to_json()` without `generated`.
- `owner` is `null` without registered writer (`WAITING`, `RETAINED`, `CLEANUP_ELIGIBLE`, `REMOVED`, rebuilt input. In `RECOVERY_REQUIRED`, `owner=null` means **unknown possession**, no writer absence; no reserve command/verify/checkpoint/handoff/release/cleaning applied can treat this state as free. `recovery` records cause (missing/incomplete entry), previous recoverable identity or `unknown` and digest of the observed inventory; the reconstructed baseline is only observation, not checkpoint assigned to the owner.
- `--session`/`--run` follow `worker_id`/`run_id` conventions of `workflow-event` and the same validation `SAFE_ID` (exit 2 if invalid), to #32 relate owner and stage events without mapping layer.
- `owner.pid` is only filled in by `--owner-pid` explicit (D5/S2).
- `baseline=null` and `verified_for=null` in `RESERVED` before creation; `verified_for` is `null` up to `verify` bem-sucedido for the current owner/baseline. `verify` persists this receipt and `last_verified_at` under lock; `checkpoint`, owner change and accepted drift invalidate it. It is not proof that no external writing occurred after verification.
- Optional fields (`proposal_sha`, `pr_*`, `sandbox`) updateable by `--set key=value`. `history` limited to the last 50 entries.
- `generated_provenance` is optional for compatibility with previous registry, limited to 256 files per input, one log per path; contains only relative path, full content hash, `lstat` (dev/ino/uid/mode/size/mtime_ns/ctime_ns), session/run and random execution reference. It does not store command, arguments, environment, stdout/stderr or content. If it exceeds the limit, it fails without saving partial provenance. Owner change (`handoff`, `release`, `takeover`), recovery and acceptance of drift invalidate the records; absence/loss of registry does not rebuild them from the name/header.
- Entry without mandatory fields = incomplete → only `reconcile` notices it in `RECOVERY_REQUIRED`, preserving recoverable data and without claiming the owner's termination.
- An issue has at most a non- `REMOVED` entry: `reserve` of the same `issue_url` path fails with exit 3 and points the existing path (one branch/worktree per issue). Absence of the registry file does not equal free checkout: `reserve` of pre-existing checkout without entry goes into recovery and refusal possession; only the activation of `RESERVED` recorded before creation can grant it directly.

### D3. Lock and atomity
Locking: use `fcntl.flock(LOCK_EX | LOCK_NB)` on `<common>/ai-workflow/worktrees.lock` with retries until `--lock-timeout` expires (default 10 s). An error from `fcntl` yields exit code 5. Writing uses a temporary file in the same directory, `fsync`, then `os.replace`. Every mutating command rereads the registry under lock (natural compare-and-swap) and recomputes `code_state()` for the **existing** checkout before deciding. `--planned`, `cancel-planned`, and `mark-removed` use only the anchor and inventory and never run Git at a missing destination. `clean-generated --apply` revalidates under the same lock immediately before each removal (D7e). A `mkdir` or exclusive file lock can be orphaned after a crash, inviting takeover based on age. The kernel releases `flock` when the process terminates.

### D4. Drift and read-only inspection
- Drift = current `head` ? `baseline.head` or current `digest` ? `baseline.digest`, calculated for **any** input based, with or without owner; in `RECOVERY_REQUIRED`, even a comparison without drift does not release possession, and the recovery conflict prevails over the accepted drift flow.
- `drift_report()` has stable keys: `head_before`, `head_after`, `commits` (`git log --format=%H old..new` when both exist), `diverged` (bool, `old` not ancestral from `new` when both exist), `committed_paths` (`git diff --name-only old new` when both exist), `changed_paths` (paths whose `status`/`sha256`/`deleted`/**`index`** differs between baselines), `detected_at` without comparable HEAD, empty lists and `diverged=false`, preserving `changed_paths`.
- With drift, the input receives `drift` persisted; `verify`, `checkpoint`, `handoff` and `reserve` fail with exit 4 and the report until accepted explicit (D5). The report by path is the basis for invalidating only the evidence achieved (consumed by #31; here only issued).
- **Checkpoint is not verify:** `verify` compares state observed with baseline and persists drift if different; if equal, records `verified_for` and schedule. `verify` bem-sucedidoThe owner can write and call `checkpoint` to record the new state, provided that the same owner/identity remains, `verified_for` matches baseline session/digest still registered and there is no drift **previously detected and persisted**. Checkpoint does not compare the new digest to the previous as a blocking condition — this would block writing itself. `handoff`/`release` require current status equal to the last checkpoint, besides absence of persistent drift; `release` does not absorb changes in the act. There is no technical proof of concurrent change authorship between `verify` e `checkpoint`: it can be assigned operationally to the owner in this window; document and tests should not assert impossible certainty. `verify`/`release` who has already detected drift is never healed by `checkpoint`; requires explicit acceptance with motive.
- **No index lock:** every Git reading of the helper (`status`, `ls-files`, `log`, `diff`, `rev-parse`, `merge-base`, `worktree list`, `check-ignore`, `remote get-url` runs as `git --no-optional-locks …` with `GIT_OPTIONAL_LOCKS=0` in the environment, centered on a single function `_git()`. The helper never executes Git command that writes index or refs.

### D5. Commands and output codes
`worktree-reservation <cmd> --path <checkout> [--json]`:

| Command | Efeito |
|---|---|
| `reserve --issue --branch --session --run [--stage] [--base-sha] [--owner-pid N] [--planned --repository EXISTING_CHECKOUT] [--allow-primary] [--accept-external --reason T]` | **New planned entry**: record `RESERVED` before creation; `--repository` points out Git checkout **existing** from the same repository for common dir/remote/lock, without accessing Git at destination; next `reserve` of the same session/run after creation checks path/branch and record baseline `ACTIVE`; another session receives exit 3. **Preexisting checkout without lost entry/registry**: inventory, register `RECOVERY_REQUIRED` without granted possession, returns conflict; It requires a resumption flow. **Entry without owner released normally** (`WAITING`/`RETAINED`): compares baseline; without drift takes over; with exit 4 failure drift, or accepted with `--accept-external --reason` and history. `RECOVERY_REQUIRED` is never released by `--accept-external`. **Same owner**: idempotent (drift continues exit 4). **Another active owner**: exit 3 with owner. `--accept-external` requires `--reason` and only accepts known drift, does not replace identity/possess validation. |
| `cancel-planned --session --run --repository EXISTING_CHECKOUT --reason T` | Safe output when `git worktree add` failed: under lock, only exact owner (session/run) of the input still `RESERVED` can mark `REMOVED` with motive in history; requires nonexistent path **and** missing from inventory `git worktree list --porcelain`. If destination exists, worktree is registered, owner has changed or state has already activated, refusal without erasing anything; treat partial creation manually without `git worktree remove` implied. |
| `verify --session` | It checks path, remote, branch, HEAD, digest and owner; it persists `drift` when it diverges or `verified_for`/`last_verified_at` when it passes. |
| `checkpoint --session [--note]` | After own writing: requires owner/identity, previous check bem-sucedida of the current baseline and absence of persistent drift; record new baseline and time. Current difference is expected, does not block by itself. Window after `verify` is assigned operationally to the owner, without proof of authorship (D4). |
| `handoff --from-session --to-session --run [--stage] [--owner-pid N]` | Requires owner = source and without drift; exchange `owner`, registers `HANDOFF` in `history` and leaves `ACTIVE`. The coordinator only calls `handoff` after the original worker has returned (WORKTREES: "End the planning writer before starting the fresh Apply writer"). |
| `release --session --state WAITING\|RETAINED\|CLEANUP_ELIGIBLE` | Requires baseline equal to the current state and no drift persisted; **not** saves new baseline. If the owner wrote, he must do `checkpoint`; then removes owner and changes state. |
| `mark-removed --repository EXISTING_CHECKOUT` | Only after safe cleanup of WORKTREES, without owner, and missing path in `git worktree list --porcelain`; uses existing checkout as anchor of the common dir/lock and registers `REMOVED`, without removing files or worktree. |
| `reconcile [--session S --accept-external --reason T] [--takeover --session S --run R --expected-owner O --stopped-evidence T --inventory-digest D]` | No flags: rebuilds absent/incomplete Git entry real in `RECOVERY_REQUIRED`, `owner=null`, without touching files, issuing inventory (worktree list, branch/HEAD, state/diff/paths unknown) and digest for review. `--accept-external` allows the owner to accept drift in an intact entry; does not remove recovery block. `--takeover`: requires CAS against known previous owner, or literal `unknown` when lost, reference to evidence **external** of ending reviewed by the coordinator/operator (not enough age/PID missing) and `--inventory-digest` of the revised inventory; remakes inventory under lock and refusal has changed. Also PID previous recorded live in the same host. Only then records evidence and inventory in the history, new baseline and owner `ACTIVE`; does not delete diff. The helper does not authenticate the textual evidence of termination nor can prove non-cooperative agents stop; without checking evidence for manual resolution. |
| `status` / `list` | Read only: current input, `code_state()`, calculated drift, known generated and untraceable unknown. |
| `track-generated --session -- <command> [args ...]` | Opt-in, executes cooperative checkout command with prior checkout, bytecode snapshot before/after, expects its completion/known children, checkpoint of effects and atomic registration of new candidates (D7e); exit not zero/children still active/snapshot or checkpoint fails to generate provenance. Never records args/environment/output. |
| `clean-generated --session [--apply --paths PATH [PATH ...] --reason T]` | List (default) candidates with/without provenance and refusals, without exclusion; `--apply` requires exact selection, motive and owner, revalidated status and registration/file under lock (D7e); without coincident provenance remains only listable, even with valid magic header. |

**PID (S2):** the CLI and the agent shell are ephemeral, so `getpid`/`getppid` do not represent the writer. The helper only registers `pid` when the caller passes `--owner-pid` (runtime/worker long life process). Liveness is **consultative**: serves only to *refuse* takeover when the recorded process is alive in the same host; absence of dead pid or pid never authorizes alone — `--stopped-evidence` is always mandatory.

**Stable `--json` output** (`status`, `verify`, `reserve`, and exit 3/4/6 error body) — minimum keys that #32/orquestrator may consume:
`{"ok": bool, "exit_code": int, "error": str|null, "path", "issue_url", "branch", "state", "owner": {session, run, stage, host, pid}|null, "head", "digest", "drift": <drift_report>|null, "generated_paths": [...], "unknown_untracked_paths": [...], "last_verified_at"}`. `RECOVERY_REQUIRED` appears in `state` even with `owner=null`; the error informs lock and inventory/digest for revision. New keys can be added; listed ones do not change meaning.

Exit: 0 ok · 2 invalid use/ID · 3 ownership conflict · 4 drift · 5 lock unavailable · 6 divergent identity (repo/branch/path/primary) · 7 invalid registry.

### D6. Main checkout and creation order
- Primary = `git rev-parse --git-dir` equal to common dir. `reserve` refusal with exit 6 saved `--allow-primary` (when project instructions allow).
- The helper does not create worktrees, so it respects any location configured by the project.
- Order "inventory → reservation → creation" of WORKTREES: the coordinator does `reserve --planned --repository <checkout-existente>` (state `RESERVED`) before `git worktree add`, and `reserve` again after creation (`ACTIVE`). Identity and lock are resolved **exclusively** by existing checkout; `--repository` is required for `--planned` and destination cannot exist. Check branch/path unoccupied in inventory; `git worktree add` also refuses existing path or branch in use. If add fails and destination remains absent and unregistered, the owner does `cancel-planned --reason`; if there was partial creation, stop and inspect without automatically. Reserve preexisting checkout without input requires first explicit recovery, no automatic possession.

### D7. Bytecode and known generated
- (a) `sys.dont_write_bytecode = True` before the brother module import in `scripts/workflow-event`, `scripts/workflow-report` and the new CLI.
- (b) `.gitignore` with `__pycache__/` and `*.py[co]` (covers `tests/__pycache__`, which `unittest` generates when importing test modules and which a helper cannot avoid).
- (c) Validation command documented with `PYTHONDONTWRITEBYTECODE=1`.
- (d) `update-main`: not tracked/ignored that are only generated known are reported and do not block; any other untraced continues to block; if Git refuses to switch/merge because of them, stop and report (without `clean`).
- (e) `track-generated` is **opt-in**, does not follow arbitrary commands executed outside the wrapper. Requires owner `ACTIVE`, identity/baseline without drift and `verified_for` valid under lock before command; snapshot capture of all regular untraced/not staged candidate bytecodes on secure checkout paths (including ignored `--ignored=matching`, without sweeping roots ignored as `.venv/`), with hash completo e `lstat`, before execution. Drops the lock during command and executes it in the supervised process group checkout; waits for the main process and the quiescence of the children known in the group before the subsequent snapshot; if there is child pending within the limited deadline, failure without subsequent snapshot/provenance and informs the to-do, without silently killing the process. Do not accept command to give/scape supervision; there is no technical guarantee to detect any escaped external process. bem-sucedida (`exit 0`); revalidated under owner/identity/receive lock, absence of persistent drift and candidates, and does `checkpoint` current state **before making available** the records, in the same transaction of atomic writing. Preexisting or overwritten files are not registered; only absent ways before and present later with recognized magic header enter into `generated_provenance` (D2), limited to 256 per entry, with no partial result when exceeding. After this checkpoint, a new `verify` is required before `clean-generated --apply` because the previous receipt was invalidated. Command with error, pending children, owner/drift change or snapshot/checkpoint failure leaves candidates without cleaning authorization; effects already occurred require inspection and checkpoint/ manual reconciliation as D4. Even a cooperative execution does not prove that an external agent did not create the file during the window.
- `clean-generated` enumerates files with `git --no-optional-locks status --porcelain=v1 -z --untracked-files=all --ignored=matching`. A `generated` classification based on the name is inventory only, **not** permission to delete. Listing distinguishes candidates tracked for the execution from rejected candidates, with reasons for missing records, changes, and unsafe paths. `--apply` requires exact `--paths` and a nonempty `--reason`. Under one lock, repeat `verify` against the baseline for ownership, identity, HEAD, and digest, reject existing or new drift, and require `verified_for` for the current owner and baseline. Re-enumerate the selection and require each path's `generated_provenance` record from the current owner session and run, with a matching full hash and all metadata. Reopen each regular file without following links and compare `fstat` and the hash to the record immediately before `unlink`. The `importlib.util.MAGIC_NUMBER` format adds a check and never replaces the record. Use `git check-ignore` to avoid sweeping `.venv/`, `node_modules/`, and similar paths. Restrict paths to the checkout and exclude symlinks in the file or its ancestors. After removing the file, remove its record under lock. A partial failure does not reauthorize a missing or altered candidate. Remove only `__pycache__` directories proven empty after these removals. Do not recurse, follow symlinks, or remove unknown files. The lock and revalidation cannot prevent a non-cooperative external writer from replacing bytes immediately before `unlink`.
- (f) R6: `test_helpers_do_not_write_bytecode` reads the list of `scripts/sync-plugin` helpers (Lasso `for helper in …` and lines `install … scripts/<nome>`), executes with `--help` each whose shebang is Python, in a temporary copy of `scripts/` without `PYTHONDONTWRITEBYTECODE`, and states absence of `__pycache__`. Helpers added by #31/#33/#34 become covered without editing the test.

### D8. Integration in skills
- An additional sentence in the paragraph "Worktree lifecycle" of `milestone-orchestrator`, `implement-issue`, `apply-issue`, `prepare-pr`, `github-resolution`, `address-pr-review`: when the helper is installed, use `reserve`/`verify` before mutating, `checkpoint` after own writing, `handoff` between sessions; drift suspends the mutation until accepted registered; without helper, follow the protocol manually and report.
- `milestone-orchestrator`: uses `reserve --planned` before creating worktree, `cancel-planned` if add fails without creating destination, and calls `handoff` upon dispatch Apply/correction, after the previous worker has returned; registry loss requires recovery with evidence and inventory, not `reserve` direct.
- `milestone-progress` (N1): can use `status`/`list --json` read only for the worktree table; never mutate.
- Details remain in `protocol/WORKTREES.md` (new subsection "Reservation helper"), propagated by `sync-plugin`.

### Requirement matrix → code → test (TEST_STRATEGY)

| ID | Scenery | Criterion/risk | Camada | Code | Test (new in `tests/test_worktree_reservation.py`) |
|---|---|---|---|---|---|
| T1 | Two sessions book the same checkout | AC1 exclusivity; competition | Helper + real processes + temporary Git | `reserve`, D3 | `test_concurrent_reserve_grants_single_owner` (N subprocesses with barrier; 1 exit 0, other exit 3) |
| T1b | Lock withheld | Fail closed | Helper | D3 | `test_lock_timeout_leaves_registry_unchanged` (exit 5, bytes equal) |
| T1c | Reserve planned before creation; same issue on another path; add fails | Lifecycle `RESERVED`; one worktree per issue; cancellation without exclusion | Helper | `reserve --planned --repository`, `cancel-planned`, D2/D6 | `test_planned_reservation_then_activate_and_single_path_per_issue`; `test_cancel_planned_requires_same_owner_absent_destination_and_reason` (without `--repository` exit 2; add missing destination failure → `REMOVED`; created/registered path or other owner → refuses without touching files) |
| T2 | Registry lost/incomplete during live writer, resume | AC2/AC5 preservation; zero owner does not grant possession | Helper + processo worker vivo | `reconcile`, `reserve`, takeover | `test_reconcile_recovery_required_blocks_active_worker` (missing registry, live writer without PID registered, `reserve`/`accept-external` refused and diff intact); `test_takeover_requires_expected_owner_evidence_and_inventory_digest` (includes obsolete inventory, `unknown` absence of evidence and age); `test_takeover_refused_when_owner_pid_alive` (PID explicit still alive); `test_incomplete_entry_requires_recovery` |
| T3 | An external commit changes HEAD in an owned checkout | AC3 detection before mutation | Helper | `verify`/`checkpoint`, D4 | `test_external_commit_blocks_until_accept_external` (exit 4, `commits`/`committed_paths`; checkpoint refused; accept restores); `test_own_checkpoint_is_not_drift` (verify → own writing → checkpoint → verify); `test_detected_drift_cannot_be_checkpointed` |
| T3a | Written after checkpoint and release | Baseline of the last checkpoint, no implicit absorption | Helper | `release`, D4/D5 | `test_release_requires_checkpoint_after_owner_write` (fixture A: verify → escrita → release exit 4, drift persistido, checkpoint rejected; fixture B: verify → escrita → checkpoint → release passa) |
| T3b | `release WAITING` → commit/external edition → `reserve` by new session | AC3 in unowned entry (M1) | Helper | `reserve` existing, D4/D5 | `test_reserve_after_release_detects_external_change` (exit 4 with report; without `--accept-external` does not take; with accepted takes and registers in `history`) |
| T3c | API canonical state of code | R1 contract for #31; individual paths, index | Unit + Temporary Git | `code_state`, `drift_report`, `is_known_generated` | `test_code_state_entries_digest_and_options` (digest `sha256:v1:`, path entry with sha256/deleted/index, `exclude_paths`, `include_ignored`, generated outside the digest); `test_index_blob_and_mode_change_with_same_xy_and_worktree_changes_digest` (includes `changed_paths`) |
| T4 | pycache + unknown file + diff + `.venv` ignored | AC4/AC5; preserve valid user bytecode; name/header does not prove origin | Helper + co-operative command in temporary Git | `track-generated`, classification, `clean-generated` D7e | `test_track_generated_only_new_owned_command_output` (preserves preexisting or manually generated valid bytecode even if selected, and opt-in execution records a new candidate with hash, metadata, and reference without arguments, including tracked effects in the checkpoint); `test_clean_generated_requires_provenance_selection_and_reason` (removes only the identical registered candidate and preserves unknown, differing, and `.venv` files); `test_track_generated_failure_or_pending_children_records_nothing` (exit code != 0, an active child, or a snapshot failure does not permit cleanup); `test_clean_apply_rechecks_verify_and_drift_under_lock` (existing or new drift, a missing receipt, or an owner change prevents removal); `test_clean_refuses_symlink_changed_content_or_metadata` (includes tampered content with valid magic and the same length); `test_generated_files_do_not_cause_drift`; `test_clean_requires_owner` |
| T4b | Helpers do not create bytecode | AC4; R6 | Sub-process without `PYTHONDONTWRITEBYTECODE` on copy of `scripts/` | D7a/D7f | `test_helpers_do_not_write_bytecode` (itera helpers Python de `sync-plugin`) |
| T5 | Planning Transfers to Apply | AC2 Transfer | Simulation orchestration | `handoff` | `test_handoff_planning_to_apply_keeps_checkout_and_revokes_previous` |
| T6 | Different branch/remote; main checkout; invalid ID | AC7 conventions; identity; S3 | Helper | `verify`, D2/D6 | `test_identity_mismatch_primary_refusal_and_safe_ids` (includes `SAFE_ID` equal to `workflow-event`) |
| T7 | Registry corrupted | Integridade | Unit | loader D2 | `test_corrupt_registry_refuses_mutation` |
| T8 | Inspection without index lock | S4; do not lock `git add` the owner | Unit | `_git()` D4 | `test_git_inspection_uses_no_optional_locks` (checks argv/env of all wrapper calls) |
| T9 | Contrato JSON | S3 consumption per #32 | Helper | D5 | minimum key inserts in T1/T3/T3b (without separate test) |
| AC6 | Limits with external agents | Documentation | Doc check | `protocol/WORKTREES.md` | Review of diff + presence of section after `sync-plugin` |
| Dist | Synchronized copies | Distribution | Check | `sync-plugin` | `scripts/sync-plugin && git status --porcelain` no difference after commit |

Existing tests reused: `tests/test_workflow_metrics.py` remains unchanged and must continue passing (regression of lines `dont_write_bytecode`).

### Expected files

Criados: `scripts/worktree-reservation` (0755), `scripts/worktree_registry.py`, `tests/test_worktree_reservation.py`, `.gitignore`.
Alterados: `scripts/workflow-event`, `scripts/workflow-report`, `scripts/sync-plugin`, `protocol/WORKTREES.md`, `skills/milestone-orchestrator/SKILL.md`, `skills/milestone-progress/SKILL.md`, `skills/implement-issue/SKILL.md`, `skills/apply-issue/SKILL.md`, `skills/prepare-pr/SKILL.md`, `skills/github-resolution/SKILL.md`, `skills/address-pr-review/SKILL.md`, `skills/update-main/SKILL.md`, `skills/update-ai-workflow/SKILL.md`, `README.md`, `README.en.md`.
Regenerated by `scripts/sync-plugin` (do not edit by hand): `skills/*/references/WORKTREES.md` and `plugins/my-ai-skills/{skills,protocol,scripts}/**` corresponding.
OpenSpec: `openspec/changes/issue-35-checkout-write-reservation/**` (archive → `openspec/specs/checkout-write-reservation/spec.md`).

## Risks / Trade-offs

- [TOCTOU between `verify` and mutation; non-cooperative external agents] → documented as limit; detection at next check/checkpoint/reserve; short window because `verify` precedes each mutation.
- [External writing between `verify` and `checkpoint` indistinguishable writing of its own] → operational attribution only, does not prove authorship; window mitigated by checkpoint immediately after the mutation itself, without promise of infallible detection.
- [External change while checkout is no owner] → `release` requires the baseline already updated by checkpoint, without recording a new one; `reserve` compares with it (M1). Nothing is absorbed without `--accept-external` registered.
- [Registry lost while old writer still acts] → state `RECOVERY_REQUIRED`, including without PID; helper does not authenticate external end evidence. Coordinator/operator must confirm stop and review inventory; without this does not resume. Even after resuming, non-cooperative agents can write.
- [Partial failure of `git worktree add`] → `cancel-planned` only when destination absent and not entered in Git inventory; otherwise manual intervention without erasing worktree/diff.
- [Bytecode valid created by the user, false positive in the observation window or concurrent exchange] → only new file observed in cooperative execution opt-in, with persistent record of hash/metadata and check under lock, can be removed; magic header alone never authorizes. There is no proof against non-cooperative external writer between snapshots or in the final interval until `unlink`; no coincident record, refuse and preserve.
- [`pid` ephemeral/reused/different host] → only registered by `--owner-pid`; used only to **refuse** takeover; never authorizes alone.
- [Change in API canonical break #31] → frozen D1 names/fields; change of calculation requires `FINGERPRINT_VERSION` new; T3c protects the contract.
- [Expensive Fingerprint in large checkouts] → Only changed/untraced paths are read; acceptable for workflow repositories.
- [Overlay with #31/#32 in `workflow-event`/`workflow-report`, `sync-plugin`, README and skills] → change restricted to a line before import; disjoint sections according to R9; serialized implementation (#35 first); copies regenerated by `sync-plugin`, never merged by hand.
- [`fcntl` absent] → exit 5 and manual orientation, consistent with "do not dispatch concurrent writer".

## Migration Plan

Additive. Registry is created on demand on `<git-common-dir>/ai-workflow/`; existing checkouts without input are rebuilt by `reconcile` in `RECOVERY_REQUIRED`, not free to reserve. Rollback: disable the helper and follow the manual coordination of WORKTREES; preserve registry and recovery entries so as not to lose evidence of possession/state during reverse migration.
