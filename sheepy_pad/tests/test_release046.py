#!/usr/bin/env python3
"""0.4.6 regressions: raw disk baselines and strict atomic import validation."""
from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sheepy_pad.preferences_store import (
    PreferencesConflictError, PreferencesWriteError, read_preferences, save_preferences,
)
from sheepy_pad.script_library import (
    BUILTIN_ENTRY_BY_KEY, MAX_CUSTOM_SNIPPETS, SnippetImportError,
    validate_snippet_collection, serialise_custom_entries,
)


class CorrectivePreferencesTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "settings" / "preferences.json"

    def store(self, value):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(value), encoding="utf-8")

    def load(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def test_missing_old_default_key_no_false_conflict(self):
        self.store({"unknown_plugin_setting": 42})
        baseline = {"word_wrap": False, "font_size": 10}
        edited = {**baseline, "word_wrap": True}
        save_preferences(self.path, baseline, edited,
                         disk_baseline={"unknown_plugin_setting": 42}, expected_exists=True)
        self.assertEqual(self.load(), {"unknown_plugin_setting": 42, "word_wrap": True})

    def test_clamped_old_setting_no_false_conflict(self):
        self.store({"font_size": 900})
        save_preferences(self.path, {"font_size": 72}, {"font_size": 14},
                         disk_baseline={"font_size": 900}, expected_exists=True)
        self.assertEqual(self.load(), {"font_size": 14})

    def test_real_same_key_conflict_after_normalisation(self):
        self.store({"font_size": 900})
        baseline = {"font_size": 72}
        original = {"font_size": 900}
        save_preferences(self.path, baseline, {"font_size": 14},
                         disk_baseline=original, expected_exists=True)
        with self.assertRaises(PreferencesConflictError):
            save_preferences(self.path, baseline, {"font_size": 16},
                             disk_baseline=original, expected_exists=True)
        self.assertEqual(self.load()["font_size"], 14)

    def test_remote_independent_change_survives(self):
        self.store({"font_size": 10, "dark_editor": True, "unknown": "kept"})
        baseline = {"font_size": 10, "dark_editor": True}
        save_preferences(self.path, baseline, {"font_size": 11, "dark_editor": True},
                         disk_baseline=self.load(), expected_exists=True)
        save_preferences(self.path, baseline, {"font_size": 10, "dark_editor": False},
                         disk_baseline={"font_size": 10, "dark_editor": True, "unknown": "kept"},
                         expected_exists=True)
        self.assertEqual(self.load(), {"font_size": 11, "dark_editor": False, "unknown": "kept"})

    def test_noop_checks_malformed_disk_without_rewrite(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text("{BAD", encoding="utf-8")
        with self.assertRaises(PreferencesWriteError):
            save_preferences(self.path, {"dark_editor": True}, {"dark_editor": True},
                             expected_exists=True)
        self.assertEqual(self.path.read_text(), "{BAD")

    def test_noop_does_not_overwrite_valid_remote_changes(self):
        self.store({"font_size": 20})
        before = self.path.stat().st_mtime_ns
        result = save_preferences(self.path, {"font_size": 10}, {"font_size": 10},
                                  disk_baseline={"font_size": 10}, expected_exists=True)
        self.assertEqual(result, {"font_size": 20})
        self.assertEqual(self.path.stat().st_mtime_ns, before)

    def test_deleted_loaded_file_not_recreated_on_noop(self):
        self.store({"dark_editor": True})
        self.path.unlink()
        with self.assertRaisesRegex(PreferencesWriteError, "removed"):
            save_preferences(self.path, {"dark_editor": True}, {"dark_editor": True},
                             expected_exists=True)
        self.assertFalse(self.path.exists())

    def test_deleted_loaded_file_not_recreated_on_change(self):
        self.store({"dark_editor": True})
        self.path.unlink()
        with self.assertRaises(PreferencesWriteError):
            save_preferences(self.path, {"dark_editor": True}, {"dark_editor": False},
                             expected_exists=True)
        self.assertFalse(self.path.exists())

    def test_new_user_missing_file_noop_allowed(self):
        self.assertEqual(save_preferences(self.path, {}, {}, expected_exists=False), {})
        self.assertFalse(self.path.exists())

    def test_corrupt_file_after_load_does_not_get_overwritten(self):
        self.store({"font_size": 10})
        self.path.write_text("{bad", encoding="utf-8")
        with self.assertRaises(PreferencesWriteError):
            save_preferences(self.path, {"font_size": 10}, {"font_size": 11},
                             disk_baseline={"font_size": 10}, expected_exists=True)
        self.assertEqual(self.path.read_text(), "{bad")

    def test_disk_write_failure_does_not_overwrite(self):
        self.store({"font_size": 10})
        with patch("sheepy_pad.preferences_store.os.replace", side_effect=OSError("full disk")):
            with self.assertRaises(PreferencesWriteError):
                save_preferences(self.path, {"font_size": 10}, {"font_size": 13},
                                 disk_baseline={"font_size": 10}, expected_exists=True)
        self.assertEqual(self.load(), {"font_size": 10})

    def test_read_preferences_distinguishes_invalid_json(self):
        self.store({"x": 1})
        self.assertEqual(read_preferences(self.path), {"x": 1})
        self.path.write_text("[5]", encoding="utf-8")
        with self.assertRaises(PreferencesWriteError):
            read_preferences(self.path)


class StrictImportTests(unittest.TestCase):
    def valid(self):
        return {"format": "sheepy-pad-snippets", "version": 1,
                "custom_snippets": [{"key": "custom-a", "label": "My script",
                                     "suffix": ".py", "body": "pass\n",
                                     "description": "Example"}],
                "favourites": ["custom-a"]}

    def test_roundtrip_export_format(self):
        entries, favourites = validate_snippet_collection(self.valid())
        self.assertEqual(serialise_custom_entries(entries), self.valid()["custom_snippets"])
        self.assertEqual(favourites, ["custom-a"])

    def test_valid_empty_collection_not_malformed(self):
        document = self.valid()
        document["custom_snippets"] = []
        document["favourites"] = []
        self.assertEqual(validate_snippet_collection(document), ([], []))

    def test_builtin_favourite_allowed(self):
        document = self.valid()
        key = next(iter(BUILTIN_ENTRY_BY_KEY))
        document["favourites"].append(key)
        _, fav = validate_snippet_collection(document)
        self.assertEqual(fav, ["custom-a", key])

    def test_invalid_imports_never_return_partial(self):
        cases = []
        document = self.valid()
        for val in (None, {}, "bad", ["bad"], 5):
            case = dict(document); case["custom_snippets"] = val; cases.append(case)
        for item in (None, 42, {}, {"key": "custom-z"},
                     {"key": "custom-z", "label": "z", "suffix": ".txt", "body": "pass"},
                     {"key": "custom-z", "label": "z", "suffix": ".py", "body": None}):
            case = dict(document); case["custom_snippets"] = [document["custom_snippets"][0], item]; cases.append(case)
        for case in cases:
            with self.subTest(case=case), self.assertRaises(SnippetImportError):
                validate_snippet_collection(case)

    def test_duplicate_custom_keys_rejected(self):
        document = self.valid()
        document["custom_snippets"] *= 2
        with self.assertRaises(SnippetImportError):
            validate_snippet_collection(document)

    def test_invalid_favourites_rejected(self):
        for favourites in (None, {}, [7], ["custom-does-not-exist"],
                           ["custom-a", "custom-a"]):
            document = self.valid()
            document["favourites"] = favourites
            with self.subTest(favourites=favourites), self.assertRaises(SnippetImportError):
                validate_snippet_collection(document)

    def test_collection_capacity_rejected_not_truncated(self):
        document = self.valid()
        document["custom_snippets"] = [
            {"key": f"custom-{i}", "label": f"x{i}", "suffix": ".py", "body": "pass"}
            for i in range(MAX_CUSTOM_SNIPPETS + 1)
        ]
        document["favourites"] = []
        with self.assertRaises(SnippetImportError):
            validate_snippet_collection(document)

    def test_bad_version_and_format_rejected(self):
        document = self.valid()
        for k, v in (("format", "wrong"), ("version", 2), ("version", True)):
            copy = dict(document); copy[k] = v
            with self.subTest(k=k,v=v), self.assertRaises(SnippetImportError):
                validate_snippet_collection(copy)


class UISourceSafetyTests(unittest.TestCase):
    """Static minimum gates when PyQt6 is absent; live GUI is a separate test."""

    def test_conflict_resolves_before_process_termination(self):
        app = (Path(__file__).resolve().parents[1] / "app.py").read_text()
        # Select the main-window close handler, not a child checker dialog's handler.
        close = app.split("class SheepyPadWindow(QMainWindow):", 1)[1].split("    def closeEvent(self, event)", 1)[1].split("\n\ndef parse_arguments(")[0]
        self.assertLess(close.index("_save_preferences(report_error=False)"),
                        close.index("self.process.terminate()"))
        self.assertIn('choice == "reload"', close)
        self.assertIn('choice != "discard"', close)
        self.assertIn("event.ignore()", close)

    def test_import_rollback_precedes_success_message(self):
        app = (Path(__file__).resolve().parents[1] / "app.py").read_text()
        imp = app.split("    def import_snippets(self)")[1].split("    def export_snippets(self)")[0]
        self.assertLess(imp.index("validate_snippet_collection(data)"),
                        imp.index("self.custom_library_entries = list(combined)"))
        self.assertLess(imp.index("if not self._save_preferences()"),
                        imp.index('self.show_status("Imported Sheepy Pad snippets.")'))
        self.assertIn("self.custom_library_entries = previous_entries", imp)
        self.assertIn("Empty Snippet Collection", imp)

    def test_run_arguments_requires_persistence(self):
        app = (Path(__file__).resolve().parents[1] / "app.py").read_text()
        run = app.split("    def run_with_arguments(self)")[1].split("    def syntax_lint_check(self)")[0]
        self.assertIn("if not self._save_preferences():", run)
        self.assertLess(run.index("if not self._save_preferences():"),
                        run.index("return self._start_script_with_settings("))


if __name__ == "__main__":
    unittest.main()
