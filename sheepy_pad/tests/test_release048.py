# Sheepy Pad 0.4.8 — execution-tool correctness regression tests
# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sheepy_pad.script_runtime import (
    format_environment_lines,
    parse_environment_lines,
    validated_working_directory,
)


class EnvironmentValueFidelityTests(unittest.TestCase):
    def test_preserves_all_whitespace_after_equals(self):
        values = parse_environment_lines(
            'FIRST=  hello  \nSECOND=value  \nTAB=\tvalue\t\nEMPTY=\nEQ=a=b\n'
        )
        self.assertEqual(values, {
            'FIRST': '  hello  ', 'SECOND': 'value  ', 'TAB': '\tvalue\t',
            'EMPTY': '', 'EQ': 'a=b',
        })
        self.assertEqual(parse_environment_lines(format_environment_lines(values)), values)

    def test_ignores_comments_and_blank_lines_without_changing_values(self):
        self.assertEqual(parse_environment_lines(
            '   # comment\n \t \n KEY =  exact  \n#another\n'
        ), {'KEY': '  exact  '})

    def test_rejects_bad_keys_and_bounded_values(self):
        with self.assertRaises(ValueError):
            parse_environment_lines('bad-name=value')
        with self.assertRaises(ValueError):
            parse_environment_lines('X=' + 'a' * 1537)
        self.assertEqual(parse_environment_lines('X=' + ' ' * 1536)['X'], ' ' * 1536)
        with self.assertRaises(ValueError):
            parse_environment_lines('\n'.join(f'K_{i}=v' for i in range(17)))

    def test_comment_character_inside_value_is_data(self):
        self.assertEqual(parse_environment_lines('KEY=#not a comment   '),
                         {'KEY': '#not a comment   '})


class WorkingDirectoryTests(unittest.TestCase):
    def test_rejects_blank_whitespace_and_ambiguous_cwd(self):
        for invalid in ('', '  ', '\t', '.', './', Path('')):
            with self.subTest(invalid=repr(invalid)), self.assertRaises(ValueError):
                validated_working_directory(invalid)

    def test_existing_directory_accepted_and_canonicalised(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(validated_working_directory(directory), Path(directory).resolve())
            self.assertEqual(validated_working_directory(f'  {directory}  '),
                             Path(directory).resolve())

    def test_nonexistent_directory_and_file_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            file = root / 'script.py'
            file.write_text('pass')
            for invalid in (root / 'missing', file):
                with self.subTest(invalid=str(invalid)), self.assertRaises(ValueError):
                    validated_working_directory(invalid)

    def test_directory_removed_after_browsing_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            selected = Path(directory) / 'selected'
            selected.mkdir()
            self.assertEqual(validated_working_directory(selected), selected.resolve())
            selected.rmdir()
            with self.assertRaises(ValueError):
                validated_working_directory(selected)

    def test_nul_in_path_is_rejected(self):
        with self.assertRaises(ValueError):
            validated_working_directory('bad\x00dir')


class NonBlockingCheckerSourceContractTests(unittest.TestCase):
    """Static guards; a real PyQt6 interactive test remains an acceptance gate."""

    @classmethod
    def setUpClass(cls):
        cls.app = (Path(__file__).resolve().parents[1] / 'app.py').read_text()
        cls.dialog = cls.app.split('class SyntaxLintDialog(QDialog):', 1)[1].split(
            'class SheepyPadWindow(QMainWindow):', 1)[0]
        cls.check = cls.app.split('    def syntax_lint_check(self) -> bool:', 1)[1].split(
            '    def _start_script_with_settings(', 1)[0]

    def test_uses_independent_qprocess_not_blocking_subprocess(self):
        self.assertNotIn('subprocess.run(', self.check)
        self.assertIn('self._process = QProcess(self)', self.dialog)
        self.assertIn('self._process.finished.connect(', self.dialog)
        self.assertIn('self._process.readyReadStandardOutput.connect(', self.dialog)
        self.assertIn('self._process.setProcessEnvironment(', self.dialog)
        self.assertIn('dialog.begin()', self.check)
        self.assertIn('dialog.show()', self.check)
        self.assertIn('self.process = QProcess(self)', self.app)

    def test_timeout_cancel_close_and_output_are_bounded(self):
        self.assertIn('SYNTAX_TIMEOUT_MS = 15_000', self.dialog)
        self.assertIn('LINT_TIMEOUT_MS = 30_000', self.dialog)
        self.assertIn('MAX_DISPLAY_CHARACTERS = 20_000', self.dialog)
        self.assertIn('self._process.kill()', self.dialog)
        self.assertIn('self._timeout.timeout.connect(self._timed_out)', self.dialog)
        self.assertIn('def closeEvent(self, event)', self.dialog)
        self.assertIn('self._process.waitForFinished(1000)', self.dialog)

    def test_existing_optional_linters_and_languages_not_expanded(self):
        self.assertIn('"ruff"', self.check)
        self.assertIn('"shellcheck"', self.check)
        self.assertIn('"fish"', self.check)
        self.assertIn('"python"', self.check)
        self.assertIn('"zsh"', self.check)

    def test_main_window_closes_checker_after_user_approves_close(self):
        closing = self.app.split('class SheepyPadWindow(QMainWindow):', 1)[1].split(
            '    def closeEvent(self, event)', 1)[1].split('\n\ndef parse_arguments(', 1)[0]
        self.assertLess(closing.index('_save_preferences(report_error=False)'),
                        closing.index('self._syntax_lint_dialog.close()'))
        self.assertLess(closing.index('self._syntax_lint_dialog.close()'),
                        closing.index('self.process.terminate()'))

    def test_validates_working_directory_before_dialog_accept(self):
        selecting = self.app.split('    def select_working_directory(self)',1)[1].split(
            '    def manage_environment_profiles(',1)[0]
        running = self.app.split('    def run_with_arguments(self)',1)[1].split(
            '    def syntax_lint_check(',1)[0]
        self.assertIn('validated_working_directory(directory_input.text())', selecting)
        self.assertIn('validated_working_directory(working_input.text())', running)
        self.assertLess(running.index('validated_working_directory(working_input.text())'),
                        running.index('dialog.accept()'))
        self.assertIn('return  # Do not close or lose the entered arguments.', running)


if __name__ == '__main__':
    unittest.main()
