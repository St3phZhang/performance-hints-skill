"""Regression checks for install defaults, backups, and failure recovery."""
from __future__ import annotations
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest import mock

SPEC = importlib.util.spec_from_file_location("skill_install", Path(__file__).with_name("install.py"))
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.source = self.base / "source"
        (self.source / "agents").mkdir(parents=True)
        (self.source / "references").mkdir()
        self.original = "---\nname: performance-hints\ndescription: Explicit performance work.\n---\n# Body\n"
        (self.source / "SKILL.md").write_text(self.original)
        (self.source / "agents" / "openai.yaml").write_text("policy:\n  allow_implicit_invocation: false\n")
        (self.source / "references" / "rule.md").write_text("A rule with its conditions.\n")
        self.destination = self.base / "host" / "skills" / "performance-hints"

    def test_codex_keeps_explicit_policy_and_canonical_body(self):
        installer.install(self.source, self.destination, "codex")
        self.assertEqual((self.destination / "SKILL.md").read_text(), self.original)
        self.assertIn("allow_implicit_invocation: false", (self.destination / "agents" / "openai.yaml").read_text())

    def test_claude_adds_manual_invocation_without_mutating_source(self):
        installer.install(self.source, self.destination, "claude")
        self.assertIn("disable-model-invocation: true\n---", (self.destination / "SKILL.md").read_text())
        self.assertEqual((self.source / "SKILL.md").read_text(), self.original)

    def test_existing_installation_is_preserved_by_default(self):
        installer.install(self.source, self.destination, "codex")
        (self.destination / "custom.txt").write_text("keep")
        with self.assertRaises(ValueError):
            installer.install(self.source, self.destination, "claude")
        self.assertEqual((self.destination / "custom.txt").read_text(), "keep")

    def test_replace_keeps_backup_outside_skill_discovery(self):
        installer.install(self.source, self.destination, "codex")
        (self.destination / "custom.txt").write_text("keep")
        backup = installer.install(self.source, self.destination, "claude", True, self.base / "backups")
        self.assertEqual((backup / "custom.txt").read_text(), "keep")
        self.assertFalse(backup.is_relative_to(self.destination.parent))
        self.assertIn("disable-model-invocation: true", (self.destination / "SKILL.md").read_text())

    def test_failed_final_rename_restores_previous_installation(self):
        installer.install(self.source, self.destination, "codex")
        (self.destination / "custom.txt").write_text("keep")
        original_rename = Path.rename
        def fail_stage(path, target):
            if path.name.startswith(".performance-hints-stage-"):
                raise OSError("simulated final rename failure")
            return original_rename(path, target)
        with mock.patch.object(Path, "rename", fail_stage):
            with self.assertRaises(OSError):
                installer.install(self.source, self.destination, "claude", True, self.base / "backups")
        self.assertEqual((self.destination / "custom.txt").read_text(), "keep")
        self.assertFalse(list(self.destination.parent.glob(".performance-hints-stage-*")))

    def test_rejects_destination_symlink(self):
        self.destination.parent.mkdir(parents=True)
        self.destination.symlink_to(self.source, target_is_directory=True)
        with self.assertRaises(ValueError):
            installer.install(self.source, self.destination, "codex", True)

    def test_rejects_source_symlink(self):
        (self.source / "references" / "external.md").symlink_to(self.source / "SKILL.md")
        with self.assertRaises(ValueError):
            installer.install(self.source, self.destination, "codex")

    def test_rejects_nested_destination(self):
        with self.assertRaises(ValueError):
            installer.install(self.source, self.source / "performance-hints", "codex")

    def test_rejects_file_destination(self):
        self.destination.parent.mkdir(parents=True)
        self.destination.write_text("keep")
        with self.assertRaises(ValueError):
            installer.install(self.source, self.destination, "codex", True)
        self.assertEqual(self.destination.read_text(), "keep")

    def test_rejects_backup_inside_installation(self):
        installer.install(self.source, self.destination, "codex")
        with self.assertRaises(ValueError):
            installer.install(self.source, self.destination, "claude", True, self.destination / "backups")
        self.assertEqual((self.destination / "SKILL.md").read_text(), self.original)

    def test_project_path_is_host_specific(self):
        with mock.patch.object(Path, "cwd", return_value=self.base):
            self.assertEqual(installer.destination_for("codex", "project", None), self.base / ".agents" / "skills" / "performance-hints")
            self.assertEqual(installer.destination_for("claude", "project", None), self.base / ".claude" / "skills" / "performance-hints")

    def test_portable_requires_explicit_destination(self):
        with self.assertRaises(ValueError):
            installer.destination_for("portable", "user", None)


if __name__ == "__main__":
    unittest.main()
