"""Tests for settings persistence (uses a temp dir, never the real config)."""

import json
import tempfile
import unittest
from pathlib import Path

from settings_manager import SettingsManager
from translations import Language


class TestSettingsManager(unittest.TestCase):
    def test_save_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            manager = SettingsManager(config_dir=Path(tmp))
            manager.set_theme("dark")
            manager.set_language(Language.RUSSIAN)
            manager.add_to_history("2+2", "4")

            reloaded = SettingsManager(config_dir=Path(tmp))
            self.assertEqual(reloaded.get_theme(), "dark")
            self.assertEqual(reloaded.get_language(), Language.RUSSIAN)
            self.assertEqual(reloaded.get_history(), ["2+2 = 4"])

    def test_unknown_keys_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_file = Path(tmp) / "calculator_config.json"
            config_file.write_text(
                json.dumps({"theme": "dark", "future_option": 123}),
                encoding="utf-8",
            )
            manager = SettingsManager(config_dir=Path(tmp))
            self.assertEqual(manager.get_theme(), "dark")

    def test_config_is_not_written_to_project_root(self):
        """Default config dir must be the OS config dir, not the repo root."""
        from paths import get_config_dir

        repo_root = Path(__file__).resolve().parent.parent
        self.assertNotEqual(get_config_dir(), repo_root)

    def test_duplicate_history_is_not_added(self):
        """Adding the same history item twice should not create duplicates."""
        with tempfile.TemporaryDirectory() as tmp:
            manager = SettingsManager(config_dir=Path(tmp))
            manager.add_to_history("2+2", "4")
            manager.add_to_history("2+2", "4")  # Duplicate
            manager.add_to_history("3+3", "6")

            history = manager.get_history()
            self.assertEqual(len(history), 2)
            self.assertEqual(history[0], "3+3 = 6")
            self.assertEqual(history[1], "2+2 = 4")

    def test_duplicate_history_with_different_order(self):
        """Same calculation with operands in different order is not a duplicate."""
        with tempfile.TemporaryDirectory() as tmp:
            manager = SettingsManager(config_dir=Path(tmp))
            manager.add_to_history("2+3", "5")
            manager.add_to_history("3+2", "5")  # Different expression

            history = manager.get_history()
            self.assertEqual(len(history), 2)


if __name__ == "__main__":
    unittest.main()
