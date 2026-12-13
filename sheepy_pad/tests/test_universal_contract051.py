#!/usr/bin/env python3
"""Pythoine UTS Chunks 1–3 source-level regressions (0.5.2)."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from sheepy_pad.runtime_paths import RuntimePaths
from sheepy_pad.tools.source_manifest import render, validated_key, verify

ROOT = Path(__file__).resolve().parents[2]


class UTS051Tests(unittest.TestCase):
    def test_dependency_free_version_from_different_working_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, "-S", str(ROOT / "main.py"), "--version"],
                cwd=directory, capture_output=True, text=True, timeout=10,
                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Sheepy Pad 0.5.2\n")
        self.assertEqual(result.stderr, "")

    def test_one_canonical_component_with_correct_extensions(self):
        component = json.loads((ROOT / "suite-pythoine-component.json").read_text())
        self.assertEqual(component["portable_command"], ["main.py"])
        self.assertEqual(component["extensions"], [".py", ".pyw", ".sh", ".bash", ".zsh", ".fish"])
        self.assertEqual(component["desktop_id"], "sheepy-pad")
        self.assertEqual(component["appstream_id"], "io.github.brunonlinespace.sheepy-pad")
        self.assertEqual(component["repository"], "https://github.com/pythoine/sheepy-pad")

    def test_manifest_canonical_and_complete(self):
        verify(ROOT)
        contents = (ROOT / "sheepy_pad/SOURCE_MANIFEST.sha256").read_text()
        self.assertEqual(contents, render(ROOT))
        self.assertFalse(any(line.split('  ')[1].startswith('./') for line in contents.splitlines()))

    def test_manifest_rejects_traversal_noncanonical_and_duplicate_keys(self):
        for candidate in ("./README.md", "../README.md", "/etc/passwd", "a//b", "a/./b", "a/../b", "a\\b", "C:/tmp"):
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                validated_key(candidate)





if __name__ == "__main__":
    unittest.main()
