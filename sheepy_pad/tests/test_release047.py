#!/usr/bin/env python3
"""0.4.7: selection wrapping, collision mapping, legacy-data protection and scope."""
from __future__ import annotations

import ast
import re
import unittest
from pathlib import Path
from sheepy_pad.script_library import (
    BUILTIN_ENTRY_BY_KEY, LibraryEntry, SnippetImportError,
    custom_entries_from_preferences, entry_map, legacy_collection_issues,
    merge_snippet_collections, render_entry, serialise_custom_entries,
)

ROOT = Path(__file__).resolve().parents[1]


def custom(key, body="print('ok')\n"):
    return LibraryEntry(key, "Test", "Custom", (".py",), "Test", "Python", body, True)


class SelectionWrappingTests(unittest.TestCase):
    def test_original_builtin_selection_blocks_are_python_syntax(self):
        selection = 'print("first")\nprint("second")'
        keys = (
            'py-main-guard', 'py-try-except', 'py-try-finally', 'py-function',
            'py-if', 'py-for', 'py-while', 'py-temp-dir', 'py-temp-file',
            'py-enumerate', 'py-dict-items', 'py-file-exists', 'py-glob',
            'py-signal-handler', 'py-contextlib-suppress', 'py-csv-read',
        )
        for key in keys:
            with self.subTest(key=key):
                text, offset = render_entry(BUILTIN_ENTRY_BY_KEY[key], selection)
                self.assertNotIn('[[selection]]', text)
                self.assertNotIn('[[cursor]]', text)
                self.assertTrue(0 <= offset <= len(text))
                ast.parse(text)

    def test_relative_nested_indentation_preserved(self):
        e = BUILTIN_ENTRY_BY_KEY['py-try-except']
        text, _ = render_entry(e, '    if True:\n        print(1)\n    print(2)')
        self.assertIn('    if True:\n        print(1)\n    print(2)', text)
        ast.parse(text)

    def test_trailing_newline_keeps_following_stub_on_own_line(self):
        text, _ = render_entry(BUILTIN_ENTRY_BY_KEY['py-try-except'], 'print(1)\n')
        self.assertIn('    print(1)\n    pass\n', text)
        ast.parse(text)

    def test_blank_lines_and_empty_selection(self):
        e = BUILTIN_ENTRY_BY_KEY['py-function']
        for selected in ('', 'print(1)\n\nprint(2)', '  print(1)\n\n  print(2)\n'):
            with self.subTest(selected=selected):
                text, _ = render_entry(e, selected)
                ast.parse(text)

    def test_inline_custom_marker_does_not_gain_newline(self):
        e = custom('custom-inline', 'value = [[selection]] + 2[[cursor]]\n')
        self.assertEqual(render_entry(e, '1')[0], 'value = 1 + 2\n')

    def test_multiple_selection_markers_still_expand(self):
        e = custom('custom-twice', 'first:\n    [[selection]]\nsecond:\n    [[selection]]\n')
        text, _ = render_entry(e, 'pass')
        self.assertEqual(text.count('pass'), 2)
        self.assertNotIn('[[selection]]', text)

    def test_marker_offsets_are_in_rendered_text(self):
        e = custom('custom-marker', 'before\n    [[selection]][[cursor]]after\n')
        rendered, offset = render_entry(e, 'first\nsecond')
        self.assertTrue(rendered[offset:].startswith('after'))


class MergeTests(unittest.TestCase):
    def test_collision_remaps_incoming_but_not_existing(self):
        existing = [custom('custom-collision')]
        incoming = [custom('custom-collision', 'print("imported")\n')]
        merged, favs = merge_snippet_collections(
            existing, ['custom-collision'], incoming, ['custom-collision'])
        self.assertEqual(merged[0], existing[0])
        self.assertEqual(len(merged), 2)
        self.assertNotEqual(merged[0].key, merged[1].key)
        self.assertTrue(merged[1].key.startswith('custom-'))
        self.assertEqual(favs, ['custom-collision', merged[1].key])

    def test_favourites_remap_multiple_collisions(self):
        existing = [custom('custom-a'), custom('custom-b')]
        incoming = [custom('custom-a', 'A'), custom('custom-b', 'B')]
        merged, favs = merge_snippet_collections(existing, [], incoming, ['custom-b', 'custom-a'])
        self.assertEqual(favs, [merged[3].key, merged[2].key])
        self.assertEqual(len(set(entry.key for entry in merged)), 4)

    def test_untouched_unique_key_and_builtin_favourite(self):
        merged, favs = merge_snippet_collections(
            [custom('custom-existing')], ['py-main-guard'],
            [custom('custom-new')], ['custom-new', 'py-main-guard'])
        self.assertEqual(merged[-1].key, 'custom-new')
        self.assertEqual(favs, ['py-main-guard', 'custom-new'])

    def test_merge_rejects_duplicate_imported_ids(self):
        with self.assertRaises(SnippetImportError):
            merge_snippet_collections([], [], [custom('custom-a'), custom('custom-a')], [])

    def test_merge_rejects_over_capacity_without_mutation(self):
        current = [custom(f'custom-{i}') for i in range(64)]
        with self.assertRaises(SnippetImportError):
            merge_snippet_collections(current, [], [custom('custom-extra')], [])
        self.assertEqual(len(current), 64)

    def test_merge_rejects_unknown_favourite(self):
        with self.assertRaises(SnippetImportError):
            merge_snippet_collections([], [], [custom('custom-a')], ['custom-missing'])


class LegacyProtectionTests(unittest.TestCase):
    def test_nine_profiles_detected_without_mutation(self):
        raw = {'environment_profiles': {f'P{i}': {} for i in range(9)}}
        self.assertIn('environment_profiles', legacy_collection_issues(raw))
        self.assertEqual(len(raw['environment_profiles']), 9)

    def test_default_counts_even_when_not_stored(self):
        raw = {'environment_profiles': {f'P{i}': {} for i in range(8)}}
        self.assertIn('environment_profiles', legacy_collection_issues(raw))

    def test_eight_including_default_allowed(self):
        raw = {'environment_profiles': {'Default': {}, **{f'P{i}': {} for i in range(7)}}}
        self.assertNotIn('environment_profiles', legacy_collection_issues(raw))

    def test_sixty_five_snippets_detected_without_mutation(self):
        raw = {'custom_library_snippets': [{'key': f'custom-{i}', 'suffix': '.py'} for i in range(65)]}
        self.assertIn('custom_library_snippets', legacy_collection_issues(raw))
        self.assertEqual(len(raw['custom_library_snippets']), 65)

    def test_bad_suffix_is_not_reclassified_as_python(self):
        raw = [{'key': 'custom-bad', 'label': 'Bad', 'suffix': '.unknown', 'body': 'x'}]
        self.assertEqual(custom_entries_from_preferences(raw), ())
        self.assertIn('custom_library_snippets', legacy_collection_issues({'custom_library_snippets': raw}))
        self.assertEqual(raw[0]['suffix'], '.unknown')

    def test_all_valid_legacy_data_detects_no_issue(self):
        raw = {'custom_library_snippets': [
            {'key': 'custom-a', 'label': 'A', 'suffix': '.py', 'body': ''}],
            'environment_profiles': {'Default': {}}}
        self.assertEqual(legacy_collection_issues(raw), {})


class SourceScopeChecks(unittest.TestCase):
    def test_filter_has_no_key_fallback(self):
        source = (ROOT / 'app.py').read_text()
        selected = source.split('    def selected_entry(self)', 1)[1].split('    def _refresh_detail', 1)[0]
        self.assertNotIn('if self._selected_key:', selected)
        self.assertIn('if key not in visible:', selected)

    def test_navigation_cancel_does_not_reload_dirty_text(self):
        source = (ROOT / 'app.py').read_text()
        block = source.split('        def change_profile(name:',1)[1].split('        def new_profile()',1)[0]
        self.assertIn('if not guard_dirty():', block)
        self.assertNotIn('show_profile(editing_name)', block)
        self.assertIn('profile_combo.blockSignals(True)', block)

    def test_dirty_guard_works_for_all_close_paths(self):
        source = (ROOT / 'app.py').read_text()
        cls = source.split('class ProtectedProfileDialog(', 1)[1].split('class ScriptLibraryPanel(', 1)[0]
        self.assertIn('def accept(', cls)
        self.assertIn('def reject(', cls)
        self.assertIn('self.may_close()', cls)
        self.assertIn('dialog.may_close = guard_dirty', source)

    def test_failed_profile_save_rolls_back(self):
        source = (ROOT / 'app.py').read_text()
        block = source.split('        def persist(candidate:',1)[1].split('        def dirty()',1)[0]
        self.assertIn('if not self._save_preferences():', block)
        self.assertIn('self.environment_profiles = previous', block)
        self.assertIn('self.active_environment_profile = previous_active', block)

    def test_legacy_backup_non_overwriting_private_file(self):
        source = (ROOT / 'app.py').read_text()
        block = source.split('    def _export_legacy_preferences_backup(', 1)[1].split('    def _save_preferences(',1)[0]
        self.assertIn('os.O_EXCL', block)
        self.assertIn('0o600', block)
        self.assertIn('read_preferences(self._legacy_backup_source)', block)

    def test_no_library_or_runtime_schema_change(self):
        self.assertEqual(len(BUILTIN_ENTRY_BY_KEY), 156)


if __name__ == '__main__':
    unittest.main()
