"""Offline distribution tests: every installation uses a disposable HOME."""
import hashlib
import errno
import json
import os
from pathlib import Path
import re
import shutil
import shlex
import subprocess
import tempfile
import unittest
from unittest import mock
import importlib.machinery
import types

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "scripts/install-global"


def call(*argv, **kwargs):
    return subprocess.run(argv, text=True, capture_output=True, **kwargs)


class GlobalInstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="global-install-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        tools = self.root / "common-tools"
        tools.mkdir()
        for name in ("git", "gh", "jq", "curl", "python3"):
            (tools / name).symlink_to(shutil.which(name))
        for executable in ("opencode", "openspec", "codex"):
            path = self.bin / executable
            path.write_text(
                "#!/bin/sh\nif [ \"$1\" = --version ]; then echo 'codex-cli 0.171.0'; else echo '--json --cd --ephemeral --sandbox'; fi\n"
                if executable == "codex" else
                "#!/bin/sh\nif [ \"$1\" = --version ]; then echo 'opencode v2.2.6'; else printf '  api\\n  run\\n  service\\n'; fi\n"
                if executable == "opencode" else "#!/bin/sh\necho '2.0.0'\n")
            path.chmod(0o755)
        self.env = {**os.environ, "HOME": str(self.home), "XDG_CONFIG_HOME": str(self.home / ".config"),
                    "XDG_DATA_HOME": str(self.home / ".local/share"),
                     "XDG_CACHE_HOME": str(self.home / ".cache"),
                     "CODEX_HOME": str(self.home / ".codex"),
                     "PATH": str(self.bin) + os.pathsep + str(self.home / ".local/bin") + os.pathsep + str(tools) + os.pathsep + "/usr/bin:/bin",
                      "PYTHONDONTWRITEBYTECODE": "1"}
        self.env.pop("XDG_STATE_HOME", None)  # Default state remains inside fixture HOME.
        self.source = self.root / "source with spaces"
        self.source.mkdir()
        for name in ("skills", "scripts", "protocol", "templates"):
            shutil.copytree(ROOT / name, self.source / name, ignore=shutil.ignore_patterns("__pycache__"))
        self.git("init", "-q")
        self.git("add", "skills", "scripts", "protocol", "templates")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "snapshot")
        self.revision = self.git("rev-parse", "HEAD").stdout.strip()

    def git(self, *args, cwd=None):
        result = call("git", "-C", str(cwd or self.source), *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def install(self, *extra, revision=None, env=None, agents=("opencode",), entry=ENTRY):
        # Test-only import injects a disposable Git transport into the internal
        # function; the actual public command has no source override.
        runner = ("import importlib.machinery,sys; "
                  "m=importlib.machinery.SourceFileLoader('installer',sys.argv[1]).load_module(); "
                  "source=sys.argv[2]; sys.argv=[sys.argv[1],*sys.argv[3:]]; "
                  "original=m.install; m.install=lambda args: original(args,source=source); "
                  "sys.exit(m.main())")
        return call("python3", "-c", runner, str(entry), str(self.source),
                    "--revision", revision or self.revision,
                    *(arg for agent in agents for arg in ("--agent", agent)), *extra,
                    env=env or self.env, timeout=90)

    def openspec_native_profile(self):
        """Use a real 2.x CLI for the native skills-only first-use contract."""
        selected = os.environ.get("MY_AI_SKILLS_TEST_OPENSPEC") or shutil.which("openspec")
        self.assertIsNotNone(selected, "Provide a real OpenSpec 2.x CLI")
        selected = Path(selected).resolve()
        self.assertTrue(selected.is_file(), f"OpenSpec CLI missing: {selected}")
        version = call(str(selected), "--version", env=self.env)
        self.assertEqual(version.returncode, 0, version.stderr)
        self.assertRegex(version.stdout.strip(), r"^(?:openspec(?: cli)?\s+)?v?2\.\d+\.\d+",
                         "First-use native skills tests require OpenSpec 2.x; "
                         "set MY_AI_SKILLS_TEST_OPENSPEC without changing the global CLI")
        (self.bin / "openspec").unlink()
        (self.bin / "openspec").symlink_to(selected)
        for args in (("config", "set", "workflows", '["explore","propose","apply","verify","archive"]'),
                     ("config", "set", "profile", "custom")):
            result = call(str(selected), *args, env={**self.env, "OPENSPEC_TELEMETRY": "0"})
            self.assertEqual(result.returncode, 0, result.stderr)

    def native_scope(self):
        # OpenSpec 2.1 defaults to global scope; these fixtures prove project
        # preservation and must never write to the machine's real skill tree.
        help_result = call(str(self.bin / "openspec"), "init", "--help", env=self.env)
        self.assertEqual(help_result.returncode, 0, help_result.stderr)
        return ["--scope", "project"] if "--scope" in help_result.stdout else []

    @property
    def data(self):
        return self.home / ".local/share/my-ai-skills"

    def next_revision(self):
        (self.source / "skills/new-feature").mkdir()
        (self.source / "skills/new-feature/SKILL.md").write_text("---\nname: new-feature\n---\n")
        (self.source / "skills/develop/references/TEST_STRATEGY.md").write_text("updated reference\n")
        (self.source / "scripts/issue-context").write_text("#!/usr/bin/env python3\nprint('updated helper')\n")
        self.git("add", "-A")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "next")
        return self.git("rev-parse", "HEAD").stdout.strip()

    def exclusive_path(self, *agents):
        """No real user PATH: an unselected CLI cannot accidentally be used."""
        exclusive = self.root / ("exclusive-" + "-".join(agents))
        exclusive.mkdir(exist_ok=True)
        for name in ("git", "gh", "jq", "curl", "python3", "sh", "bash", "openspec", *agents):
            target = exclusive / name
            if not target.exists():
                target.symlink_to(shutil.which(name, path=self.env["PATH"]))
        return {**self.env, "PATH": str(exclusive) + os.pathsep + str(self.home / ".local/bin")}

    def test_exclusive_agent_install_and_implicit_update(self):
        # Each unittest instance starts empty; exercise both disjoint homes.
        for agent in ("codex", "opencode"):
            with self.subTest(agent=agent):
                home = self.root / ("only-" + agent)
                home.mkdir()
                env = {**self.exclusive_path(agent), "HOME": str(home),
                       "CODEX_HOME": str(home / ".codex"),
                       "XDG_CONFIG_HOME": str(home / ".config"),
                       "XDG_DATA_HOME": str(home / ".local/share")}
                env["PATH"] = env["PATH"].split(os.pathsep)[0] + os.pathsep + str(home / ".local/bin")
                first = self.install(agents=(agent,), env=env)
                self.assertEqual(first.returncode, 0, first.stderr)
                repeated = self.install(agents=(), env=env)
                self.assertEqual(repeated.returncode, 0, repeated.stderr)
                self.assertIn("state=already current", repeated.stdout)
                paths = (home / ".agents/skills" if agent == "codex"
                         else home / ".config/opencode/skills")
                self.assertTrue((paths / "develop/SKILL.md").is_file())
                self.assertFalse((home / (".config/opencode" if agent == "codex" else ".codex")).exists())

    def test_initial_selection_required_without_writes(self):
        result = self.install(agents=())
        self.assertEqual(result.returncode, 1)
        self.assertIn("--agent codex", result.stderr)
        self.assertFalse(self.data.exists())

    def test_orphan_managed_looking_link_is_not_adopted_after_interruption(self):
        orphan = self.home / ".agents/skills/develop"
        orphan.parent.mkdir(parents=True)
        orphan.symlink_to(self.data / "active/skills/develop")
        result = self.install(agents=("codex",))
        self.assertEqual(result.returncode, 1)
        self.assertIn("sem ownership", result.stderr)
        self.assertTrue(orphan.is_symlink())
        self.assertFalse((self.data / "active").exists())
        self.assertFalse((self.home / ".codex/AGENTS.md").exists())

    def test_interrupted_ownership_or_unrecorded_new_link_blocks_republication(self):
        self.assertEqual(self.install().returncode, 0)
        record = self.data / "guidance.json"
        before = record.read_bytes()
        revision = self.next_revision()
        changed = json.loads(before)
        changed["revision"] = revision  # Crash after ownership but before active.
        record.write_text(json.dumps(changed))
        blocked = self.install(agents=(), revision=revision)
        self.assertIn("revisão ativa inconsistentes", blocked.stderr)
        self.assertEqual((self.data / "active").resolve().name, self.revision)
        record.write_bytes(before)
        orphan = self.home / ".config/opencode/skills/new-feature"
        orphan.symlink_to(self.data / "active/skills/new-feature")
        blocked = self.install(agents=(), revision=revision)
        self.assertIn("sem ownership", blocked.stderr)
        self.assertEqual(record.read_bytes(), before)
        self.assertEqual((self.data / "active").resolve().name, self.revision)

    def test_codex_capability_gap_blocks_without_cross_agent_fallback(self):
        binary = self.bin / "codex"
        binary.write_text("#!/bin/sh\nif [ \"$1\" = --version ]; then echo 'codex-cli 0.171.0'; else echo '--json only'; fi\n")
        result = self.install(agents=("codex",), env=self.exclusive_path("codex"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Codex CLI com exec", result.stderr)
        self.assertNotIn("Falta opencode", result.stderr)
        self.assertFalse(self.data.exists())

    def test_same_revision_additive_selection_and_immutable_manifest(self):
        self.assertEqual(self.install().returncode, 0)
        manifest = self.data / "active/manifest.json"
        before = manifest.read_bytes(), manifest.stat().st_mtime_ns
        added = self.install(agents=("codex",))
        self.assertEqual(added.returncode, 0, added.stderr)
        self.assertIn("agent=codex,opencode", added.stdout)
        self.assertEqual((manifest.read_bytes(), manifest.stat().st_mtime_ns), before)
        for root in (self.home / ".agents/skills", self.home / ".config/opencode/skills"):
            self.assertEqual(os.readlink(root / "develop"), str(self.data / "active/skills/develop"))
        subset = self.install(agents=("codex",))
        self.assertEqual(subset.returncode, 0, subset.stderr)
        self.assertIn("agent=codex,opencode", subset.stdout)
        missing = self.install(agents=("codex",), env=self.exclusive_path("codex"))
        self.assertIn("Falta opencode", missing.stderr)
        self.assertEqual(manifest.read_bytes(), before[0])

    def test_both_agent_collision_and_transaction_rollback(self):
        self.assertEqual(self.install(agents=("codex", "opencode")).returncode, 0)
        roots = (self.home / ".agents/skills", self.home / ".config/opencode/skills")
        guidance = (self.home / ".codex/AGENTS.md", self.home / ".config/opencode/AGENTS.md",
                    self.data / "guidance.json", self.home / ".local/bin/worktree-reservation")
        before = [path.read_bytes() for path in guidance]
        active = os.readlink(self.data / "active")
        revision = self.next_revision()
        collision = roots[0] / "new-feature"
        collision.mkdir()
        (collision / "SKILL.md").write_text("personal")
        blocked = self.install(revision=revision, agents=())
        self.assertIn("outra origem", blocked.stderr)
        self.assertFalse((roots[1] / "new-feature").exists())
        (collision / "SKILL.md").unlink()
        collision.rmdir()
        for phase in ("skills", "guidance", "launcher", "publish"):
            failed = self.install(revision=revision, agents=(),
                                  env={**self.env, "MY_AI_SKILLS_FAIL_AT": phase})
            self.assertEqual(failed.returncode, 1, failed.stdout)
            self.assertIn("Falha simulada", failed.stderr)
            self.assertEqual([path.read_bytes() for path in guidance], before)
            self.assertEqual(os.readlink(self.data / "active"), active)
            for root in roots:
                self.assertFalse((root / "new-feature").is_symlink())
        self.assertEqual(self.install(revision=revision, agents=()).returncode, 0)

    def test_codex_custom_paths_config_override_and_root_drift(self):
        custom = self.root / "codex home '$(literal)"
        custom.mkdir()
        config = custom / "config.toml"
        config.write_text('model = "keep-my-model"\n')
        auth = custom / "auth.json"
        auth.write_text('{"fixture": "not-a-secret"}\n')
        env = {**self.env, "CODEX_HOME": str(custom)}
        self.assertEqual(self.install(agents=("codex",), env=env).returncode, 0)
        self.assertEqual(config.read_text(), 'model = "keep-my-model"\n')
        self.assertEqual(auth.read_text(), '{"fixture": "not-a-secret"}\n')
        before = (self.data / "guidance.json").read_bytes()
        drift = self.install(agents=(), env={**env, "CODEX_HOME": str(self.root / "elsewhere")})
        self.assertIn("Paths/ownership", drift.stderr)
        override = custom / "AGENTS.override.md"
        override.write_text("custom guidance")
        blocked = self.install(agents=(), env=env)
        self.assertIn("sombreada", blocked.stderr)
        self.assertEqual(override.read_text(), "custom guidance")
        override.unlink()
        config.write_text('[[skills.config]]\npath = "/some/skill/develop"\nenabled = false\n')
        self.assertIn("desabilitada", self.install(agents=(), env=env).stderr)
        config.write_text('[[skills.config]]\nname = "develop"\nenabled = false\n')
        self.assertIn("desabilitada", self.install(agents=(), env=env).stderr)
        config.write_text('[[skills.config]]\npath = "/personal/unrelated"\nenabled = false\n')
        self.assertEqual(self.install(agents=(), env=env).returncode, 0)
        config.write_text('model = "keep-my-model"\n')
        duplicate = custom / "skills/develop"
        duplicate.mkdir(parents=True)
        self.assertIn("homônima", self.install(agents=(), env=env).stderr)
        self.assertEqual((self.data / "guidance.json").read_bytes(), before)

    def test_both_agents_preserve_unmanaged_crlf_bytes_and_instruction_modes(self):
        instructions = (self.home / ".codex/AGENTS.md", self.home / ".config/opencode/AGENTS.md")
        prefix = b"# Personal instructions\r\nKeep my exact newlines.\r\n"
        suffix = b"\r\n# Personal suffix\r\n"
        for path in instructions:
            path.parent.mkdir(parents=True)
            path.write_bytes(prefix)
            path.chmod(0o600)
        installed = self.install(agents=("codex", "opencode"))
        self.assertEqual(installed.returncode, 0, installed.stderr)
        for path in instructions:
            self.assertTrue(path.read_bytes().startswith(prefix))
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            path.write_bytes(path.read_bytes() + suffix)
        before = [path.read_bytes() for path in instructions]
        repeated = self.install(agents=())
        self.assertEqual(repeated.returncode, 0, repeated.stderr)
        self.assertEqual([path.read_bytes() for path in instructions], before)
        revision = self.next_revision()
        failed = self.install(agents=(), revision=revision,
                              env={**self.env, "MY_AI_SKILLS_FAIL_AT": "guidance"})
        self.assertEqual(failed.returncode, 1)
        self.assertEqual([path.read_bytes() for path in instructions], before)

    def test_codex_semantic_spellings_and_non_rule_controls(self):
        custom = self.home / ".codex"
        custom.mkdir()
        config = custom / "config.toml"
        forms = (
            '[[skills.config]]\n{selector} = "{value}"\nenabled = false\n',
            '  [[skills.config]] # indent\n{selector} = "{value}"\nenabled = false\n',
            '[[ skills . config ]]\n{selector} = "{value}"\nenabled = false\n',
            'skills.config = [{{ {selector} = "{value}", enabled = false }}]\n',
            '[[ "skills" . "config" ]]\n"{selector}" = "{value}"\n"enabled" = false\n',
        )
        for selector, value in (("name", "develop"), ("path", "/some/develop/SKILL.md"),
                                ("name", r"devel\u006fp"), ("path", r"/some/devel\u006fp")):
            for form in forms:
                with self.subTest(selector=selector, form=form, value=value):
                    config.write_text(form.format(selector=selector, value=value))
                    config.chmod(0o600)
                    before = config.read_bytes()
                    result = self.install(agents=("codex",))
                    self.assertEqual(result.returncode, 1, result.stdout)
                    self.assertIn("desabilitada", result.stderr)
                    self.assertEqual(config.read_bytes(), before)
                    self.assertEqual(config.stat().st_mode & 0o777, 0o600)
                    self.assertFalse((self.data / "active").exists())
        controls = (
            'model = "personal"\n',
            'skills.config = [{name="develop", enabled=true}]\n',
            'skills.config = [{name="develop"}]\n',
            'skills.config = [{name="other-skill", enabled=false}]\n',
            '# [[skills.config]]\n# name="develop"\n# enabled=false\n',
            "notes = '''\n[[skills.config]]\nname=\"develop\"\nenabled=false\n'''\n",
        )
        for text in controls:
            with self.subTest(control=text):
                config.write_text(text)
                result = self.install(agents=("codex",))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(config.read_text(), text)
        config.unlink()
        self.assertEqual(self.install(agents=()).returncode, 0)

    def test_codex_invalid_config_preserves_multiagent_update_and_secrets(self):
        self.assertEqual(self.install(agents=("codex", "opencode")).returncode, 0)
        revision = self.next_revision()
        config = self.home / ".codex/config.toml"
        auth = config.with_name("auth.json")
        auth.write_bytes(b'{"token":"AUTH_SENTINEL"}\r\n')
        auth.chmod(0o600)

        def state():
            paths = [self.data / "active", self.data / "guidance.json", auth,
                     self.home / ".codex/AGENTS.md",
                     self.home / ".config/opencode/AGENTS.md"]
            for base in (self.home / ".local/bin", self.home / ".agents/skills",
                         self.home / ".config/opencode/skills"):
                paths.extend(sorted(base.iterdir()))
            return [(str(p), p.lstat().st_mode, os.readlink(p) if p.is_symlink()
                     else p.read_bytes()) for p in paths]

        before = state()
        sentinel = b'SECRET_SENTINEL_DO_NOT_LEAK'
        invalid = (
            b'secret="' + sentinel + b'"\nskills.config = [',
            b'secret="' + sentinel + b'"\nsecret="duplicate"',
            b'secret="' + sentinel + b'"\n#\xff',
            b'skills = 12',
            b'skills.config = "wrong"',
            b'skills.config = [12]',
            b'skills.config = [{name="develop", enabled="false"}]',
            b'skills.config = [{path=12, enabled=false}]',
            b'skills.config = [{enabled=false}]',
            b'#' + b'x' * (1024 * 1024),
            b'other=' + b'[' * 2000 + b']' * 2000,
        )
        for raw in invalid:
            with self.subTest(config_prefix=raw[:40]):
                config.write_bytes(raw)
                config.chmod(0o600)
                blocked = self.install(agents=(), revision=revision)
                self.assertEqual(blocked.returncode, 1, blocked.stdout)
                self.assertIn("Configuração Codex inválida", blocked.stderr)
                self.assertNotIn(sentinel.decode(), blocked.stdout + blocked.stderr)
                self.assertNotIn("AUTH_SENTINEL", blocked.stdout + blocked.stderr)
                self.assertLess(len(blocked.stderr), 1024)
                self.assertEqual(config.read_bytes(), raw)
                self.assertEqual(config.stat().st_mode & 0o777, 0o600)
                self.assertEqual(state(), before)
        config.write_text('skills.config = [{name="other",enabled=false}]\n')
        installed = self.install(agents=(), revision=revision)
        self.assertEqual(installed.returncode, 0, installed.stderr)

    def test_opencode_only_does_not_inspect_codex_toml(self):
        config = self.home / ".codex/config.toml"
        config.parent.mkdir()
        config.write_bytes(b'\xffbroken = [')
        installed = self.install(agents=("opencode",))
        self.assertEqual(installed.returncode, 0, installed.stderr)
        self.assertEqual(config.read_bytes(), b'\xffbroken = [')

    def test_codex_local_diagnosis_and_explicit_reconciliation(self):
        self.assertEqual(self.install(agents=("codex",)).returncode, 0)
        project = self.root / "codex project"
        local = project / ".agents/skills/develop"
        shutil.copytree(self.data / "active/skills/develop", local)
        diagnosed = self.install("--project", str(project), agents=())
        self.assertIn("sombra local idêntica", diagnosed.stdout)
        self.assertTrue(local.exists())
        migrated = self.install("--project", str(project), "--reconcile-path",
                                ".agents/skills/develop", agents=())
        self.assertEqual(migrated.returncode, 0, migrated.stderr)
        self.assertFalse(local.exists())

    def test_multiagent_ownership_tampering_cannot_reduce_selection_or_adopt_paths(self):
        self.assertEqual(self.install(agents=("opencode", "codex")).returncode, 0)
        record = self.data / "guidance.json"
        before = record.read_bytes()
        parsed = json.loads(before)
        mutations = []
        removed = json.loads(before)
        removed["agents"].pop("codex")
        mutations.append(removed)
        wrong_path = json.loads(before)
        wrong_path["agents"]["codex"]["instructions"] = str(self.root / "foreign/AGENTS.md")
        mutations.append(wrong_path)
        wrong_hash = json.loads(before)
        wrong_hash["agents"]["codex"]["sha256"] = "a" * 64
        mutations.append(wrong_hash)
        nonstring_hash = json.loads(before)
        nonstring_hash["agents"]["codex"]["sha256"] = []
        mutations.append(nonstring_hash)
        for mutation in mutations:
            record.write_text(json.dumps(mutation))
            active = os.readlink(self.data / "active")
            result = self.install(agents=())
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertEqual(os.readlink(self.data / "active"), active)
            self.assertEqual(json.loads(record.read_text()), mutation)
            record.write_bytes(before)
        self.assertEqual(self.install(agents=()).returncode, 0)

    def test_simultaneous_skills_sh_alias_and_universal_migration_rolls_back_both(self):
        self.assertEqual(self.install().returncode, 0)
        alias = self.home / ".config/opencode/skills/develop"
        alias.unlink()
        universal = self.home / ".agents/skills/develop"
        universal.parent.mkdir(parents=True)
        shutil.copytree(self.data / "active/skills/develop", universal)
        alias.symlink_to(universal)
        lock = self.home / ".agents/.skill-lock.json"
        lock.write_text(json.dumps({"skills": {"develop": {
            "source": "rocker-code/my-ai-skills", "sourceType": "github",
            "ref": self.revision, "skillPath": "skills/develop/SKILL.md"}}}))
        original_lock = lock.read_bytes()
        before = (self.data / "guidance.json").read_bytes()
        failed = self.install("--migrate-global-skill", "develop", agents=("codex",),
                              env={**self.env, "MY_AI_SKILLS_FAIL_AT": "guidance"})
        self.assertEqual(failed.returncode, 1)
        self.assertIn("Falha simulada", failed.stderr)
        self.assertEqual(os.readlink(alias), str(universal))
        self.assertFalse(universal.is_symlink())
        self.assertTrue((universal / "SKILL.md").is_file())
        self.assertEqual((self.data / "guidance.json").read_bytes(), before)
        migrated = self.install("--migrate-global-skill", "develop", agents=("codex",))
        self.assertEqual(migrated.returncode, 0, migrated.stderr)
        for link in (alias, universal):
            self.assertEqual(os.readlink(link), str(self.data / "active/skills/develop"))
        self.assertEqual(lock.read_bytes(), original_lock)
        self.assertEqual(len(list((self.data / "migration-backups").iterdir())), 2)

    def test_legacy_schema1_real_template_migration_and_same_revision_expansion(self):
        # Reproduce the actual published schema/template without executing the
        # historical installer. The trusted fixture repository contains its bytes.
        module = importlib.machinery.SourceFileLoader("installer_legacy", str(ENTRY)).load_module()
        legacy_bytes = subprocess.check_output(
            ["git", "show", "96864599e1d7b1ec06239aa8f8f6e757043d7212:scripts/install-global"], cwd=ROOT)
        (self.source / "scripts/install-global").write_bytes(legacy_bytes)
        self.git("add", "scripts/install-global")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "legacy template")
        revision = self.git("rev-parse", "HEAD").stdout.strip()
        self.assertEqual(self.install(revision=revision).returncode, 0)
        target = self.data / "active"
        trusted = module.fetch_snapshot(revision, str(self.source), self.root / "legacy-proof")
        legacy_manifest = module.manifest_for(trusted, revision, schema=1)
        # Cover the oldest supported optional-directories shape as well.
        legacy_manifest.pop("directories")
        (target / "manifest.json").write_text(json.dumps(legacy_manifest))
        block = module.baseline_guidance(self.source, self.data)
        instructions = self.home / ".config/opencode/AGENTS.md"
        instructions.write_text("# personal\n" + block + "\n")
        (self.data / "guidance.json").write_text(json.dumps({
            "schema": 1, "sha256": hashlib.sha256(block.encode()).hexdigest()}))
        before = (target / "manifest.json").read_bytes()
        result = self.install(revision=revision, agents=("codex",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((target / "manifest.json").read_bytes(), before)
        self.assertEqual(sorted(json.loads((self.data / "guidance.json").read_text())["agents"]),
                         ["codex", "opencode"])
        self.assertTrue(instructions.read_text().startswith("# personal\n"))

    def test_recovery_skill_is_discoverable_and_guidance_routes_new_sessions(self):
        installed = self.install()
        self.assertEqual(installed.returncode, 0, installed.stderr)
        skill = self.home / ".config/opencode/skills/develop/SKILL.md"
        self.assertTrue(skill.is_file())
        self.assertEqual(skill.read_bytes(), (self.source / "skills/develop/SKILL.md").read_bytes())
        guidance = (self.home / ".config/opencode/AGENTS.md").read_text()
        self.assertIn("continue de onde parou", guidance)
        self.assertIn("skill global develop", guidance)
        self.assertIn("sessões nativas distintas", guidance)
        self.assertIn("escopo/posse ambíguos", guidance)

    def test_update_two_consumers_and_failure_states(self):
        first = self.install()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("state=installed", first.stdout)
        revision = self.next_revision()
        before = (self.home / ".config/opencode/AGENTS.md").read_bytes()
        for phase in ("skills", "guidance", "launcher", "publish"):
            failed = self.install(revision=revision, env={**self.env, "MY_AI_SKILLS_FAIL_AT": phase})
            self.assertEqual(failed.returncode, 1)
            self.assertIn(f"active={self.revision}", failed.stderr)
            self.assertEqual((self.home / ".config/opencode/AGENTS.md").read_bytes(), before)
            self.assertEqual(json.loads((self.data / "active/manifest.json").read_text())["revision"], self.revision)
            self.assertFalse((self.home / ".config/opencode/skills/new-feature").is_symlink())
        updated = self.install(revision=revision)
        self.assertEqual(updated.returncode, 0, updated.stderr)
        self.assertIn("state=updated", updated.stdout)
        self.assertIn(f"previous={self.revision} target={revision} active={revision}", updated.stdout)
        for repo_name in ("consumer-a", "consumer-b"):
            consumer = self.root / repo_name
            consumer.mkdir()
            self.assertEqual((self.home / ".config/opencode/skills/new-feature/SKILL.md").read_bytes(),
                             (self.source / "skills/new-feature/SKILL.md").read_bytes())
            self.assertEqual((self.data / "active/skills/develop/references/TEST_STRATEGY.md").read_text(), "updated reference\n")
            self.assertEqual((self.data / "active/scripts/issue-context").read_bytes(),
                             (self.source / "scripts/issue-context").read_bytes())
            self.assertFalse((consumer / ".ai-workflow").exists())
        repeated = self.install(revision=revision)
        self.assertIn("state=already current", repeated.stdout)
        self.assertEqual((self.home / ".config/opencode/AGENTS.md").read_bytes(), before)

    def test_update_retires_web_issue_skills_for_both_agents(self):
        agents = ("opencode", "codex")
        canonical = ("create-issue", "refine-issue")
        retired = tuple("chatgpt-web-" + name for name in canonical)
        for name in retired:
            skill = self.source / "skills" / name
            skill.mkdir()
            (skill / "SKILL.md").write_text(f"---\nname: {name}\n---\n")
        self.git("add", "skills")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "legacy Web authoring skills")
        legacy_revision = self.git("rev-parse", "HEAD").stdout.strip()

        installed = self.install(revision=legacy_revision, agents=agents)
        self.assertEqual(installed.returncode, 0, installed.stderr)
        skill_roots = (self.home / ".config/opencode/skills", self.home / ".agents/skills")
        for root in skill_roots:
            for name in retired:
                self.assertTrue((root / name / "SKILL.md").is_file())

        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "revert", "--no-edit", legacy_revision)
        revision = self.git("rev-parse", "HEAD").stdout.strip()
        updated = self.install(revision=revision, agents=agents)
        self.assertEqual(updated.returncode, 0, updated.stderr)
        protocol = (self.source / "protocol/ISSUE_AUTHORING.md").read_bytes()
        for root in skill_roots:
            for name in retired:
                self.assertFalse((root / name).exists())
                self.assertFalse((root / name).is_symlink())
            for name in canonical:
                self.assertTrue((root / name / "SKILL.md").is_file())
                self.assertEqual((root / name / "references/ISSUE_AUTHORING.md").read_bytes(), protocol)

    def test_update_removes_retired_helpers_without_touching_personal_files(self):
        retired = ("workflow-event", "workflow-report", "workflow_events.py", "workflow_metrics.py")
        for name in retired:
            (self.source / "scripts" / name).write_text("# legacy managed helper\n")
        self.git("add", "scripts")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "legacy helpers")
        legacy_revision = self.git("rev-parse", "HEAD").stdout.strip()
        self.assertEqual(self.install(revision=legacy_revision).returncode, 0)
        personal = self.home / ".config/opencode/skills/personal/SKILL.md"
        personal.parent.mkdir(parents=True)
        personal.write_text("personal skill\n")
        guidance = self.home / ".config/opencode/AGENTS.md"
        guidance.write_text(guidance.read_text() + "\n# Personal guidance\n")
        for name in retired:
            (self.source / "scripts" / name).unlink()
        self.git("add", "-u", "scripts")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "remove retired helpers")
        revision = self.git("rev-parse", "HEAD").stdout.strip()
        updated = self.install(revision=revision)
        self.assertEqual(updated.returncode, 0, updated.stderr)
        manifest = json.loads((self.data / "active/manifest.json").read_text())
        for name in retired:
            self.assertFalse((self.data / "active/scripts" / name).exists())
            self.assertNotIn("scripts/" + name, manifest["files"])
            self.assertTrue((self.data / "versions" / legacy_revision / "scripts" / name).exists())
        self.assertEqual(personal.read_text(), "personal skill\n")
        self.assertIn("# Personal guidance", guidance.read_text())

    def test_launcher_executes_active_and_rejects_collisions_and_tampering(self):
        self.assertEqual(self.install().returncode, 0)
        launcher = self.home / ".local/bin/worktree-reservation"
        outside = self.root / "outside"
        outside.mkdir()
        result = call("worktree-reservation", "list", "--repository", str(self.source),
                      "--json", cwd=outside, env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["entries"], [])
        self.assertEqual(launcher.read_text(), f'#!/bin/sh\nexec {shlex.quote(str(self.data / "active/scripts/worktree-reservation"))} "$@"\n')
        revision = self.next_revision()
        failed = self.install(revision=revision, env={**self.env, "MY_AI_SKILLS_FAIL_AT": "launcher"})
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(json.loads((self.data / "active/manifest.json").read_text())["revision"], self.revision)
        self.assertEqual(call("worktree-reservation", "list", "--repository", str(self.source),
                              "--json", cwd=outside, env=self.env).returncode, 0)
        self.assertEqual(self.install(revision=revision).returncode, 0)
        self.assertEqual(self.install(revision=revision).returncode, 0)
        for replacement in ("#!/bin/sh\nexit 42\n", launcher.read_text()):
            launcher.write_text(replacement)
            if replacement.startswith("#!/bin/sh\nexit"):
                self.assertIn("alterado", self.install(revision=revision).stderr)
            else:
                launcher.chmod(0o700)
                self.assertIn("alterado", self.install(revision=revision).stderr)
                launcher.chmod(0o755)
        foreign = self.bin / "worktree-reservation"
        foreign.write_text("#!/bin/sh\nexit 55\n")
        foreign.chmod(0o755)
        self.assertIn("outra origem", self.install(revision=revision).stderr)
        foreign.unlink()

    def test_launcher_path_absent_and_foreign_destination_fail_closed(self):
        no_path = {**self.env, "PATH": str(self.bin) + os.pathsep + os.environ["PATH"]}
        result = self.install(env=no_path)
        self.assertIn("fora do PATH", result.stderr)
        self.assertFalse((self.data / "active").exists())
        launcher = self.home / ".local/bin/worktree-reservation"
        launcher.parent.mkdir(parents=True)
        launcher.write_text("# custom\n")
        result = self.install()
        self.assertIn("sem registro", result.stderr)
        self.assertEqual(launcher.read_text(), "# custom\n")
        self.assertFalse((self.data / "active").exists())

    def test_launcher_treats_shell_metacharacters_in_data_path_as_literals(self):
        outside = self.root / "outside"
        outside.mkdir()
        data_home = self.home / "data$(touch${IFS}pwned)'literal"
        env = {**self.env, "XDG_DATA_HOME": str(data_home)}
        installed = self.install(env=env)
        self.assertEqual(installed.returncode, 0, installed.stderr)
        launcher = self.home / ".local/bin/worktree-reservation"
        self.assertIn(shlex.quote(str(data_home / "my-ai-skills/active/scripts/worktree-reservation")),
                      launcher.read_text())
        result = call(str(launcher), "list", "--repository", str(self.source), "--json",
                      cwd=outside, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["entries"], [])
        self.assertFalse((outside / "pwned").exists())
        revision = self.next_revision()
        updated = self.install(revision=revision, env=env)
        self.assertEqual(updated.returncode, 0, updated.stderr)
        self.assertFalse((outside / "pwned").exists())
        self.assertEqual(call(str(launcher), "list", "--repository", str(self.source),
                              "--json", cwd=outside, env=env).returncode, 0)

    def test_public_install_and_update_execute_pinned_installer_and_active_command(self):
        (self.bin / "codex").unlink()
        self.public_install_update_flow(("opencode",))

    def test_public_codex_only_install_update(self):
        (self.bin / "opencode").unlink()
        self.public_install_update_flow(("codex",))

    def test_public_both_agents_install_update(self):
        self.public_install_update_flow(("opencode", "codex"))

    def public_install_update_flow(self, agents):
        """Use the public shell routes with local transport and a real installer."""
        transport = self.root / "transport"
        transport.mkdir()
        pinned = call("git", "show",
                      "d1c9f27d757e62e2cab82f156b10fad25dda3574:scripts/install-global",
                      cwd=ROOT)
        self.assertEqual(pinned.returncode, 0, pinned.stderr)
        entry = transport / "install-global"
        entry.write_text(pinned.stdout)
        curl = transport / "curl"
        curl.write_text(
            '#!/bin/sh\n'
            '[ "$1" = -fsSL ] && [ "$3" = -o ] || exit 2\n'
            'case "$2" in\n'
            '  */scripts/install.sh) cp "$PUBLIC_LAUNCHER" "$4" ;;\n'
            '  */scripts/install-global) cp "$PUBLIC_ENTRY" "$4" ;;\n'
            '  *) exit 2 ;;\n'
            'esac\n')
        curl.chmod(0o755)
        git = transport / "git"
        git.write_text(
            '#!/bin/sh\n'
            'if [ "$1" = ls-remote ]; then\n'
            '  printf "%s\\trefs/heads/main\\n" "$PUBLIC_REVISION"\n'
            'else\n'
            '  exec "$REAL_GIT" "$@"\n'
            'fi\n')
        git.chmod(0o755)
        python = transport / "python3"
        python.write_text(
            '#!/bin/sh\n'
            'if [ "$1" = -c ] || [ "$1" = "$ACTIVE_HELPER" ]; then exec "$REAL_PYTHON" "$@"; fi\n'
            'script=$1; shift\n'
            'exec "$REAL_PYTHON" -c '
            "'import importlib.machinery,sys; "
            "m=importlib.machinery.SourceFileLoader(\"installer\",sys.argv[1]).load_module(); "
            "source=sys.argv[2]; sys.argv=[sys.argv[1],*sys.argv[3:]]; "
            "original=m.install; m.install=lambda args: original(args,source=source); "
            "sys.exit(m.main())' "
            '"$script" "$PUBLIC_SOURCE" "$@"\n')
        python.chmod(0o755)
        env = {**self.env, "PATH": str(transport) + os.pathsep + self.env["PATH"],
               "PUBLIC_LAUNCHER": str(ROOT / "scripts/install.sh"),
               "PUBLIC_ENTRY": str(entry), "PUBLIC_REVISION": self.revision,
               "PUBLIC_SOURCE": str(self.source), "REAL_GIT": shutil.which("git"),
                "REAL_PYTHON": shutil.which("python3"),
                "ACTIVE_HELPER": str(self.data / "active/scripts/worktree-reservation")}
        config = self.home / ".codex/config.toml"
        if "codex" in agents:
            config.parent.mkdir(parents=True)
            config.write_text('skills.config = [{name="develop", enabled=false}]\n')
            blocked = call("sh", str(ROOT / "scripts/install.sh"),
                           *(arg for agent in agents for arg in ("--agent", agent)),
                           cwd=self.root, env=env)
            self.assertEqual(blocked.returncode, 1, blocked.stdout)
            self.assertIn("desabilitada", blocked.stderr)
            self.assertFalse((self.data / "active").exists())
            # Valid noncanonical rule makes the public temp entry load the
            # bundled parser too, not merely the no-config fast path.
            config.write_text('skills.config = [{name="other", enabled=false}]\n')
        installed = call("sh", str(ROOT / "scripts/install.sh"),
                         *(arg for agent in agents for arg in ("--agent", agent)), cwd=self.root, env=env)
        self.assertEqual(installed.returncode, 0, installed.stderr)
        self.assertIn("global command", installed.stdout)
        launcher = self.home / ".local/bin/worktree-reservation"
        listed = call(str(launcher), "list", "--repository", str(self.source), "--json",
                      cwd=self.root, env=env)
        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertEqual(json.loads(listed.stdout)["entries"], [])
        next_revision = self.next_revision()
        if "codex" in agents:
            before = (self.data / "guidance.json").read_bytes()
            config.write_text('secret="PUBLIC_SECRET_SENTINEL"\nskills.config = [')
            blocked = call("sh", str(ROOT / "scripts/update.sh"), cwd=self.root,
                           env={**env, "PUBLIC_REVISION": next_revision})
            self.assertEqual(blocked.returncode, 1, blocked.stdout)
            self.assertNotIn("PUBLIC_SECRET_SENTINEL", blocked.stdout + blocked.stderr)
            self.assertEqual((self.data / "guidance.json").read_bytes(), before)
            self.assertEqual((self.data / "active").resolve().name, self.revision)
            config.write_text('skills.config = [{name="other", enabled=false}]\n')
        updated = call("sh", str(ROOT / "scripts/update.sh"), cwd=self.root,
                       env={**env, "PUBLIC_REVISION": next_revision})
        self.assertEqual(updated.returncode, 0, updated.stderr)
        selection = json.loads((self.data / "guidance.json").read_text())["agents"]
        self.assertEqual(set(selection), set(agents))
        self.assertEqual((self.home / ".config/opencode").exists(), "opencode" in agents)
        self.assertEqual((self.home / ".codex/AGENTS.md").exists(), "codex" in agents)
        self.assertEqual(json.loads((self.data / "active/manifest.json").read_text())["revision"],
                         next_revision)
        self.assertEqual(call(str(launcher), "list", "--repository", str(self.source),
                              "--json", cwd=self.root, env=env).returncode, 0)
        # Tampering only the dependency bytes also changes the external pin.
        entry.write_text(pinned.stdout.replace('TOMLI_SDIST_B85 = (', 'TOMLI_SDIST_B85 = (b"00000"', 1))
        refused = call("sh", str(ROOT / "scripts/install.sh"), "--revision", next_revision,
                       cwd=self.root, env=env)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("SHA-256 mismatch", refused.stderr)
        self.assertEqual(json.loads((self.data / "active/manifest.json").read_text())["revision"],
                         next_revision)

    def test_fresh_launcher_fault_rolls_back_only_owned_file(self):
        failed = self.install(env={**self.env, "MY_AI_SKILLS_FAIL_AT": "launcher"})
        self.assertEqual(failed.returncode, 1)
        self.assertFalse((self.data / "active").exists())
        self.assertFalse((self.data / "launcher.json").exists())
        self.assertFalse((self.home / ".local/bin/worktree-reservation").exists())
        self.assertEqual(self.install().returncode, 0)

    def test_legacy_global_lock_collision_and_authorized_migration(self):
        self.assertEqual(self.install().returncode, 0)
        config = self.home / ".config/opencode"
        link = config / "skills/develop"
        link.unlink()
        legacy = self.home / ".agents/skills/develop"
        legacy.parent.mkdir(parents=True)
        shutil.copytree(self.data / "active/skills/develop", legacy)
        link.symlink_to(legacy)
        lock = self.home / ".agents/.skill-lock.json"
        lock.write_text(json.dumps({"version": 3, "skills": {
            "develop": {"source": "rocker-code/my-ai-skills", "sourceType": "github",
                            "ref": self.revision, "skillPath": "skills/develop/SKILL.md"},
            "unrelated": {"source": "elsewhere/tools", "sourceType": "github"}}}))
        other = config / "skills/unrelated"
        other.mkdir()
        (other / "SKILL.md").write_text("unrelated")
        revision = self.next_revision()
        original_lock = lock.read_bytes()
        for origin in ("elsewhere/tools", None):
            record = json.loads(original_lock)
            if origin is None:
                record["skills"].pop("develop")
            else:
                record["skills"]["develop"]["source"] = origin
            lock.write_text(json.dumps(record))
            blocked = self.install("--migrate-global-skill", "develop", revision=revision)
            self.assertIn("outra origem, alterada ou sem baseline", blocked.stderr)
            self.assertTrue(link.is_symlink())
        lock.write_bytes(original_lock)
        for changed in (False, True):
            if changed:
                (legacy / "SKILL.md").write_text("personalized")
            blocked = self.install(revision=revision)
            self.assertIn("state=blocked", blocked.stderr)
            self.assertIn("--migrate-global-skill" if not changed else "sem baseline", blocked.stderr)
            self.assertEqual(json.loads((self.data / "active/manifest.json").read_text())["revision"], self.revision)
            self.assertTrue(link.is_symlink())
        shutil.rmtree(legacy)
        # The verified active A snapshot, not the B working checkout.
        shutil.copytree(self.data / "versions" / self.revision / "skills/develop", legacy)
        migrated = self.install("--migrate-global-skill", "develop", revision=revision)
        self.assertEqual(migrated.returncode, 0, migrated.stderr)
        self.assertTrue(link.is_symlink())
        self.assertEqual(os.readlink(link), str(self.data / "active/skills/develop"))
        self.assertTrue(legacy.is_dir())
        self.assertEqual((other / "SKILL.md").read_text(), "unrelated")
        self.assertIn("migrated:", migrated.stdout)

    def test_only_noncolliding_skills_sh_skill_is_preserved_without_partial_state(self):
        config = self.home / ".config/opencode/skills"
        config.mkdir(parents=True)
        other = config / "unrelated"
        other.mkdir()
        (other / "SKILL.md").write_text("third-party skill\n")
        lock = self.home / ".agents/.skill-lock.json"
        lock.parent.mkdir(parents=True)
        lock.write_text(json.dumps({"version": 3, "skills": {
            "unrelated": {"source": "elsewhere/tools", "sourceType": "github"}}}))
        before = (other / "SKILL.md").read_bytes()
        first = self.install()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn("state=installed", first.stdout)
        revision = self.next_revision()
        updated = self.install(revision=revision)
        self.assertEqual(updated.returncode, 0, updated.stderr)
        self.assertIn("state=updated", updated.stdout)
        repeated = self.install(revision=revision)
        self.assertEqual(repeated.returncode, 0, repeated.stderr)
        self.assertIn("state=already current", repeated.stdout)
        for result in (first, updated, repeated):
            self.assertIn(f"preserved: skill skills.sh sem colisão (intocada): {other}", result.stdout)
            self.assertNotIn("state=partial", result.stdout)
            self.assertNotIn("pending:", result.stdout)
        self.assertFalse(other.is_symlink())
        self.assertEqual((other / "SKILL.md").read_bytes(), before)

    def test_local_diagnostic_requires_scoped_opt_in(self):
        self.assertEqual(self.install().returncode, 0)
        revision = self.next_revision()
        project = self.root / "project"
        other = self.root / "other-project"
        for repo in (project, other):
            local = repo / ".opencode/skills/develop"
            local.parent.mkdir(parents=True)
            shutil.copytree(self.data / "versions" / self.revision / "skills/develop", local)
            rules = repo / "AGENTS.md"
            rules.write_text("# Local custom rules\n")
        result = self.install("--project", str(project), revision=revision)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("state=partial", result.stdout)
        self.assertIn("sombra local idêntica", result.stdout)
        self.assertTrue((project / ".opencode/skills/develop").exists())
        self.assertTrue((other / ".opencode/skills/develop").exists())
        authorized = self.install("--project", str(project), "--reconcile-path",
                                  ".opencode/skills/develop", "--baseline-revision", self.revision,
                                  revision=revision)
        self.assertEqual(authorized.returncode, 0, authorized.stderr)
        self.assertFalse((project / ".opencode/skills/develop").exists())
        self.assertTrue((other / ".opencode/skills/develop").exists())
        self.assertEqual((project / "AGENTS.md").read_text(), "# Local custom rules\n")
        self.assertTrue(list((self.data / "migration-backups").iterdir()))

    def test_local_only_package_collisions_and_custom_precedence(self):
        self.assertEqual(self.install().returncode, 0)
        project = self.root / "project"
        for name in ("openspec-apply-change", "completely-unrelated", "develop"):
            local = project / ".opencode/skills" / name
            local.mkdir(parents=True)
            (local / "SKILL.md").write_text("custom\n")
        result = self.install("--project", str(project))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("state=partial", result.stdout)
        self.assertIn("precedência local sobre global", result.stdout)
        self.assertIn("develop", result.stdout)
        self.assertNotIn("openspec-apply-change", result.stdout)
        self.assertNotIn("completely-unrelated", result.stdout)

    def test_backup_symlink_and_ancestor_are_rejected_without_moves(self):
        self.assertEqual(self.install().returncode, 0)
        project = self.root / "project"
        local = project / ".opencode/skills/develop"
        local.parent.mkdir(parents=True)
        shutil.copytree(self.data / "active/skills/develop", local)
        outside = self.root / "outside"
        outside.mkdir()
        backups = self.data / "migration-backups"
        backups.symlink_to(outside)
        result = self.install("--project", str(project), "--reconcile-path",
                              ".opencode/skills/develop")
        self.assertIn("symlink não confiável", result.stderr)
        self.assertTrue(local.exists())
        self.assertEqual(list(outside.iterdir()), [])
        backups.unlink()
        # A symlink higher in the selected project path is not authorization.
        alias = self.root / "alias"
        alias.symlink_to(project, target_is_directory=True)
        result = self.install("--project", str(alias), "--reconcile-path",
                              ".opencode/skills/develop")
        self.assertIn("symlink", result.stderr)
        self.assertTrue(local.exists())

    def test_project_symlink_parent_and_modified_root_mode(self):
        self.assertEqual(self.install().returncode, 0)
        project = self.root / "project"
        local = project / ".opencode/skills/develop"
        local.parent.mkdir(parents=True)
        shutil.copytree(self.data / "active/skills/develop", local)
        mode = local.stat().st_mode & 0o777
        local.chmod(0o700 if mode != 0o700 else 0o755)
        result = self.install("--project", str(project), "--reconcile-path",
                              ".opencode/skills/develop")
        self.assertIn("sem baseline", result.stderr)
        self.assertTrue(local.exists())
        alias = self.root / "alias"
        alias.symlink_to(project, target_is_directory=True)
        child = project / "child"
        child.mkdir()
        result = self.install("--project", str(alias / "child"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("symlink não confiável", result.stderr)
        self.assertTrue(local.exists())
        ambiguous = self.install("--project", str(alias / "child/../child"))
        self.assertIn("percurso ambíguo", ambiguous.stderr)

    def test_cross_device_preflight_refuses_all_migrations(self):
        self.assertEqual(self.install().returncode, 0)
        project = self.root / "project"
        for name in ("develop", "solution-review"):
            local = project / ".opencode/skills" / name
            local.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(self.data / "active/skills" / name, local)
        module = importlib.machinery.SourceFileLoader("installer_cross_device", str(ENTRY)).load_module()
        real_stat = Path.stat
        parent = project / ".opencode/skills"
        def cross_device(path, *args, **kwargs):
            result = real_stat(path, *args, **kwargs)
            if path == parent:
                # Preserve all stat fields except st_dev to simulate a mount.
                values = list(result)
                values[2] += 1
                return os.stat_result(values)
            return result
        args = types.SimpleNamespace(agent=["opencode"], revision=self.revision,
                                     migrate_global_skill=[], project=str(project),
                                     baseline_revision=None,
                                     reconcile_path=[".opencode/skills/develop", ".opencode/skills/solution-review"])
        with mock.patch.dict(os.environ, self.env), mock.patch.object(Path, "stat", cross_device):
            with self.assertRaisesRegex(module.InstallError, "entre filesystems"):
                module.install(args, source=str(self.source))
        for name in ("develop", "solution-review"):
            self.assertTrue((parent / name).exists())
        self.assertEqual(list((self.data / "migration-backups").iterdir()), [])

    def test_rename_exdev_after_first_move_rolls_back(self):
        self.assertEqual(self.install().returncode, 0)
        project = self.root / "project"
        parent = project / ".opencode/skills"
        parent.mkdir(parents=True)
        for name in ("develop", "solution-review"):
            shutil.copytree(self.data / "active/skills" / name, parent / name)
        module = importlib.machinery.SourceFileLoader("installer_exdev", str(ENTRY)).load_module()
        original = Path.rename
        def rename(path, target):
            if path == parent / "solution-review":
                raise OSError(errno.EXDEV, "cross-device link")
            return original(path, target)
        args = types.SimpleNamespace(agent=["opencode"], revision=self.revision,
                                     migrate_global_skill=[], project=str(project),
                                     baseline_revision=None,
                                     reconcile_path=[".opencode/skills/develop", ".opencode/skills/solution-review"])
        with mock.patch.dict(os.environ, self.env), mock.patch.object(Path, "rename", rename):
            with self.assertRaisesRegex(module.InstallError, "backups anteriores revertidos"):
                module.install(args, source=str(self.source))
        self.assertTrue((parent / "develop").exists())
        self.assertTrue((parent / "solution-review").exists())
        self.assertEqual(list((self.data / "migration-backups").iterdir()), [])

    def test_untrusted_test_source_and_local_without_baseline(self):
        forbidden = call("python3", str(ENTRY), "--revision", self.revision,
                         "--agent", "opencode", "--source", str(self.source),
                         env={**self.env, "MY_AI_SKILLS_TEST_SOURCE": "1"})
        self.assertNotEqual(forbidden.returncode, 0)
        self.assertIn("unrecognized arguments: --source", forbidden.stderr)
        self.assertFalse(self.data.exists())
        self.assertEqual(self.install().returncode, 0)
        project = self.root / "project"
        local = project / ".opencode/skills/develop"
        local.mkdir(parents=True)
        (local / "SKILL.md").write_text("custom")
        result = self.install("--project", str(project), "--reconcile-path", ".opencode/skills/develop")
        self.assertIn("sem baseline", result.stderr)
        self.assertEqual((local / "SKILL.md").read_text(), "custom")

    def test_ai_workflow_copy_and_routing_are_explicit_only(self):
        self.assertEqual(self.install().returncode, 0)
        project = self.root / "project"
        shutil.copytree(self.source / "protocol", project / ".ai-workflow/protocol")
        (project / "CLAUDE.md").write_text("keep project rules")
        before = (project / ".ai-workflow/protocol").stat().st_mtime_ns
        diagnostic = self.install("--project", str(project))
        self.assertEqual(diagnostic.returncode, 0, diagnostic.stderr)
        self.assertIn("state=partial", diagnostic.stdout)
        self.assertEqual((project / ".ai-workflow/protocol").stat().st_mtime_ns, before)
        denied = self.install("--project", str(project), "--reconcile-path", ".ai-workflow/scripts")
        self.assertNotEqual(denied.returncode, 0)
        self.assertTrue((project / ".ai-workflow/protocol").exists())
        allowed = self.install("--project", str(project), "--baseline-revision", self.revision,
                               "--reconcile-path", ".ai-workflow/protocol")
        self.assertEqual(allowed.returncode, 0, allowed.stderr)
        self.assertFalse((project / ".ai-workflow/protocol").exists())
        self.assertEqual((project / "CLAUDE.md").read_text(), "keep project rules")
        for readme in ("README.md", "README.en.md"):
            text = (ROOT / readme).read_text()
            self.assertIn("/main/scripts/update.sh | sh", text)
            self.assertNotIn("npx skills add", text)

    def test_published_recipe_matches_verified_entry_and_parity(self):
        revision = "d1c9f27d757e62e2cab82f156b10fad25dda3574"
        published = "92fbc187da5e71af1ac5380e6be466d061da26f799ca23512ca94ca01608b310"
        # The launcher pins immutable commit A with the finished 2.x installer.
        pinned_entry = subprocess.check_output(
            ["git", "show", f"{revision}:scripts/install-global"], cwd=ROOT)
        self.assertEqual(hashlib.sha256(pinned_entry).hexdigest(), published)
        self.assertEqual(pinned_entry, ENTRY.read_bytes())
        self.assertIn(b"OpenSpec 2.x necess", pinned_entry.replace("á".encode(), b"a"))
        launcher = (ROOT / "scripts/install.sh").read_text()
        self.assertIn(f"entry_revision={revision}", launcher)
        self.assertIn(f"entry_sha256={published}", launcher)
        self.assertIn('python3 "$tmp" "$@"', launcher)
        updater = (ROOT / "scripts/update.sh").read_text()
        self.assertIn('git ls-remote --exit-code "$origin" "$ref"', updater)
        self.assertIn('sh "$tmp" --revision "$revision"', updater)
        for readme in ("README.md", "README.en.md"):
            text = (ROOT / readme).read_text()
            self.assertIn("/main/scripts/install.sh | sh", text)
            self.assertIn("/main/scripts/update.sh | sh", text)
            self.assertIn("https://github.com/rocker-code/my-ai-skills/wiki/", text)
            self.assertNotIn("8ddd9e60fbe773ca363293b8f0ff3a7b452eed37", text)
        self.assertIn('["git", "rev-parse", "HEAD"]',
                      (ROOT / "tests/smoke_global_opencode.py").read_text())

    def test_published_recipe_in_disposable_home(self):
        # Transport is mocked, but README pipelines, launcher, digest check,
        # pinned installer and Git snapshot installation execute unchanged.
        revision = "d1c9f27d757e62e2cab82f156b10fad25dda3574"
        curl = self.bin / "curl"
        curl.write_text("#!/bin/sh\n"
                         "case \"$2\" in\n"
                         f"  */main/scripts/install.sh) cat {str(ROOT / 'scripts/install.sh')!r} ;;\n"
                         f"  */main/scripts/update.sh) cat {str(ROOT / 'scripts/update.sh')!r} ;;\n"
                         f"  *{revision}/scripts/install.sh) cp {str(ROOT / 'scripts/install.sh')!r} \"$4\" ;;\n"
                         f"  *{revision}/scripts/install-global) "
                         f"if [ \"$CURL_BAD_ENTRY\" = 1 ]; then printf bad > \"$4\"; "
                         f"else /usr/bin/git -C {str(ROOT)!r} show {revision}:scripts/install-global > \"$4\"; fi ;;\n"
                         "  *) exit 2 ;;\n"
                         "esac\n")
        curl.chmod(0o755)
        git = self.bin / "git"
        git.write_text("#!/bin/sh\n"
                       "if [ \"$1\" = ls-remote ] && [ \"$2\" = --exit-code ]; then\n"
                       f"  printf '%s\\trefs/heads/main\\n' {revision}\n"
                       "  exit 0\n"
                       "fi\n"
                       "if [ \"$3\" = remote ] && [ \"$4\" = add ] && [ \"$5\" = origin ]; then\n"
                       f"  exec /usr/bin/git \"$1\" \"$2\" remote add origin {str(ROOT)!r}\n"
                       "fi\nexec /usr/bin/git \"$@\"\n")
        git.chmod(0o755)
        def recipe(readme, index):
            section = (ROOT / readme).read_text().split("## Instalar ou atualizar\n" if readme == "README.md"
                                                     else "## Install or update\n", 1)[1]
            return section.split("```bash\n")[index + 1].split("\n```", 1)[0]

        def execute(snippet, **changes):
            return call("bash", "-c", snippet, cwd=self.root,
                        env={**self.env, "CURL_BAD_ENTRY": "0", **changes}, timeout=90)

        result = execute(recipe("README.md", 0))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"active={revision}", result.stdout)
        self.assertEqual(json.loads((self.data / "active/manifest.json").read_text())["revision"], revision)
        self.assertEqual((self.data / "active/scripts/install-global").read_bytes(),
                         subprocess.check_output(["git", "show", f"{revision}:scripts/install-global"], cwd=ROOT))
        guidance = (self.home / ".config/opencode/AGENTS.md").read_bytes()
        self.assertIn(b".agents/skills/openspec-", guidance)
        self.assertNotIn(b".opencode/commands/opsx-", guidance)
        active = os.readlink(self.data / "active")
        for readme in ("README.md", "README.en.md"):
            for index in (0, 1):
                command = recipe(readme, index)
                self.assertIn("/main/scripts/" + ("install.sh" if index == 0 else "update.sh"), command)
                denied = execute(command, CURL_BAD_ENTRY="1")
                self.assertNotEqual(denied.returncode, 0)
                self.assertIn("SHA-256 mismatch", denied.stderr)
                self.assertEqual(os.readlink(self.data / "active"), active)
                self.assertEqual((self.home / ".config/opencode/AGENTS.md").read_bytes(), guidance)
                cli = self.bin / "openspec"
                cli.write_text("#!/bin/sh\necho '1.9.0'\n")
                denied = execute(command)
                self.assertNotEqual(denied.returncode, 0)
                self.assertIn("OpenSpec 2.x necessário", denied.stderr)
                self.assertEqual(os.readlink(self.data / "active"), active)
                cli.write_text("#!/bin/sh\necho '2.0.0'\n")
                accepted = execute(command)
                self.assertEqual(accepted.returncode, 0, accepted.stderr)
                self.assertIn(f"active={revision}", accepted.stdout)

    def test_install_complete_idempotent_and_preserves_instructions(self):
        config = self.home / ".config/opencode"
        config.mkdir(parents=True)
        (config / "AGENTS.md").write_text("# Minha regra\n- Não executar ações remotas.\n")
        first = self.install()
        self.assertEqual(first.returncode, 0, first.stderr)
        active = self.data / "active"
        manifest = json.loads((active / "manifest.json").read_text())
        self.assertEqual(manifest["revision"], self.revision)
        self.assertEqual(manifest["origin"], "https://github.com/rocker-code/my-ai-skills.git")
        self.assertEqual(manifest["schema"], 2)
        self.assertEqual(manifest["available_agents"], ["codex", "opencode"])
        self.assertEqual(sorted(json.loads((self.data / "guidance.json").read_text())["agents"]), ["opencode"])
        for relative, info in manifest["files"].items():
            path = active / relative
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), info["sha256"])
            self.assertEqual(path.stat().st_mode & 0o777, info["mode"])
        self.assertTrue((active / "scripts/worktree_registry.py").exists())
        self.assertFalse((active / "plugins").exists())
        self.assertTrue((config / "skills/develop/SKILL.md").exists())
        self.assertTrue((config / "skills/develop").is_symlink())
        before = (config / "AGENTS.md").read_bytes()
        second = self.install()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(before, (config / "AGENTS.md").read_bytes())
        self.assertTrue(before.startswith(b"# Minha regra\n- N\xc3\xa3o executar a\xc3\xa7\xc3\xb5es remotas."))
        self.assertEqual(before.count(b"my-ai-skills-global:v1 begin"), 1)
        self.assertFalse((self.source / "openspec").exists())

    def test_reject_conflicts_and_rollback_before_pointer_switch(self):
        first = self.install()
        self.assertEqual(first.returncode, 0, first.stderr)
        pointer = os.readlink(self.data / "active")
        config = self.home / ".config/opencode"
        original = (config / "AGENTS.md").read_bytes()
        (config / "AGENTS.md").write_text(original.decode().replace("AI Engineering Workflow global", "Alterado"))
        fail = self.install()
        self.assertNotEqual(fail.returncode, 0)
        self.assertIn("personalizada", fail.stderr)
        self.assertEqual(os.readlink(self.data / "active"), pointer)
        (config / "AGENTS.md").write_bytes(original)
        (config / "skills/new-unknown").mkdir()
        (self.source / "skills/new-unknown").mkdir()
        (self.source / "skills/new-unknown/SKILL.md").write_text("---\nname: unknown\n---\n")
        self.git("add", "skills/new-unknown")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "next")
        next_rev = self.git("rev-parse", "HEAD").stdout.strip()
        fail = self.install(revision=next_rev)
        self.assertNotEqual(fail.returncode, 0)
        self.assertIn("outra origem", fail.stderr)
        self.assertEqual(os.readlink(self.data / "active"), pointer)
        (config / "skills/new-unknown").rmdir()
        env = {**self.env, "MY_AI_SKILLS_FAIL_AT": "guidance"}
        fail = self.install(revision=next_rev, env=env)
        self.assertNotEqual(fail.returncode, 0)
        self.assertEqual(os.readlink(self.data / "active"), pointer)
        self.assertFalse((config / "skills/new-unknown").exists())
        self.assertEqual(original, (config / "AGENTS.md").read_bytes())
        self.assertEqual(self.install(revision=next_rev).returncode, 0)

    def test_revision_and_agent_and_missing_requirement(self):
        self.assertNotEqual(self.install(revision="a" * 40).returncode, 0)
        result = call("python3", str(ENTRY), "--revision", self.revision, "--agent", "claude",
                      env=self.env)
        self.assertIn("--agent codex", result.stderr)
        self.assertFalse((self.home / ".config/opencode").exists())
        no_gh = self.root / "without-gh"
        no_gh.mkdir()
        for name in ("git", "jq", "curl", "opencode", "openspec", "python3"):
            (no_gh / name).symlink_to(shutil.which(name, path=self.env["PATH"]))
        result = self.install(env={**self.env, "PATH": str(no_gh)})
        self.assertIn("Falta gh", result.stderr)

    def test_v1_and_fake_capabilities_rejected_before_writes(self):
        binary = self.bin / "opencode"
        for output in ("opencode v1.9.0 api run service", "opencode v2.2.6 without commands"):
            binary.write_text("#!/bin/sh\necho '" + output + "'\n")
            result = self.install()
            self.assertIn("OpenCode V2", result.stderr)
            self.assertFalse(self.data.exists())

    def test_existing_openspec_v1_refused_without_replacing_cli_or_active_version(self):
        first = self.install()
        self.assertEqual(first.returncode, 0, first.stderr)
        active = os.readlink(self.data / "active")
        guidance = (self.home / ".config/opencode/AGENTS.md").read_bytes()
        binary = self.bin / "openspec"
        binary.write_text("#!/bin/sh\necho '1.9.0'\n")
        original = binary.read_bytes()
        for revision in (self.revision, self.next_revision()):
            denied = self.install(revision=revision)
            self.assertEqual(denied.returncode, 1)
            self.assertIn("OpenSpec 2.x necessário", denied.stderr)
            self.assertIn("não substituirá o CLI existente", denied.stderr)
            self.assertEqual(os.readlink(self.data / "active"), active)
            self.assertEqual((self.home / ".config/opencode/AGENTS.md").read_bytes(), guidance)
            self.assertEqual(binary.read_bytes(), original)
        binary.write_text("#!/bin/sh\necho '2.0.0'\n")
        updated = self.install(revision=revision)
        self.assertEqual(updated.returncode, 0, updated.stderr)
        self.assertIn(f"active={revision}", updated.stdout)

    def test_open_spec_installer_digest_gate(self):
        # Exercise the actual fallback with an intercepted curl and no executable OpenSpec.
        (self.bin / "openspec").unlink()
        marker = self.root / "executed"
        curl = self.bin / "curl"
        curl.write_text("#!/bin/sh\nwhile [ \"$1\" != -o ]; do shift; done\nprintf '#!/bin/sh\\ntouch " + str(marker) + "\\n' > \"$2\"\n")
        curl.chmod(0o755)
        for executable in ("python3", "git", "gh", "jq", "bash"):
            (self.bin / executable).symlink_to(shutil.which(executable))
        result = self.install(env={**self.env, "PATH": str(self.bin) + os.pathsep
                                  + str(self.home / ".local/bin")})
        self.assertIn("Digest do instalador OpenSpec divergente", result.stderr)
        self.assertFalse(marker.exists())

    def test_fake_active_manifest_and_extra_tree_rejected(self):
        self.data.mkdir(parents=True)
        version = self.data / "versions" / ("a" * 40)
        version.mkdir(parents=True)
        (version / "manifest.json").write_text(json.dumps({"schema": 1, "origin": "elsewhere", "revision": "a" * 40, "agents": ["opencode"], "files": {}}))
        (self.data / "active").symlink_to(Path("versions") / version.name)
        fail = self.install()
        self.assertNotEqual(fail.returncode, 0)
        self.assertEqual(os.readlink(self.data / "active"), str(Path("versions") / version.name))
        (self.data / "active").unlink()
        shutil.rmtree(version)
        self.assertEqual(self.install().returncode, 0)
        active = self.data / "active"
        (active / "skills/unknown.txt").write_text("unknown")
        self.assertNotEqual(self.install().returncode, 0)
        (active / "skills/unknown.txt").unlink()
        (active / "skills/unknown-link").symlink_to("SKILL.md")
        self.assertNotEqual(self.install().returncode, 0)
        self.assertTrue((active / "skills/unknown-link").is_symlink())
        (active / "skills/unknown-link").unlink()
        (active / "skills/empty-extra").mkdir()
        self.assertNotEqual(self.install().returncode, 0)
        (active / "skills/empty-extra").rmdir()
        directory = active / "skills"
        original_mode = directory.stat().st_mode & 0o777
        directory.chmod(0o700 if original_mode != 0o700 else 0o755)
        self.assertNotEqual(self.install().returncode, 0)
        directory.chmod(original_mode)

    def test_update_preserves_extras_and_ignores_python_cache(self):
        self.assertEqual(self.install().returncode, 0)
        old = (self.data / "active").resolve()
        cache = old / "scripts/__pycache__"
        cache.mkdir()
        (cache / "worktree_registry.cpython-314.pyc").write_bytes(b"cache")
        self.assertEqual(self.install().returncode, 0)
        extra = old / "notes.txt"
        extra.write_text("keep me")
        (old / "empty-extra").mkdir()
        revision = self.next_revision()
        result = self.install(revision=revision)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(extra), result.stdout)
        self.assertIn("preserved:", result.stdout)
        self.assertEqual(extra.read_text(), "keep me")
        self.assertTrue(cache.is_dir())
        self.assertFalse((self.data / "active/notes.txt").exists())
        self.assertEqual((self.data / "active").resolve().name, revision)

    def test_update_rejects_missing_or_modified_managed_file_with_path(self):
        self.assertEqual(self.install().returncode, 0)
        old = (self.data / "active").resolve()
        revision = self.next_revision()
        for relative in ("scripts/worktree-reservation", "scripts/install-global", "scripts/vendor/TOMLI.md"):
            path = old / relative
            original, mode = path.read_bytes(), path.stat().st_mode & 0o777
            for content in (None, b"modified"):
                with self.subTest(path=relative, missing=content is None):
                    if content is None:
                        path.unlink()
                    else:
                        path.write_bytes(content)
                        path.chmod(mode)
                    result = self.install(revision=revision)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(str(path), result.stderr)
                    self.assertEqual((self.data / "active").resolve(), old)
                    path.write_bytes(original)
                    path.chmod(mode)

    def test_upgrade_the_pre_consolidation_catalog_for_each_selection(self):
        base = "a9701d493ec0ccd48d23847b0039a7ef1c86cd02"
        self.git("fetch", "-q", "--", str(ROOT), base)
        legacy_entry = self.root / "legacy-install-global"
        legacy_entry.write_bytes(subprocess.check_output(
            ["git", "show", f"{base}:scripts/install-global"], cwd=self.source))
        canonical = {item.parent.name for item in (ROOT / "skills").glob("*/SKILL.md")}
        for agents in (("opencode",), ("codex",), ("opencode", "codex")):
            with self.subTest(agents=agents):
                home = self.root / ("upgrade-" + "-".join(agents))
                home.mkdir()
                env = {**self.env, "HOME": str(home), "CODEX_HOME": str(home / ".codex"),
                       "XDG_CONFIG_HOME": str(home / ".config"), "XDG_DATA_HOME": str(home / ".local/share"),
                       "XDG_CACHE_HOME": str(home / ".cache")}
                env["PATH"] = str(home / ".local/bin") + os.pathsep + self.env["PATH"]
                agent_roots = {"opencode": home / ".config/opencode/skills", "codex": home / ".agents/skills"}
                native = home / ".agents/skills/openspec-explore/SKILL.md"
                native.parent.mkdir(parents=True)
                native.write_text("keep native skill\n")
                first = self.install(revision=base, agents=agents, env=env, entry=legacy_entry)
                self.assertEqual(first.returncode, 0, first.stderr)
                data = home / ".local/share/my-ai-skills"
                old = os.readlink(data / "active")
                previous = {}
                for agent in agents:
                    root = agent_roots[agent]
                    previous[agent] = {p.name: os.readlink(p) for p in root.iterdir() if p.is_symlink()}
                    self.assertIn("apply-issue", previous[agent])
                    self.assertIn("resume-workflow", previous[agent])
                    custom = root / "custom/SKILL.md"
                    custom.parent.mkdir()
                    custom.write_text("keep custom skill\n")
                denied = self.install(agents=(), env={**env, "MY_AI_SKILLS_FAIL_AT": "guidance"})
                self.assertNotEqual(denied.returncode, 0)
                self.assertEqual(os.readlink(data / "active"), old)
                for agent, links in previous.items():
                    self.assertEqual({p.name: os.readlink(p) for p in agent_roots[agent].iterdir()
                                      if p.is_symlink()}, links)
                updated = self.install(agents=(), env=env)
                self.assertEqual(updated.returncode, 0, updated.stderr)
                actual = json.loads((data / "guidance.json").read_text())
                self.assertEqual(set(actual["agents"]), set(agents))
                for agent in agents:
                    root = agent_roots[agent]
                    self.assertEqual({p.name for p in root.iterdir() if p.is_symlink()}, canonical)
                    self.assertEqual((root / "custom/SKILL.md").read_text(), "keep custom skill\n")
                self.assertEqual(native.read_text(), "keep native skill\n")

    def test_removed_skill_reconciliation_and_rollback(self):
        self.assertEqual(self.install().returncode, 0)
        name = "develop"
        link = self.home / ".config/opencode/skills" / name
        lock = self.home / ".agents/.skill-lock.json"
        lock.parent.mkdir(parents=True)
        lock.write_text(json.dumps({"skills": {name: {
            "source": "rocker-code/my-ai-skills", "sourceType": "github",
            "ref": self.revision, "skillPath": f"skills/{name}/SKILL.md"}}}))
        original_lock = lock.read_bytes()
        old = os.readlink(self.data / "active")
        shutil.rmtree(self.source / "skills" / name)
        self.git("add", "-A")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "remove skill")
        revision = self.git("rev-parse", "HEAD").stdout.strip()
        fail = self.install(revision=revision, env={**self.env, "MY_AI_SKILLS_FAIL_AT": "guidance"})
        self.assertNotEqual(fail.returncode, 0)
        self.assertTrue(link.is_symlink())
        self.assertEqual(os.readlink(self.data / "active"), old)
        previous_target = os.readlink(link)
        link.unlink()
        missing = self.install(revision=revision)
        self.assertEqual(missing.returncode, 1)
        self.assertIn("Skill gerenciada ausente", missing.stderr)
        self.assertEqual(os.readlink(self.data / "active"), old)
        link.symlink_to(previous_target)
        success = self.install(revision=revision)
        self.assertEqual(success.returncode, 0, success.stderr)
        self.assertFalse(link.is_symlink())
        self.assertNotIn(f"preserved: skill skills.sh sem colisão (intocada): {link}", success.stdout)
        self.assertEqual(lock.read_bytes(), original_lock)

    def test_legacy_source_clone_at_data_path_is_not_modified(self):
        self.data.mkdir(parents=True)
        (self.data / ".git").mkdir()
        original = (self.data / "personal.txt")
        original.write_text("custom")
        result = self.install()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Instalação antiga/clone", result.stderr)
        self.assertEqual(original.read_text(), "custom")
        self.assertFalse((self.data / "active").exists())

    def test_failure_after_skills_leaves_previous_snapshot(self):
        self.assertEqual(self.install().returncode, 0)
        old = os.readlink(self.data / "active")
        (self.source / "skills/extra").mkdir()
        (self.source / "skills/extra/SKILL.md").write_text("---\nname: extra\ndescription: extra\n---\n")
        self.git("add", "skills/extra")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "extra")
        next_revision = self.git("rev-parse", "HEAD").stdout.strip()
        fail = self.install(revision=next_revision, env={**self.env, "MY_AI_SKILLS_FAIL_AT": "skills"})
        self.assertIn("Falha simulada", fail.stderr)
        self.assertEqual(os.readlink(self.data / "active"), old)
        self.assertFalse((self.home / ".config/opencode/skills/extra").is_symlink())

    def test_public_download_digest_checked_before_execution(self):
        # Model the published command's download→independent literal digest→execution gate.
        payload = self.root / "entry"
        marker = self.root / "executed"
        payload.write_text(f"#!/usr/bin/env python3\nfrom pathlib import Path\nPath({str(marker)!r}).touch()\n")
        published = hashlib.sha256(ENTRY.read_bytes()).hexdigest()
        # This value comes from the reviewed entry, not from the substituted download.
        verify = "import hashlib,sys; sys.exit(0 if hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()==sys.argv[2] else 1)"
        result = call("sh", "-c", "python3 -c \"$1\" \"$2\" \"$3\" && python3 \"$2\"", "sh",
                      verify, str(payload), published)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(marker.exists())
        # A digest supplied alongside the substituted payload would execute it.
        bad = call("sh", "-c", "python3 -c \"$1\" \"$2\" \"$3\" && python3 \"$2\"", "sh",
                   verify, str(payload), hashlib.sha256(payload.read_bytes()).hexdigest())
        self.assertEqual(bad.returncode, 0, bad.stderr)
        self.assertTrue(marker.exists())

    def test_isolated_repositories_and_worktree_with_spaces(self):
        result = self.install()
        self.assertEqual(result.returncode, 0, result.stderr)
        helper = self.data / "active/scripts/worktree-reservation"
        evidence = self.data / "active/scripts/workflow-evidence"
        for name in ("one", "two"):
            repo = self.root / f"repo {name}"
            repo.mkdir()
            self.git("init", "-q", str(repo))
            (repo / "file").write_text(name)
            self.git("add", "file", cwd=repo)
            self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "base", cwd=repo)
            self.assertFalse((repo / ".ai-workflow").exists())
            self.assertEqual(call(str(helper), "--help", cwd=repo, env=self.env).returncode, 0)
            self.assertEqual(call(str(evidence), "--help", cwd=repo, env=self.env).returncode, 0)
            if name == "one":
                worktree = self.root / "worktree with spaces"
                planned = call(str(helper), "reserve", "--planned", "--path", str(worktree),
                               "--repository", str(repo), "--issue", "https://github.com/example/one/issues/50",
                               "--branch", "test-branch", "--session", "tester", "--run", "run-50",
                               cwd=repo, env=self.env)
                self.assertEqual(planned.returncode, 0, planned.stderr)
                self.git("worktree", "add", "-qb", "test-branch", str(worktree), cwd=repo)
                common = self.git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=worktree).stdout.strip()
                self.assertEqual(common, self.git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=repo).stdout.strip())
                owned = call(str(helper), "reserve", "--path", str(worktree),
                             "--issue", "https://github.com/example/one/issues/50", "--branch", "test-branch",
                             "--session", "tester", "--run", "run-50", cwd=worktree, env=self.env)
                self.assertEqual(owned.returncode, 0, owned.stderr)
                verified = call(str(helper), "verify", "--path", str(worktree), "--session", "tester", cwd=worktree, env=self.env)
                self.assertEqual(verified.returncode, 0, verified.stderr)
                self.assertTrue((Path(common) / "ai-workflow/worktrees.json").is_file())
                checkout = worktree
            else:
                self.assertNotEqual(common, self.git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=repo).stdout.strip())
                self.assertFalse((Path(self.git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=repo).stdout.strip()) / "ai-workflow/worktrees.json").exists())
                checkout = repo
            recorded = call(str(evidence), "--checkout", str(checkout), "record", "--obligation", "T2:file",
                            "--selection", "file", "--", "python3", "-c", "print('ok')", cwd=checkout, env=self.env)
            self.assertEqual(recorded.returncode, 0, recorded.stderr)
            receipt = json.loads(recorded.stderr.splitlines()[0])
            own_common = Path(self.git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=checkout).stdout.strip())
            self.assertTrue((own_common / "ai-workflow/evidence" / receipt["evidence_id"]).exists())
            if name == "two":
                self.assertFalse((Path(common) / "ai-workflow/evidence" / receipt["evidence_id"]).exists())

    def test_openspec_first_use_new_and_existing_preserves_artifacts(self):
        self.openspec_native_profile()
        env = {**self.env, "OPENSPEC_TELEMETRY": "0"}
        for case in ("new", "existing"):
            repo = self.root / case
            repo.mkdir()
            if case == "existing":
                spec = repo / "openspec/specs/personal/spec.md"
                spec.parent.mkdir(parents=True)
                spec.write_text("# My important specification\n")
                config = repo / "openspec/config.yaml"
                config.write_text("schema: spec-driven\n# custom configuration\n")
                before = (spec.read_bytes(), config.read_bytes())
            self.assertEqual(self.install(env=env).returncode, 0)
            guidance = (self.home / ".config/opencode/AGENTS.md").read_text()
            self.assertIn("openspec-{explore,propose,apply-change,verify-change,archive-change}/SKILL.md", guidance)
            # Installation never bootstraps a repository implicitly.
            self.assertFalse((repo / ".opencode").exists())
            context = call(str(self.bin / "openspec"), "context", "--json", cwd=repo, env=env)
            listing = call(str(self.bin / "openspec"), "list", "--json", cwd=repo, env=env)
            if case == "new":
                self.assertNotEqual(context.returncode, 0)
            else:
                self.assertEqual(context.returncode, 0, context.stderr)
            if case == "existing":
                self.assertEqual(listing.returncode, 0, listing.stderr)
                self.assertEqual((spec.read_bytes(), config.read_bytes()), before)
            # Authorized first-use setup in this disposable repo only.
            initialized = call(str(self.bin / "openspec"), "init", "--tools", "opencode", *self.native_scope(), str(repo), env=env)
            self.assertEqual(initialized.returncode, 0, initialized.stderr)
            for skill in ("openspec-explore", "openspec-propose",
                          "openspec-apply-change", "openspec-verify-change", "openspec-archive-change"):
                generated = repo / ".agents/skills" / skill / "SKILL.md"
                self.assertTrue(generated.is_file(), generated)
                self.assertIn(f"name: {skill}", generated.read_text())
            self.assertFalse((repo / ".opencode/commands/opsx-apply.md").exists())
            if case == "existing":
                self.assertEqual(spec.read_bytes(), before[0])
                self.assertIn("# custom configuration", config.read_text())
                dry = call(str(self.bin / "openspec"), "update", "--dry-run", "--json", str(repo), env=env)
                self.assertEqual(dry.returncode, 0, dry.stderr)

    def test_existing_other_tool_requires_explicit_union_on_first_use(self):
        self.openspec_native_profile()
        env = {**self.env, "OPENSPEC_TELEMETRY": "0"}
        repo = self.root / "existing-other-tool"
        repo.mkdir()
        initial = call(str(self.bin / "openspec"), "init", "--tools", "codex", *self.native_scope(), str(repo), env=env)
        self.assertEqual(initial.returncode, 0, initial.stderr)
        config = repo / "openspec/config.yaml"
        before = config.read_bytes()
        self.assertEqual(self.install(env=env).returncode, 0)
        self.assertFalse((repo / ".opencode").exists())
        self.assertEqual(config.read_bytes(), before)
        dry = call(str(self.bin / "openspec"), "update", "--dry-run", "--json", str(repo), env=env)
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertTrue((repo / ".agents/skills/openspec-explore/SKILL.md").exists())
        # Explicitly authorized union, never 'init --tools opencode' alone.
        union = call(str(self.bin / "openspec"), "init", "--tools", "codex,opencode", *self.native_scope(), str(repo), env=env)
        self.assertEqual(union.returncode, 0, union.stderr)
        self.assertTrue((repo / ".agents/skills/openspec-explore/SKILL.md").exists())
        self.assertTrue((repo / ".agents/skills/openspec-apply-change/SKILL.md").exists())
        self.assertIn("opencode", (repo / ".agents/skills/.openspec-target").read_text())
        self.assertIn("codex", (repo / ".agents/skills/.openspec-target").read_text())
        self.assertIn("sem essa prova reporte bloqueio", (self.home / ".config/opencode/AGENTS.md").read_text())

    @unittest.skipUnless(shutil.which("openspec"), "official OpenSpec CLI unavailable")
    def test_custom_skill_and_legacy_residue_require_explicit_migration(self):
        (self.bin / "openspec").unlink()
        (self.bin / "openspec").symlink_to(shutil.which("openspec"))
        env = {**self.env, "OPENSPEC_TELEMETRY": "0"}
        repo = self.root / "custom-profile"
        repo.mkdir()
        initialized = call(str(self.bin / "openspec"), "init", "--tools",
                           "claude,codex,opencode", *self.native_scope(), str(repo), env=env)
        self.assertEqual(initialized.returncode, 0, initialized.stderr)
        custom = repo / ".agents/skills/openspec-explore/SKILL.md"
        custom.write_text(custom.read_text() + "\n# locally customized\n")
        legacy = repo / ".opencode/commands/opsx-explore.md"
        legacy.parent.mkdir(parents=True)
        legacy.write_text("# custom legacy command\n")
        before = (custom.read_bytes(), legacy.read_bytes(),
                  (repo / "openspec/config.yaml").read_bytes())
        self.assertEqual(self.install(env=env).returncode, 0)
        self.assertEqual((custom.read_bytes(), legacy.read_bytes(),
                          (repo / "openspec/config.yaml").read_bytes()), before)
        dry = call(str(self.bin / "openspec"), "update", "--dry-run",
                   "--json", str(repo), env=env)
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertFalse(any(item["path"] == ".opencode/commands/opsx-explore.md"
                             for item in json.loads(dry.stdout)["changes"]))


if __name__ == "__main__":
    unittest.main()
