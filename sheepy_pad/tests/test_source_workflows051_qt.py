"""Optional native Qt acceptance for the user-requested 0.5.1 workflows.

Run with QT_QPA_PLATFORM=offscreen on a host with PyQt6. These are deliberately
skipped rather than presented as passed when that dependency is unavailable.
"""
from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    from PyQt6.QtWidgets import QApplication, QComboBox, QDialog, QLabel, QLineEdit, QTableWidget
    from sheepy_pad.app import SheepyPadWindow
except ImportError:
    QApplication = None


@unittest.skipIf(QApplication is None, "PyQt6 not installed")
class NativeWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp_home = tempfile.TemporaryDirectory()
        self.home_patch = patch.dict(os.environ, {"HOME": self.temp_home.name})
        self.home_patch.start()
        self.window = SheepyPadWindow()

    def tearDown(self):
        for child in self.window.findChildren(QDialog):
            child.close()
        self.window.close()
        self.app.processEvents()
        self.home_patch.stop()
        self.temp_home.cleanup()

    def test_nuxpad_shortcut_inventory_fuzzy_and_menu_filter(self):
        self.window.show_shortcuts_dialog()
        dialog = self.window.shortcuts_dialog
        self.assertIsNotNone(dialog)
        table = dialog.findChild(QTableWidget)
        combo = dialog.findChild(QComboBox, "keyboardShortcutsMenu")
        search = next(x for x in dialog.findChildren(QLineEdit) if x.accessibleName() == "Search keyboard shortcuts")
        self.assertEqual(table.columnCount(), 2)
        self.assertGreater(table.rowCount(), 15)
        self.assertIn("Run", [combo.itemText(i) for i in range(combo.count())])
        search.setText("ctrl shift 1")
        self.app.processEvents()
        visible = [i for i in range(table.rowCount()) if not table.isRowHidden(i)]
        self.assertTrue(visible)
        combo.setCurrentText("Run")
        self.app.processEvents()
        self.assertTrue(any(not table.isRowHidden(i) for i in range(table.rowCount())))
        search.setText("xvzy no such command")
        self.app.processEvents()
        self.assertFalse(table.isVisible())

    def test_f1_uses_root_readme_and_about_details_are_correct(self):
        path = self.window._documentation_path()
        self.assertEqual(path, Path(__file__).resolve().parents[2] / "README.md")
        with patch.object(self.window.runtime_launcher, "open_path", return_value=True) as opened:
            self.assertTrue(self.window.open_documentation())
            opened.assert_called_once_with(path)
        self.window.show_about_dialog()
        details = " ".join(label.text() for label in self.window.about_dialog.findChildren(QLabel))
        self.assertIn("Configuration:", details)
        self.assertIn("Bruno Machado", details)
        self.assertIn("brunonlinespace</a>)", details)
        self.assertIn("github.com/pythoine/sheepy-pad", details)


if __name__ == "__main__":
    unittest.main()
