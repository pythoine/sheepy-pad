"""0.5.1: source, Help, Nuxpad donor, configuration and native-appearance guards."""
from __future__ import annotations
import ast
import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROGRAM = ROOT / "sheepy_pad"

class SourceWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = (PROGRAM / "app.py").read_text(encoding="utf-8")
        cls.root_readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_help_f1_uses_exact_root_readme_not_internal_document(self):
        a = self.app.split("    def _documentation_path(self)", 1)[1].split("    def open_documentation(", 1)[0]
        self.assertIn('self.runtime_paths.launcher_root / "README.md"', a)
        self.assertNotIn('"docs" / "README.md"', a)
        self.assertIn('"Documentation",', self.app)
        self.assertIn('QKeySequence("F1")', self.app)

    def test_shortcuts_are_live_and_native_with_nuxpad_token_matching(self):
        self.assertIn('def _shortcut_catalog(self)', self.app)
        self.assertIn('QKeySequence.SequenceFormat.NativeText', self.app)
        self.assertIn('"File": collect(self.file_menu)', self.app)
        self.assertIn('"Run": collect(self.run_menu)', self.app)
        self.assertIn('"Edit": collect(self.edit_menu)', self.app)
        self.assertIn('QComboBox(dialog)  # Native Qt appearance', self.app)
        self.assertIn('QTableWidget(len(rows), 2, dialog)', self.app)
        self.assertIn('setAlternatingRowColors(True)', self.app)
        self.assertIn('shortcut_query_matches(query, shortcut_tokens_value)', self.app)
        self.assertNotIn('ThemedComboBox', self.app)
        self.assertNotIn('dialog.setStyleSheet(', self.app)

    def test_shortcut_matching_nuxpad_fidelity(self):
        src=ast.parse(self.app)
        required=("shortcut_tokens","shortcut_query_matches")
        ns={"re":re,"_SHORTCUT_TOKEN_RE":re.compile(r"[a-z0-9]+|[^\w\s+]", re.I), "_SHORTCUT_TOKEN_ALIASES":{"control":"ctrl","ctrl":"ctrl","ctl":"ctrl"}}
        funcs=[n for n in src.body if isinstance(n,ast.FunctionDef) and n.name in required]
        self.assertEqual(len(funcs),2)
        exec(compile(ast.Module(body=funcs,type_ignores=[]),"<pure shortcuts>","exec"),ns)
        self.assertTrue(ns["shortcut_query_matches"]("shift ctrl 1",ns["shortcut_tokens"]("Ctrl+Shift+1")))
        self.assertTrue(ns["shortcut_query_matches"]("ctl + l",ns["shortcut_tokens"]("Ctrl+L")))
        self.assertFalse(ns["shortcut_query_matches"]("ctrl+f",ns["shortcut_tokens"]("Ctrl+L")))

    def test_repository_publisher_and_menu_labels(self):
        self.assertIn('GITHUB_URL = "https://github.com/pythoine/sheepy-pad"', self.app)
        self.assertIn('"App Drag-and-Drop"', self.app)
        self.assertIn('"<b>Configuration:</b>', self.app)
        self.assertIn('"brunonlinespace</a>)<br>"', self.app)
        component=json.loads((ROOT/'suite-pythoine-component.json').read_text())
        self.assertEqual(component['repository'],'https://github.com/pythoine/sheepy-pad')
        self.assertEqual(component['appstream_id'],'io.github.brunonlinespace.sheepy-pad')
        for name in ('Sheepy Pad:', 'Issues:', 'Suite Pythoine:', 'Publisher:'):
            self.assertIn(name,self.root_readme)

    def test_screenshots_in_correct_readme_section(self):
        a=self.root_readme.index('## What Sheepy Pad is')
        b=self.root_readme.index('## Highlights')
        section=self.root_readme[a:b]
        self.assertIn('https://raw.githubusercontent.com/pythoine/.github/main/screenshots/sheepy-pad/screenshot-sheepy-launcher.png',section)
        self.assertIn('https://raw.githubusercontent.com/pythoine/.github/main/screenshots/sheepy-pad/screenshot-sheepy-editor.png',section)

    def test_packaging_and_breeze_are_absent(self):
        self.assertFalse((PROGRAM/'packaging').exists())
        self.assertFalse((PROGRAM/'assets/styles').exists())
        self.assertFalse((PROGRAM/'docs/APPIMAGE_THEMES.md').exists())
        self.assertNotIn('--appimage-theme',self.app)
        self.assertNotIn('appimage_theme',self.app)
        self.assertIn('"Dark Editor"',self.app)

if __name__ == '__main__': unittest.main()
