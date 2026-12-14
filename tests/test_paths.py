"""Tests for paths.py: OS config dir and bundled resources."""

import os
import re
import unittest
from pathlib import Path
from unittest import mock

import paths
from version import __version__

PROJECT_DIR = Path(__file__).resolve().parent.parent


class TestConfigDir(unittest.TestCase):
    def test_env_override_wins(self):
        with mock.patch.dict(os.environ, {paths.CONFIG_DIR_ENV_VAR: "/tmp/custom-cfg"}):
            self.assertEqual(paths.get_config_dir(), Path("/tmp/custom-cfg"))

    def test_linux_uses_xdg(self):
        env = {"XDG_CONFIG_HOME": "/tmp/xdg"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(paths.sys, "platform", "linux"):
            self.assertEqual(paths.get_config_dir(), Path("/tmp/xdg/botyaracalc"))

    def test_linux_falls_back_to_dot_config(self):
        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(paths.sys, "platform", "linux"), \
                mock.patch.object(Path, "home", return_value=Path("/home/tester")):
            self.assertEqual(
                paths.get_config_dir(), Path("/home/tester/.config/botyaracalc")
            )

    def test_macos_uses_application_support(self):
        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(paths.sys, "platform", "darwin"), \
                mock.patch.object(Path, "home", return_value=Path("/Users/tester")):
            self.assertEqual(
                paths.get_config_dir(),
                Path("/Users/tester/Library/Application Support/botyaracalc"),
            )

    def test_windows_uses_appdata(self):
        with mock.patch.dict(os.environ, {"APPDATA": r"C:\Users\tester\AppData\Roaming"}, clear=True), \
                mock.patch.object(paths.sys, "platform", "win32"):
            self.assertEqual(
                paths.get_config_dir(),
                Path(r"C:\Users\tester\AppData\Roaming") / "botyaracalc",
            )

    def test_config_file_is_inside_config_dir(self):
        with mock.patch.dict(os.environ, {paths.CONFIG_DIR_ENV_VAR: "/tmp/cfg"}):
            self.assertEqual(
                paths.get_config_file(), Path("/tmp/cfg/calculator_config.json")
            )


class TestResources(unittest.TestCase):
    def test_icon_resource_exists_in_repo(self):
        icon = paths.get_resource_path("icon.png")
        self.assertTrue(icon.exists(), f"icon not found: {icon}")
        self.assertIn("assets", icon.parts)

    def test_no_absolute_paths_in_source(self):
        """Guard: source must not contain machine-specific absolute paths."""
        pattern = re.compile(r"/home/user|/Users/|C:\\Users\\|/tmp/")
        for py_file in PROJECT_DIR.glob("*.py"):
            text = py_file.read_text(encoding="utf-8")
            self.assertIsNone(
                pattern.search(text),
                f"absolute path found in {py_file.name}",
            )


class TestVersion(unittest.TestCase):
    def test_version_format(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")


if __name__ == "__main__":
    unittest.main()
