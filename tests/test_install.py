"""Check the real distribution, including hidden files and collision handling."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
ROLES = {"developer", "game-designer", "modeler", "writer", "reviewer", "play-tester"}
SKILLS = ("start-game", "implement", "modeling-blender", "modeling-sculta", "narrative-ink", "story-interview",
          "engine-godot", "engine-unreal")
NARRATIVE = ("CANON.md", "MISSION_TEMPLATE.md", "CUTSCENE_TEMPLATE.md")


class InstallTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.parent = Path(scratch.name)
        self.game = self.parent / "A game with spaces"

    def command(self, *args, ok=True, cwd=None):
        result = subprocess.run([sys.executable, "-B", *args], cwd=cwd or self.game,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, timeout=25)
        self.assertEqual(0 if ok else 1, result.returncode, result.stdout)
        return result.stdout

    def install(self, *args, ok=True):
        return self.command(str(ROOT / "setup_harness.py"), str(self.game), *args,
                            ok=ok, cwd=self.parent)

    def test_preview_and_empty_starter(self):
        preview = self.install("--dry-run")
        self.assertIn(".codex/agents/developer.toml", preview)
        self.assertFalse(self.game.exists())
        self.install()
        self.assertIn("SETUP REQUIRED", self.command("scripts/harness.py", "check"))
        self.assertEqual({}, json.loads((self.game / "data/tuning.json").read_text()))
        self.assertEqual({}, json.loads((self.game / "data/story_state.json").read_text()))
        for name in NARRATIVE:
            self.assertTrue((self.game / "docs/narrative" / name).is_file(), name)
        self.assertFalse(list((self.game / "docs/features").glob("F-*.md")))
        for filename in (".git", "tests", "src", "README.md"):
            self.assertFalse((self.game / filename).exists())
        self.assertFalse(list(self.game.rglob("__pycache__")))
        self.assertFalse(list(self.game.rglob("*.pyc")))

    def test_installed_tools_and_distribution_share_the_python_pin(self):
        self.install()
        for directory in (ROOT, self.game):
            self.assertEqual("3.13", (directory / ".python-version").read_text().strip())
        self.assertGreaterEqual(sys.version_info, (3, 13))

    def test_role_payloads_and_mirror_repair(self):
        self.install()
        codex = self.game / ".codex/agents"
        claude = self.game / ".claude/agents"
        self.assertEqual(ROLES, {p.stem for p in codex.glob("*.toml")})
        self.assertEqual(ROLES, {p.stem for p in claude.glob("*.md")})
        for role in ROLES:
            header, instructions = (claude / (role + ".md")).read_text(encoding="utf-8").split("\n---\n")
            self.assertIn("name: " + role, header)
            text = (codex / (role + ".toml")).read_text(encoding="utf-8")
            self.assertIn(instructions.strip(), text)
            config = tomllib.loads(text)
            self.assertEqual(config["name"], role)
            self.assertEqual(config["developer_instructions"].strip(), instructions.strip())
        for name in SKILLS:
            skill = Path("skills") / name / "SKILL.md"
            self.assertEqual((self.game / ".agents" / skill).read_bytes(),
                             (self.game / ".claude" / skill).read_bytes())
        target = self.game / ".claude/skills/implement/SKILL.md"
        original = target.read_bytes()
        target.write_bytes(b"old instructions")
        self.command("scripts/harness.py", "check", ok=False)
        self.command("scripts/sync_agents.py", "--write")
        self.assertEqual(original, target.read_bytes())
        self.command("scripts/harness.py", "check")

    def test_existing_file_prevents_partial_install(self):
        prior = self.game / "scripts/spec.py"
        prior.parent.mkdir(parents=True)
        prior.write_bytes(b"existing module")
        self.assertIn("scripts/spec.py", self.install(ok=False))
        self.assertEqual(b"existing module", prior.read_bytes())
        self.assertFalse((self.game / "AGENTS.md").exists())

    def test_refuse_symlink_to_external_directory(self):
        self.game.mkdir()
        outside = self.parent / "other game"
        outside.mkdir()
        try:
            os.symlink(str(outside), str(self.game / "scripts"), target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        self.install(ok=False)
        self.assertEqual([], list(outside.iterdir()))
        self.assertFalse((self.game / "AGENTS.md").exists())
