"""Sidebar persistence regressions using real preference methods and disk I/O.

The headless cases execute the selected SheepyPadWindow methods unchanged,
with font/widget stand-ins. They are not a replacement for the optional Qt
window integration cases below.
"""
from __future__ import annotations

import ast
import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from sheepy_pad.file_io import (
    FileTooLargeError, UnsupportedFileError, path_lexists, read_regular_file,
)
from sheepy_pad.preferences_store import (
    PreferencesConflictError, PreferencesWriteError, read_preferences, save_preferences,
)
from sheepy_pad.script_library import (
    SUPPORTED_LIBRARY_SUFFIXES, custom_entries_from_preferences,
    legacy_collection_issues, normalise_favourites, serialise_custom_entries,
)
from sheepy_pad.script_runtime import SUPPORTED_SCRIPT_SUFFIXES, normalise_environment_profiles


def preference_window_type():
    source = Path(__file__).resolve().parents[1] / "app.py"
    tree = ast.parse(source.read_text(encoding="utf-8"))
    window = next(n for n in tree.body if isinstance(n, ast.ClassDef)
                  and n.name == "SheepyPadWindow")
    names = {
        "_load_preferences", "_preferences_payload", "_save_preferences",
        "_apply_library_position", "set_library_position",
        "set_library_sidebar_hidden", "toggle_library_shortcut", "cycle_library_position",
    }
    methods = [n for n in window.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in methods} == names
    ns = dict(globals())
    ns.update(
        QFontDatabase=SimpleNamespace(
            SystemFont=SimpleNamespace(FixedFont=0),
            systemFont=lambda _: SimpleNamespace(family=lambda: "monospace"),
        ),
        QFont=SimpleNamespace(Weight=SimpleNamespace(Normal=400, Thin=100, Black=900)),
        MAX_CONFIG_SIZE=1024 * 1024,
        _ABSENT_PREFERENCE=object(),
    )
    exec(compile(ast.Module(body=methods, type_ignores=[]), str(source), "exec"), ns)
    return type("PreferenceWindow", (), {name: ns[name] for name in names})


class SidebarPersistenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "settings" / "sheepy-pad.json"
        self.window_type = preference_window_type()

    def open_window(self, active=True):
        window = self.window_type()
        window.config_file = self.path
        window.runtime_paths = SimpleNamespace(legacy_config_paths=())
        window.document_active = active
        window.library_sidebar = Mock()
        window.editor_workspace = Mock()
        window.editor_workspace.width.return_value = 940
        window.library_position_actions = {p: Mock() for p in ("left", "right", "disabled")}
        window.show_status = Mock()
        window.activateWindow = Mock()
        window.show_library_dialog = Mock()
        window.library_dialog = None
        window._load_preferences()
        window._apply_library_position()
        return window

    def seed(self, **values):
        save_preferences(self.path, {}, values)

    def test_hidden_and_shown_round_trip_each_side(self):
        for side in ("left", "right"):
            with self.subTest(side=side):
                if self.path.exists():
                    self.path.unlink()
                self.seed(library_position=side, library_width=325)
                window = self.open_window()
                window.library_sidebar.show.assert_called_once_with()
                window.set_library_sidebar_hidden(True)
                self.assertIs(read_preferences(self.path)["library_sidebar_hidden"], True)
                window = self.open_window()
                window.library_sidebar.hide.assert_called_once_with()
                window.library_sidebar.show.assert_not_called()
                self.assertEqual(window.library_position, side)
                self.assertEqual(window.library_width, 325)
                window.toggle_library_shortcut()
                self.assertIs(read_preferences(self.path)["library_sidebar_hidden"], False)
                window = self.open_window()
                window.library_sidebar.show.assert_called_once_with()
                window.editor_workspace.insertWidget.assert_called_once_with(
                    0 if side == "left" else 1, window.library_sidebar
                )

    def test_start_page_does_not_change_saved_visibility(self):
        for hidden in (False, True):
            with self.subTest(hidden=hidden):
                if self.path.exists():
                    self.path.unlink()
                self.seed(library_position="right", library_sidebar_hidden=hidden)
                before = self.path.read_bytes()
                window = self.open_window(active=False)
                window.library_sidebar.hide.assert_called_once_with()
                window.toggle_library_shortcut()
                self.assertTrue(window._save_preferences())
                self.assertEqual(self.path.read_bytes(), before)
                window.library_sidebar.reset_mock()
                window.document_active = True
                window._apply_library_position()
                if hidden:
                    window.library_sidebar.hide.assert_called_once_with()
                    window.library_sidebar.show.assert_not_called()
                else:
                    window.library_sidebar.show.assert_called_once_with()

    def test_explicit_placement_reopens_hidden_sidebar(self):
        self.seed(library_position="right", library_sidebar_hidden=True)
        window = self.open_window()
        window.set_library_position("left")
        saved = read_preferences(self.path)
        self.assertEqual(saved["library_position"], "left")
        self.assertIs(saved["library_sidebar_hidden"], False)
        self.open_window().library_sidebar.show.assert_called_once_with()

    def test_floating_only_does_not_toggle_embedded_visibility(self):
        self.seed(library_position="disabled", library_sidebar_hidden=True)
        before = self.path.read_bytes()
        window = self.open_window()
        window.library_sidebar.hide.assert_called_once_with()
        window.toggle_library_shortcut()
        window.show_library_dialog.assert_called_once_with()
        window.library_dialog = Mock()
        window.library_dialog.isVisible.return_value = True
        window.toggle_library_shortcut()
        window.library_dialog.close.assert_called_once_with()
        self.assertEqual(self.path.read_bytes(), before)

    def test_legacy_or_invalid_visibility_defaults_to_shown(self):
        for value in (None, "true", 1, []):
            with self.subTest(value=value):
                if self.path.exists():
                    self.path.unlink()
                self.seed(library_position="left", library_sidebar_hidden=value)
                window = self.open_window()
                window.library_sidebar.show.assert_called_once_with()
                window.toggle_library_shortcut()
                self.assertIs(read_preferences(self.path)["library_sidebar_hidden"], True)

    def test_four_stage_cycle_and_saved_direction(self):
        self.seed(library_position="left")
        window = self.open_window()
        for position, next_side in (("disabled", "right"), ("right", "right"),
                                    ("disabled", "left"), ("left", "left")):
            with self.subTest(position=position, next_side=next_side):
                previous = window.library_position
                window.library_sidebar.reset_mock()
                window.show_library_dialog.reset_mock()
                if previous == "disabled":
                    window.library_dialog = Mock()
                    window.library_dialog.isVisible.return_value = True
                window.cycle_library_position()
                self.assertEqual(window.library_position, position)
                self.assertEqual(window.library_cycle_next_sidebar, next_side)
                saved = read_preferences(self.path)
                self.assertEqual(saved["library_position"], position)
                self.assertEqual(saved["library_cycle_next_sidebar"], next_side)
                if position == "disabled":
                    window.library_sidebar.hide.assert_called_once_with()
                    window.show_library_dialog.assert_called_once_with()
                else:
                    window.library_dialog.close.assert_called_once_with()
                    window.library_sidebar.show.assert_called_once_with()
                # Reload each step; the two floating phases must remain distinct.
                window = self.open_window()
                self.assertEqual(window.library_cycle_next_sidebar, next_side)

    def test_default_floating_cycles_to_left_and_manual_selection_sets_direction(self):
        self.seed(library_position="disabled")
        window = self.open_window()
        window.cycle_library_position()
        self.assertEqual(window.library_position, "left")
        window.set_library_position("right")
        window.set_library_position("disabled")
        self.assertEqual(window.library_cycle_next_sidebar, "left")
        window.cycle_library_position()
        self.assertEqual(window.library_position, "left")

    def test_cycle_from_hidden_sidebar_reveals_selected_presentation(self):
        self.seed(library_position="left", library_sidebar_hidden=True)
        window = self.open_window()
        window.cycle_library_position()
        window.show_library_dialog.assert_called_once_with()
        self.assertEqual(window.library_position, "disabled")
        window.cycle_library_position()
        self.assertEqual(window.library_position, "right")
        window.library_sidebar.show.assert_called_once_with()
        self.assertFalse(window._library_sidebar_shortcut_hidden)

    def test_cycle_never_shows_embedded_sidebar_on_start_page(self):
        self.seed(library_position="left")
        window = self.open_window(active=False)
        window.cycle_library_position()
        window.show_library_dialog.assert_called_once_with()
        window.cycle_library_position()
        self.assertEqual(window.library_position, "right")
        window.library_sidebar.show.assert_not_called()
        window.document_active = True
        window._apply_library_position()
        window.library_sidebar.show.assert_called_once_with()

    def test_unrelated_save_from_stale_window_preserves_visibility(self):
        self.seed(library_position="left")
        first, stale = self.open_window(), self.open_window()
        first.set_library_sidebar_hidden(True)
        stale.word_wrap = True
        self.assertTrue(stale._save_preferences())
        saved = read_preferences(self.path)
        self.assertIs(saved["library_sidebar_hidden"], True)
        self.assertIs(saved["word_wrap"], True)


try:
    from PyQt6.QtWidgets import QApplication
    from sheepy_pad.app import SheepyPadWindow
except ImportError:
    QApplication = None


@unittest.skipIf(QApplication is None, "PyQt6 not installed")
class SidebarQtIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication([])

    def test_keyboard_cycle_and_f9_from_focused_floating_library(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtTest import QTest
        with tempfile.TemporaryDirectory() as home, patch.dict(
            os.environ, {"HOME": home, "APPDATA": home}
        ):
            script = Path(home) / "test.py"
            script.write_text("pass\n", encoding="utf-8")
            window = SheepyPadWindow(script)
            try:
                window.show()
                window.activateWindow()
                window.set_library_position("left")
                self.app.processEvents()
                # Dynamic menu inventory must expose the two actual actions.
                shortcuts = {action.shortcut().toString() for _, action in
                             window._shortcut_catalog()["Run"]}
                self.assertIn("F9", shortcuts)
                self.assertIn("Shift+F9", shortcuts)
                self.assertNotIn("Ctrl+L", shortcuts)
                for position in ("disabled", "right", "disabled", "left"):
                    if window.library_dialog is not None:
                        target = window.library_dialog.panel.search_input
                        window.library_dialog.activateWindow()
                    else:
                        target = window.editor
                        window.activateWindow()
                    target.setFocus()
                    self.app.processEvents()
                    QTest.keyClick(target, Qt.Key.Key_F9, Qt.KeyboardModifier.ShiftModifier)
                    self.app.processEvents()
                    self.assertEqual(window.library_position, position)
                    if position == "disabled":
                        self.assertIsNotNone(window.library_dialog)
                        self.assertTrue(window.library_dialog.isVisible())
                        self.assertTrue(window.library_sidebar.isHidden())
                    else:
                        self.assertTrue(window.library_sidebar.isVisible())
                        self.assertIsNone(window.library_dialog)
                window.cycle_library_position()
                self.app.processEvents()
                dialog = window.library_dialog
                dialog.activateWindow()
                dialog.panel.search_input.setFocus()
                self.app.processEvents()
                QTest.keyClick(dialog.panel.search_input, Qt.Key.Key_F9)
                self.app.processEvents()
                self.assertIsNone(window.library_dialog)
                self.assertEqual(window.library_position, "disabled")
            finally:
                if window.library_dialog is not None:
                    window.library_dialog.close()
                window.close()
                self.app.processEvents()

    def test_close_button_and_shortcut_across_window_restarts(self):
        with tempfile.TemporaryDirectory() as home, patch.dict(
            os.environ, {"HOME": home, "APPDATA": home}
        ):
            script = Path(home) / "test.py"
            script.write_text("pass\n", encoding="utf-8")
            for side in ("left", "right"):
                with self.subTest(side=side):
                    window = SheepyPadWindow(script)
                    try:
                        window.show()
                        window.set_library_position(side)
                        self.app.processEvents()
                        self.assertTrue(window.library_sidebar.isVisible())
                        window.library_sidebar.close_button.click()
                        self.assertTrue(window.library_sidebar.isHidden())
                        self.assertEqual(window.library_position, side)
                    finally:
                        window.close()
                        self.app.processEvents()
                    window = SheepyPadWindow(script)
                    try:
                        window.show()
                        self.app.processEvents()
                        self.assertTrue(window.library_sidebar.isHidden())
                        self.assertEqual(window.library_position, side)
                        window.toggle_library_shortcut()
                        self.app.processEvents()
                        self.assertTrue(window.library_sidebar.isVisible())
                    finally:
                        window.close()
                        self.app.processEvents()
                    window = SheepyPadWindow()
                    try:
                        window.show()
                        self.app.processEvents()
                        self.assertTrue(window.library_sidebar.isHidden())
                        self.assertTrue(window.load_file(script, check_changes=False))
                        self.app.processEvents()
                        self.assertTrue(window.library_sidebar.isVisible())
                        self.assertEqual(window.editor_workspace.indexOf(window.library_sidebar),
                                         0 if side == "left" else 1)
                    finally:
                        window.close()
                        self.app.processEvents()


if __name__ == "__main__":
    unittest.main()
