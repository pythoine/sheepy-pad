#!/usr/bin/env python3
"""Regressions for 0.4.5/0.4.6 safe preference commits and bounded user tools."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from sheepy_pad.preferences_store import (
    PreferencesConflictError,
    PreferencesWriteError,
    save_preferences,
)
from sheepy_pad.script_library import MAX_CUSTOM_SNIPPETS, custom_entries_from_preferences
from sheepy_pad.script_runtime import normalise_environment_profiles


class PreferencesStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "settings" / "sheepy-pad.json"

    def read(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def test_initial_write_and_permissions(self) -> None:
        save_preferences(self.path, {}, {"dark_editor": True})
        self.assertEqual(self.read(), {"dark_editor": True})
        if os.name == "posix":
            self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(self.path.parent.stat().st_mode & 0o777, 0o700)

    def test_independent_windows_do_not_revert_each_other(self) -> None:
        initial = {"dark_editor": True, "show_line_numbers": True}
        save_preferences(self.path, {}, initial)
        first = dict(initial)
        first["dark_editor"] = False
        save_preferences(self.path, initial, first)
        second = dict(initial)
        second["show_line_numbers"] = False
        save_preferences(self.path, initial, second)
        self.assertEqual(self.read(), {"dark_editor": False, "show_line_numbers": False})
        # The second window's later change must still preserve first's choice.
        second["show_line_numbers"] = True
        save_preferences(self.path, {**initial, "show_line_numbers": False}, second)
        self.assertFalse(self.read()["dark_editor"])

    def test_concurrent_independent_writers(self) -> None:
        save_preferences(self.path, {}, {"theme": "dark"})
        with ThreadPoolExecutor(max_workers=8) as pool:
            futures = [pool.submit(save_preferences, self.path, {"theme": "dark"},
                                   {"theme": "dark", f"setting_{i}": i}) for i in range(8)]
            for future in futures:
                future.result()
        stored = self.read()
        for i in range(8):
            self.assertEqual(stored[f"setting_{i}"], i)

    def test_conflict_is_reported_and_does_not_overwrite(self) -> None:
        save_preferences(self.path, {}, {"font_size": 10})
        save_preferences(self.path, {"font_size": 10}, {"font_size": 12})
        with self.assertRaises(PreferencesConflictError):
            save_preferences(self.path, {"font_size": 10}, {"font_size": 13})
        self.assertEqual(self.read()["font_size"], 12)

    def test_replace_failure_keeps_existing_file_and_no_temp(self) -> None:
        save_preferences(self.path, {}, {"font_size": 10})
        with patch("sheepy_pad.preferences_store.os.replace", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(PreferencesWriteError, "disk full"):
                save_preferences(self.path, {"font_size": 10}, {"font_size": 11})
        self.assertEqual(self.read()["font_size"], 10)
        self.assertEqual(list(self.path.parent.glob("*.json.tmp")), [])

    def test_invalid_existing_configuration_is_not_overwritten(self) -> None:
        self.path.parent.mkdir()
        self.path.write_text("{oops", encoding="utf-8")
        with self.assertRaises(PreferencesWriteError):
            save_preferences(self.path, {}, {"font_size": 10})
        self.assertEqual(self.path.read_text(), "{oops")

    def test_config_symlink_not_overwritten(self) -> None:
        if not hasattr(os, "symlink"):
            self.skipTest("symlinks not supported")
        self.path.parent.mkdir()
        target = Path(self.temp.name) / "elsewhere.json"
        target.write_text('{"important": true}')
        self.path.symlink_to(target)
        with self.assertRaises(PreferencesWriteError):
            save_preferences(self.path, {}, {"font_size": 10})
        self.assertEqual(target.read_text(), '{"important": true}')


class BoundedToolsTests(unittest.TestCase):
    def test_eight_environment_profiles_including_default(self) -> None:
        raw = {f"Profile{i}": {"K": "V"} for i in range(9)}
        raw["Default"] = {"DEFAULT_VAR": "yes"}
        profiles = normalise_environment_profiles(raw)
        self.assertEqual(len(profiles), 8)
        self.assertEqual(profiles["Default"], {"DEFAULT_VAR": "yes"})

    def test_custom_entries_parser_remains_bounded(self) -> None:
        raw = [{"key": f"custom-{i}", "label": f"Example{i}",
                "suffix": ".py", "body": "pass\n"}
               for i in range(MAX_CUSTOM_SNIPPETS + 1)]
        self.assertEqual(len(custom_entries_from_preferences(raw)), MAX_CUSTOM_SNIPPETS)

    def test_live_window_baseline_uses_deep_copies(self) -> None:
        # In-place editing of favourites/profiles must not mutate the snapshot
        # used by changed-key persistence, or the commit would become a no-op.
        app = (Path(__file__).resolve().parents[1] / "app.py").read_text()
        self.assertIn("copy.deepcopy(self._preferences_payload())", app)
        self.assertIn("self._preferences_baseline = copy.deepcopy(data)", app)
        self.assertIn("if not self._save_preferences(report_error=False):", app)
        self.assertIn("self._preferences_disk_baseline", app)

    def test_ui_has_preflight_limits_before_truncating(self) -> None:
        app = (Path(__file__).resolve().parents[1] / "app.py").read_text()
        add = app[app.index("    def add_custom_snippet("):app.index("    def remove_custom_snippet(")]
        imported = app[app.index("    def import_snippets("):app.index("    def export_snippets(")]
        profiles = app[app.index("    def manage_environment_profiles("):app.index("    def run_with_arguments(")]
        self.assertIn("len(self.custom_library_entries) >= MAX_CUSTOM_SNIPPETS", add)
        self.assertLess(add.index("MAX_CUSTOM_SNIPPETS"), add.index("QInputDialog.getText"))
        self.assertIn("validate_snippet_collection(data)", imported)
        self.assertIn("len(combined) > MAX_CUSTOM_SNIPPETS", imported)
        self.assertLess(imported.index("len(combined) > MAX_CUSTOM_SNIPPETS"),
                        imported.index("self.custom_library_entries = list(combined)"))
        self.assertIn("len(profiles) >= 8", profiles)
        self.assertIn("if not self._save_preferences():", profiles)


if __name__ == "__main__":
    unittest.main()
