"""Sheepy Pad 0.4.9 Unicode-position regression checks.

Pure indexing checks run without Qt. The Qt integration cases run on machines
with PyQt6 installed; source-only CI must report their skipped status.
"""
from __future__ import annotations

import importlib.util
import re
import unittest
from pathlib import Path

from sheepy_pad.utf16_positions import Utf16Offsets, utf16_length


class UnicodePositionConversionTests(unittest.TestCase):
    def test_ascii_and_bmp_positions_remain_unchanged(self):
        for text in ('', 'hello', 'é中\na\u0301'):
            offsets = Utf16Offsets(text)
            self.assertEqual(utf16_length(text), len(text))
            for index in range(len(text) + 1):
                self.assertEqual(offsets.to_qt(index), index)
                self.assertEqual(offsets.to_python(index), index)

    def test_supplementary_characters_and_boundaries(self):
        text = 'a🐑b😀print("x")\n\U00010437!'
        offsets = Utf16Offsets(text)
        self.assertEqual(utf16_length(text), len(text) + 3)
        for index in range(len(text) + 1):
            with self.subTest(index=index):
                self.assertEqual(offsets.to_python(offsets.to_qt(index)), index)
                self.assertEqual(offsets.to_qt(index),
                                 len(text[:index].encode('utf-16-le')) // 2)
        # An artificial interior-surrogate offset must not cut the codepoint.
        self.assertEqual(offsets.to_python(2), 1)
        self.assertEqual(offsets.to_python(-99), 0)
        self.assertEqual(offsets.to_qt(9999), utf16_length(text))

    def test_find_spans_and_replace_cursor_math(self):
        text = '# 🐑\nprint("🐑")\nprint("ok")'
        offsets = Utf16Offsets(text)
        spans = [(offsets.to_qt(m.start()), offsets.to_qt(m.end()))
                 for m in re.finditer('print', text)]
        self.assertEqual(len(spans), 2)
        self.assertEqual(spans[0][0], text.index('print') + 1)
        self.assertEqual(spans[0][1] - spans[0][0], 5)
        self.assertEqual(spans[1][0], text.rindex('print') + 2)

    def test_snippet_cursor_with_emoji(self):
        snippet = 'if True:\n    print("🐑")\n    '
        python_offset = len(snippet)
        self.assertEqual(Utf16Offsets(snippet).to_qt(python_offset),
                         python_offset + 1)

    def test_all_short_binary_supplementary_patterns(self):
        import itertools
        for n in range(6):
            for chars in itertools.product('a🐑', repeat=n):
                text = ''.join(chars)
                offsets = Utf16Offsets(text)
                for i in range(len(text) + 1):
                    self.assertEqual(offsets.to_python(offsets.to_qt(i)), i)


class UnicodeSourceBoundaryTests(unittest.TestCase):
    """Do not mistake source assertions for real Qt interaction tests."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        cls.app = (root / 'app.py').read_text()
        cls.editor = (root / 'code_editor.py').read_text()

    def test_search_offsets_converted_before_qt_selections(self):
        search_body = self.app.split('    def _refresh_search_matches(', 1)[1].split(
            '    def _apply_search_highlights(', 1)[0]
        self.assertIn('matches.append((offsets.to_qt(start), offsets.to_qt(end)))',
                      search_body)
        self.assertIn('selection.cursor.setPosition(start)', self.app)

    def test_snippet_cursor_and_editor_block_slicing_converted(self):
        self.assertIn('Utf16Offsets(text).to_qt(cursor_offset)', self.app)
        self.assertIn('Utf16Offsets(cursor.block().text()).to_python(cursor.positionInBlock())',
                      self.app)
        self.assertIn('Utf16Offsets(current_line).to_python(cursor.positionInBlock())',
                      self.editor)
        self.assertIn('offsets.to_qt(start)', self.editor)
        self.assertIn('mark_string(start - 3, len(text))', self.editor)


@unittest.skipUnless(importlib.util.find_spec('PyQt6'),
                     'PyQt6 not installed: real Qt integration test outstanding')
class QtUnicodeIntegrationTests(unittest.TestCase):
    def test_text_cursor_selects_intended_word_after_emoji(self):
        from PyQt6.QtGui import QTextCursor, QTextDocument
        text = '🐑 print("ok")'
        document = QTextDocument(text)
        offsets = Utf16Offsets(text)
        start = text.index('print')
        cursor = QTextCursor(document)
        cursor.setPosition(offsets.to_qt(start))
        cursor.setPosition(offsets.to_qt(start + 5), QTextCursor.MoveMode.KeepAnchor)
        self.assertEqual(cursor.selectedText(), 'print')

    def test_source_highlighter_styles_correct_offsets(self):
        from PyQt6.QtGui import QTextDocument
        from sheepy_pad.code_editor import PythonHighlighter
        document = QTextDocument('🐑 print("ok")')
        highlighter = PythonHighlighter(document, 'dark')
        highlighter.rehighlight()
        block = document.firstBlock()
        # A keyword format must land at the UTF-16 position of 'print'.
        formats = block.layout().formats()
        expected = Utf16Offsets(block.text()).to_qt(block.text().index('print'))
        self.assertTrue(any(f.start == expected and f.length >= 5 for f in formats))
        self.assertIsNotNone(highlighter)
