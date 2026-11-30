# Design

## Context

Material correction **R1**, not new Codex support. Base/PR: `32c2b64225e2d24fbcf1e39ee5d1daf95919662c`, [PR81](https://github.com/rocker-code/my-ai-skills/pull/81), same issue77/branch/worktree. See motivation in `proposal.md`.

- Independent auditor `ses_df99f2ca6ffe8Zsz7iGkJ0OFee`: sole MUST be FIX in `scripts/install-global:384–391`.
- Reproducer `ses_df998c87dffeHmZOFqycX3mDti`: `ev-20261123T031826Z-1962e5f7`, `verified/passed`, `no_required_gate`, and four diagnostic cases. The literal form is blocked. The indented form, `[[ skills . config ]]`, and the inline array are valid TOML with the same false rule and pass. **This proves the defect, not the fix or the required gate.** The verifier returns exit code 3 for the missing gate despite recording `verified/passed`.
- `tests/test_global_install.py:test_codex_custom_paths_config_override_and_root_drift` covers only literal forms by path/name; uses temporary directory, config/auth preservation, root override and drift. Zoom in here and in public tests, without any other test infrastructure.
- `install-global` already requires Python 3.10+, publishes four components including `scripts/` recursive and authentic snapshots/manifesta/ownership. `install.sh` lowers only the standalone entry for temporary file and checks SHA-256 before running; importing neighboring module not available in this bootstrap would be regression.
- Existing anchors: A `e6e1b5c2c7f83bf6efcb3246ee8526afd5f77c8d`, B `651af7167d5800fe5a5378731d8b24be3e3be1d8`. Do not amend or replace your objects.

### Native update versus follow-up

The official local skill `openspec-update-change` only reviews existing artifacts of the active change. `openspec list --json` does not list issu77; `status --change issue-77-native-codex --json` confirms that it is not an active change. CLI offers `new/change/archive`, without reopening operation discovery. `skills/openspec-workflow/SKILL.md` forbids rewrite archived history to hide changed requirement.

So this correction uses official and scaffolded proposition `issue-77-codex-toml-r1` related to `openspec/changes/archive/2026-11-23-issue-77-native-codex/`. It does not move/disarch or edit that directory; it does not duplicate issue, PR or worktree. Deltas add accuracy to the current diagnostic/distribution requirements, without recopying the entire previous contract. Apply/Verify/Archive futures are native in this follow-up.

## Goals / Non-Goals

**Goals:** interpret TOML for real, eliminate syntactic bypass R1 and preserve minimum Python, configuration/credentials, integrity and rollback. Make explicit the new production dependency and its distribution chain for independent review.

**Non-Goals:** parser propria, API/experimental service Codex, `pip`/venv/package installation in the user environment, dependency framework, new selection/merge policy, fusion of all layers of Codex configuration, runtime/smoke fixture change or unaffected T1-T11 contracts.

## Decisions

### D1 — Tomli pure upstream embedded Python, an implementation in all supported Pythons

Choose: **Tomli 2.5.0**, without changes in grammar/upstream code, used for this reading in **all Python 3.10+**. Do not select `tomli` from the environment. It is not necessary to maintain two stdlib/fallback paths: the dependency already needs to track bootstrap 3.10, and a single parser eliminates differences in version TOML between interpreters.

Official search in 23/11/2026:
- [`tomllib`](https://docs.python.org/3/library/tomllib.html) only exists since 3.11; supports TOML 1.0 to Python 3.14 and 1.1 since 3.15.
- [Tomli README 2.5.0](https://raw.githubusercontent.com/hukkin/tomli/2.5.0/README.md): parser complete, pure Python, zero runtime dependencies; `load/loads` return basic types; explicit TOML error. Versions 2.4+ interpret TOML 1.1, including 1.0.
- [Metadas da release PyPI](https://pypi.org/pypi/tomli/2.5.0/json): `requires-python >=3.8`, MIT, 17.662 bytes sdist. The version is compatible with 3.10, without binary wheel or build.
- [Release changelog](https://raw.githubusercontent.com/hukkin/tomli/2.5.0/CHANGELOG.md): includes recent key/ring limit fixes; do not choose old version just to avoid support 1.1.

Alternatives:
- `tomllib` only: break 3.10; rejected.
- `tomllib` + fallback Tomli: viable, but duplicates paths/tests and accepts different grammars according to Python; does not reduce the dependency that needs to be already embedded; rejected for this small integration.
- Experimental codex `app-server` for parseated config: couple installation to API/service and additional production capacities; rejected.
- `pip`, `tomlkit`/another environment library or parser download on each installation: extra unnecessary cost/configuration/trust; rejected.
- enlarge regex or write subset parser: maintains bypass and assumes grammar maintenance; rejected.

This does not state that the installer validates the entire native codex schema or makes it compatible with syntax that runtime itself does not accept. It only uses a complete and stable grammar for the already existing configuration diagnosis.

### D2 — Exact provenance and license

Chosen artifact:

```text
Upstream: https://github.com/hukkin/tomli
Version: 2.5.0
Git commit of annotated tag 2.5.0: a2a578949199336ebc3884eeba4aede87da41ef2
Source URL: https://files.pythonhosted.org/packages/b0/78/9ad63712633ed3ab5cc1a648d863d7e7da371e9425e209555a0fe711b695/tomli-2.5.0.tar.gz
Source SHA-256: 264507556cd8b8c8e7c6ee037cdf443a463f03f4c958e57195e3d369711b8ff6
License: MIT
Copyright: (c) 2021 Taneli Hukkinen
License SHA-256: b80816b0d530b8accb4c2211783790984a6e3b61922c2b5ee92f3372ab2742fe
```

The planner read the sdist in memory, checked its published digest, license, metadata and imports, without running it or saving dependency on production. Compared the six files below to the bytes obtained from **commit Git immutable** above; all hashes coincided:

| SDIST file under `tomli-2.5.0/` | SHA-256 |
|---|---|
| `src/tomli/__init__.py` | `7182927b251660b7d649eec79e0dcaf03a59973793400990a693d9f6f8b73eca` |
| `src/tomli/_parser.py` | `3e782f1bc85639ecef630ae686df3d849f2bedd2e9c987d8f5109a5a154df131` |
| `src/tomli/_re.py` | `a12359fe294523a72112e434d58452a14c9d050affa2417f9927474e4166bfdd` |
| `src/tomli/_types.py` | `f864c6d9552a929c7032ace654ee05ef26ca75d21b027b801d77e65907138b74` |
| `src/tomli/py.typed` | `f0f8f2675695a10a5156fb7bd66bafbaae6a13e8d315990af862c792175e6e67` |
| `LICENSE` | `b80816b0d530b8accb4c2211783790984a6e3b61922c2b5ee92f3372ab2742fe` |

The MIT allows redistribution with preservation of copyright notice and complete license, including disclaimer. The implementation will include the full text as legible comment in the `scripts/install-global` itself and in provenance documentation under `scripts/vendor/TOMLI.md`, with offline instruction to inspect the payload. It is not enough to link the license or add only `MIT` to the changelog. Embedded sandst also contains the license; keep it on standalone and installation.

### D3 — Self-contained Bootstrap and authenticated full bytes

Incorporating **the exact bytes of the sandist pinado** as literal binary encoded deterministically in `scripts/install-global` (e.g. Base85). Do not create parser fork, reconstruct sdist or download runtime dependency. This single payload is a vorized canonical source; do not maintain second parser editable tree.

Loading shall:
1. Decode the literal, check the sdist **size/digest before** decompressing or loading code.
2. Read only the six regular members explicitly listed in D2; validate expected names/types/sizes/hashes. Do not use broad extraction, accept links, absolute paths/`..` or run build/setup/entrypoints from the SDIST.
3. Provide the upstream modules intact in a private temporary directory, by explicit import into the installer's private namespace. Do not import `tomli` from CWD, PYTHONPATH or site-packages, or change `sys.path` global to allow shadowing.
4. Avoid persistent bytecode; release temporary module/resources at the end of inspection, also in failure. No parser/config is posted in HOME, Python environment or shared execution directory.

Loading wrapper only uses stdlib Python 3.10 and does not interpret TOML. Load lazyly only when Codex stream inspects existing config; OpenCode-only does not need to start parser/Codex service. Error in payload or loading turns explicit lock, never fallback for regex, other library or ignored config.

The external hash in B_R1 authenticates **all** the bytes of A_R1, including payload and constants. The internal hash of the sdist fixes provenance and detects corruption, but does not replace external trust: modify payload and internal digest still changes the installer and must be rejected by the external pin. The installed snapshot would inventory the complete bytes of the installer and docs/license by the current mechanisms.

### D4 — Interpret structure, preserve existing guard and fail securely

Replace read/detection only in `inspect_codex()` with full parse of the UTF-8 file in binary mode and object crossing. Recognize table arrays, dotted keys, quoted keys, inline tables, escapes, spaces/indentation and comments as defined by the upstream parser.

Defensively validate the read subset: `skills` when present is table; `skills.config` when present is table array; each relevant rule has selector `name` or `path` string and `enabled`, when present, boolean. Absence of `skills/config` or enabled rule does not create disabling. Incompatible structures in this subset block with reconciliation action; do not attempt to validate/rewrite the rest of schema Codex.

Maintain the current conservative criterion of conflict by canonical name or path components, now applied to **decoded value**, without redesigning path/selection resolution, merging profiles/project/trust or announcing effective runtime config. False canonical rules continue to require explicit reconciliation; the installer does not modify rules to enable them. Comments, literal containing text TOML and rules of other skills are not canonical rules.

Capture read/UTF-8, `TOMLDecodeError`, invalid structure/types and parser limits with delimited message: path + cause class, numerical position when available, never document/line dump, `repr` error or key value. Do not run document hooks/commands, start auth or serialize config.

Run this guard before preparing links/orientation/ownership/activation at the border already used. Do not promise that any temporary directory/preparation cache exists; promises usable previous installation and no published partial managed effect. Test config/auth bytes and modes, active, launcher, links and ownership before/after in the multiagent case. Do not create ledger, new installation schema or change rollback of the other phases.

### D5 — Maintenance and publication A_R1/B_R1

Reliance update is explicit revised work: check unchangeable release, Python minimum, changelog/corrections, license and hashes; replace entire payload with verified upstream bytes, update provenance and regenerate pins; run offline tests. Do not resolve `latest`, install binary wheel, run build script or autoupdate dependency on user HOME.

After correction/relevant tests, create **new** A_R1 containing complete installer and license/provenance. Create later B_R1 pinning SHA complete of A_R1 and SHA-256 literal of `git show A_R1:scripts/install-global`. Update public tests and recipes pt/en, maintaining limited delayer confidence warning obtained from main. Do not amend existing A/B nor use SHA/digest of B_R1, mobile ref or dynamic calculation in bootstrap.

The payload is inside the installer: there is no new graph of downloads/files that the launcher would need to authenticate separately. Tests should prove standalone isolation in temporary file without neighboring modules, external/internal complete chain, preservation of selection and behavior in all three modes. Final integration continues by **merge commit**, preserving old anchors and new reachables; verifying effective public availability before declaring publication.

## Risks / Trade-offs

- [New executable dependency] → small release, complete, no runtime dependencies, pure Python, MIT, upstream code intact; independent review of this mandatory border.
- [Payload encoded makes diff] → exact bytes of the sdist with known digest, file/hashes table, readable license and offline inspection procedure; tests do not depend on download.
- [Extraction/import creates running surface] → hash before reading archive, regular member allowlist, fixed path in private temporary and isolated namespace; never `extractall`/setup or import environment.
- [Python varies grammar] → a Tomli version in 3.10+, with real interpreter test 3.10; do not declare compatibility only by `sys.version_info` mock.
- [Fig error reveals credential] → fixed message/position/way without value text; fixture malformed with sentinel secret must prove absence in stdout/stderr.
- [Guard begins to ignore invalid document] → closed failure and installation/update set test preserving previous state, not just parser unit test.
- [New installer is behind the old pin] → new pair A_R1/B_R1, byte equality tested; final gate invalidates after any commit.

## Migration Plan

1. Do not change actual installation. Fix/test in disposable fixtures with HOME/CODEX_HOME/XDG/PATH isolated, preserving pre-existing `scripts/__pycache__/install-globalcpython-314.pyc`.
2. Do not migrate schema or selection: payload travels in the installer already inventoried; documentation/license under `scripts/` follows existing recursive inventory. Previous versions and unknown files remain untouched.
3. New standalone input uses authenticated payload before diagnosing invalid/guard config keeps previous installation; user explicitly reconciles the document itself without automatic repair.
4. New publisher A_R1/B_R1, Verify/strict/archive of follow-up in the same PR and final suite in HEAD exact clean; check independent review and pins/merge method before delivery. Do not reopen/rewrite previous archive.

## Requirement → Test Risk Matrix

In the planning all the correction tests were PENDING/NOT RUN. The table below records the execution Apply; `ev-20261123T031826Z-1962e5f7` remains historical reproduction, does not approve any line.

| ID | Requirement/risk and consumer | Less planned proof | Status |
|---|---|---|---|
| R1.1 / T8 | `inspect_codex` ignores 3 valid shapes; decoded name/path selector | `test_codex_semantic_spellings_and_non_rule_controls`: four spellings + quoted, name/path and escapes; blocking and bytes/modes | PASS focados `ev-20261123T034454Z-873758bb` |
| R1.2 / T8 | false positive text | same test: absent, missing skills, true, enabled absent, other skill false, comment/string | PASS same focused |
| R1.3 / T7/T8 | parse/reading/scheme/limits, secret/partial effect | `test_codex_invalid_config_preserves_multiagent_update_and_secrets` + erro IO mockado: UTF-8, duplicata/truncamento, tipos/subconjunto, 1 MiB/aninhamento; snapshot de bytes/modos/active/ownership/links/launcher/auth | PASS same focused |
| R1.4 / T1/T2/T3 | standalone/Minimum Python/shadowing | complete groups in Python **3.10.22 real**, without tomli/tomllib environment; standalone/cwd/PYTHONPATH sentries and OpenCode-only | PASS 71/71 `ev-20261123T034502Z-ce423f52`; atual 71/71 |
| R1.5 / P1/P2 | provenance/licence/integrity | distribution decodes offline sdist, six members intact and license; corruption rejected before archive/import; standalone/cleaning; external pin copper payload | PASS in both complete groups |
| R1.6 / T3/T8 | inventory/rollback/update | existing preserved cases; missing/modified expanded for new installer/docs; manifest, failpoints, previous migration, three selections | PASS in both complete groups |
| R1.7 / P1 | new immutable pair | A_R1 `7c4cfb4…`, B_R1 `a080649…`, literal digest/bytes/ancestrality; public flows and revenues pt/en | PASS in focused; post-merge public availability not yet declared |
| R1.8 / T1–T11/P1/P2 | remaining regression | focused 71/71; new OpenCode smoke 15 sessions `ev-20261123T034740Z-944cc10c`; new native Codex diagnosis 3 sites `ev-20261123T034748Z-e6f908ea`; complete gate only in the HEAD post-archive final | PASS focused/affected areas; final gate recorded outside the commit/na PR |

### Commands and evidence

Apply Pre-flight: Confirm exact proposal/review, stopped-writer and reserve, HEAD/politics/fixtures, hashes/license; verify interpreter 3.10 really available or disposable sandbox supported. Do not install/update Python or package in the system as implicit effect. If lacks environment 3.10, register R1.4 lock, do not simulate success or raise the minimum.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_global_install.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_install_launcher.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_instrumentation_distribution.py
PYTHONDONTWRITEBYTECODE=1 python3.10 -m unittest discover -s tests -p test_global_install.py
PYTHONDONTWRITEBYTECODE=1 python3 tests/smoke_global_codex.py
PYTHONDONTWRITEBYTECODE=1 python3 tests/smoke_global_opencode.py
openspec validate issue-77-codex-toml-r1 --strict --no-interactive --json
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests
```

The 3.10 command uses the verified interpreter or equivalent in supported sandbox, never an alias for current Python. Focuses come before the smokes/suite. Keep T1–T11/P1/P2 from the previous archive; R1 refines T7/T8 and adds proof of the new dependency/publication limit. Previous proofs remain historical; revalidate affected surfaces, and mandatory local final suite after all commits/archive in the exact clean HEAD. Do not display old smoke or playback as approval of the new candidate.

Official Verify does not replace these tests. In the post-Archive use official validations of CLI effective specs/archives. Register accessible IDs in the PR existing handoff/description, no routine comment. Do not execute implementation gates in this planer.

## Planning handoff and independent review request

- run `wf-20261123T000922Z-ff820328`; worker `planning-77-r1`; native session `ses_dfa4014d7ffe3jZCSEGGQOv3c4`; task `planning_only_material_replan_R1`.
- Issue https://github.com/rocker-code/my-ai-skills/issues/77; PR https://github.com/rocker-code/my-ai-skills/pull/81; scope `single_issue`; inherited mode `auto-if-green`, mandatory merge commit method. No new issue/PR/worktree.
- Checkout `/home/beto/Projetos/my-ai-skills-worktrees/issue-77-native-codex`, branch `issue-77-native-codex`; input HEAD `32c2b64225e2d24fbcf1e39ee5d1daf95919662c`; previous archive intact. Ignored bytecode previously diagnosed is preserved, not claimed for cleaning.
- The commit containing these six artifacts is the new planning pin returned to the coordinator. Do not confuse with the original pin `2a6572d8271a467118aa61f0e952365783af8626` nor with new A_R1/B_R1 still nonexistent.
- **Independent review PENDING** before fresh Apply: confirm parser choice/version/license, full payload/allowlist/import isolated, absence of environment/network dependency, leakless errors and publication A_R1/B_R1. This session does not certify its own independence.
- No material decision of product/policy pending after research. Implementation, correction gates, push/PR edit and global changes were not executed. After commit/strict, stop planner and release WAITING ownerless reserve for coordinated revision/transfer; preserve ignored files.

### Planning validation

`openspec status --change issue-77-codex-toml-r1 --json` confirmed the four complete planning artifacts. `openspec validate issue-77-codex-toml-r1 --strict --no-interactive --json` approved 1/1, `valid=true`, `issues=[]`; `git diff --check` returned 0. Revalidate in the pinned commit and return the exact SHA, without converting planning validation into implementation proof.

Reliability search was only read/check bytes in memory. There was no Tomli loading, altered production code or correction test performed on this planer.

## Apply R1 — corrective execution and publication

- Revised Pin: `2d44b9ae5433cef60278907c53b23bd979057aed`, APPROVED by the independent reviewer `ses_df98b447bffeOIMFzgGKO3RDea` according to the coordinator's handoff; strict 1/1 without finishings. New Apply: `ses_df9887c87ffeq1uOQTv7rj52cn`, own reserve after stopped planer/WAITING ownerless. It is not self-approval of the implementation.
- Apply/TEST_STRATEGY/OpenSpec local policies checked against pin: unchanged; old global package does not replace the skills of this checkout. No global update or operational comments executed.
- A_R1: `7c4cfb4433c4f56b9af463759e8215174b5b9663`; SHA-256 of **all** the bytes of the installer: `93cd9371b602a47c66b6bc3b20be448f6c124fc88b10a9f5d041f611dddc1a5f`.Launcher later fixes both literally; recipes pt/en and tests use the same bytes.Previous preserved A/B anchors, without amend; merge commit remains mandatory.
- Full focus: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests python3 -m unittest test_global_install test_install_launcher test_instrumentation_distribution`: **71/71**, exit 0, `ev-20261123T034454Z-873758bb`, `verified/passed` in the state of development. Includes the three public streams with local transport and actual standalone installer; config existing loading force, lock/update do not publish and payload only corruption fails in the external pin.
- Same group in **Python 3.10.22 real**: **71/71**, exit 0, `ev-20261123T034502Z-ce423f52`, `verified/passed` with `--tool python=3.10.22`. No `tomli`/`tomllib` environment (`find_spec` proven), no pip. Sandbox in `/tmp/opencode/issue77-r1-python310` does not change user Python; distribution astral-sh/python-build-standalone `20261009`, asset `cpython-3.10.22+20261009-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz`, digest published/confirmed `caa66b308e10f35b8114054df7d927903f971f631cfa3237b84c40d5d5f35549`.
- Preflight: discovery/fixtures `unittest`, Git/gh/jq/curl/OpenSpec tools available; HOME/CODEX_HOME/XDG/PATH isolated by test, Git fixture transport; no services, dependency manifests or DB shared. No model/credential in focused tests.
- A development failed (`ev-20261123T033858Z-13f4eda9`): existing test tail displaced by insertion, corrected without removing asserts; the recipe test still pointed to the old A before mandatory creation of A_R1/B_R1. It was not assigned to the base nor approved; later focused passed. There was no repeated failure episode. The wrapper rejected a `--tool` identifier with path before running test; corrected for non-secret version, is not running test.
- Development proofs become historical after commits; `no_required_gate` gives exit 3 in the verifier even for `verified/passed`. None of them replaces the mandatory local suite in the HEAD clean final after archive/commits.
- B_R1: `a0806493280d062ae477a608ccdcc67a3ca337e5`, after A_R1. The bytes of the installer do not change after A_R1; file `update.sh` remains byte-identical to the previous head.
- Smokes in B_R1: OpenCode `ev-20261123T034740Z-944cc10c`, `verified/passed`, five official skills invoked by API in 15 sessions/3 locations, without model; Codex `ev-20261123T034748Z-e6f908ea`, `verified/passed`, new installation with existing config and `codex debug prompt-input` proves native/canonical paths in two projects + worktree with spaces. Probe issue-local, inputs JSON and report are checksum-bound. **No** executed model nor repeated lifecycle Codex.
- Limited reuse: the full `ev-20261123T024546Z-fe334d2b` (20 threads/two issues) and previous OpenCode `ev-20261123T030740Z-e416dfdf` smoke are historical, not current gates. Comparison of bytes against `87543a49a4302017cbe558cfeacbcbf57e521ee3` confirmed **all** files `skills/`, `protocol/`, `templates/`, the two `tests/smoke_global_*.py`, `scripts/worktree-reservation` and `scripts/worktree_registry.py` identical. Thus only workflow/lifecycle/recovery semantics retains historical proof; installation/parser/discovery affected received new evidence. It does not claim new model, delegation, CI or merge hosted.

## Verification Report: issue-77-codex-toml-r1

Official native Skill `.agents/skills/openspec-verify-change/SKILL.md` invoked in this Session Apply, not an independent review. `status`/`instructions apply` officers consulted on the correct root; four readable and complete artifacts. Task 3.2 closed after conference/strict, followed by a new progress reading.

| Dimension | Status |
|---|---|
| Completeness | 8/8 tasks; 4/4 requirements ADDED, without REMOVED/RENAMED |
| Correctness | 4/4 mapped requirements; 12/12 scenarios with code/tests; no applicable check omitted |
| Coherence | D1–D5 followed; stdlib 3.10, parser upstream intact, publication A_R1/B_R1 literal; existing patterns preserved |

| Requisito | Implementation and proof |
|---|---|
| Semantic Inspection | `scripts/install-global:369–402,737–753`: Tomli structure decoded/selectors; spellings/scapes/controls in `test_codex_semantic_spellings_and_non_rule_controls` |
| Error without loss/leak | `scripts/install-global:358–402,993` before publication; negative multiagent test and public flows, IO/secrets/limits, same bytes/modes/links/active/ownership |
| Portable/traceable Parser | `scripts/install-global:43–355`, `scripts/vendor/TOMLI.md`, READMEs; payload/hash/members/license/standalone/cleaning; 71 actual and current Python tests 3.10.22 |
| Pin completo | `scripts/install.sh:6–7,59–64`, Launcher/receipt tests and internal/external corruption; extended missing/modified inventory for installer/docs; ancestral B_R1 A_R1, both ancient anchors preserved |

**CRITICAL: 0. WARNING: 0. SUGGESTION: 0.** All skill checks have passed; ready for Archive with synchronisation requested. Official change strict: 1/1, `issues=[]`, exit 0. Not replace final post-commit suite, independent review or live guards/merge. Public availability after integration remains pending by definition; nothing declares the correction published in main.

### Archive and preparation of the final candidate

Official Sync executed inline after `instructions specs`: two requirements added in each of the two specs. Exact comparison confirmed `main_anterior + blocos_ADDED`, with title/Purpose/all previous requirements intact and without delta headers. `openspec validate --specs --strict --no-interactive --json`: **12/12**.

After syncing already verified, `openspec archive issue-77-codex-toml-r1 --yes --skip-specs --json` moved the change to this directory with **8/8** tasks. The flag avoids reapplying already synchronized **deltas**, does not dispense sync/validation. `openspec validate --archived --strict --no-interactive --json`: **16/16**. Original Archive `2026-11-23-issue-77-native-codex/` byte-identical to the previous implementation head.

Prepare PR/address-pr-review self-review: R1 MUST FIX was classified VALID and corrected. No other independent finding is known. Workflow semantics, runtime, selection, ownership, and schema are unchanged. The parser, guard, and their distribution follow the reviewed plan. The Unreleased changelog was corrected, the Portuguese and English READMEs remain in parity, and the commit contains no secrets, debug output, or local files. No new independent evolution qualified. Update the existing PR81 without operational comments or merging. Independent review of the new HEAD remains the coordinator's responsibility.

Final mandatory local suite and current IDs will be registered **outside this commit**, after all commits/archive/pins, in the exact clean HEAD. Any new commit requires new gate. Historical development/smokes proofs are not promoted to final; `Proof` hosted SKIPPED is not PASS nor proven mandatory gate.
