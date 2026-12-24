#!/usr/bin/env python3
"""0.5.2: preserve the historical AppStream ID in source-only distribution."""
from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
APPSTREAM_ID_BEFORE_REFACTORING = "io.github.brunonlinespace.sheepy-pad"


class AppStreamIdentityTests(unittest.TestCase):
    def test_explicit_historical_appstream_identity_is_preserved(self):
        component = json.loads((ROOT / "suite-pythoine-component.json").read_text(encoding="utf-8"))
        self.assertEqual(component["appstream_id"], APPSTREAM_ID_BEFORE_REFACTORING)
        self.assertRegex(component["appstream_id"], r"^[a-z][a-z0-9-]*(?:\.[a-z][a-z0-9-]*){2,}$")
        self.assertNotEqual(component["appstream_id"], component["desktop_id"])
        self.assertEqual(component["desktop_id"], "sheepy-pad")
        self.assertEqual(component["id"], "sheepy-pad")
        self.assertEqual(component["repository"], "https://github.com/pythoine/sheepy-pad")
        self.assertEqual(component["version"], "0.5.4")

    def test_no_bundled_packaging_or_breeze_restored(self):
        self.assertFalse((ROOT / "sheepy_pad" / "packaging").exists())
        self.assertFalse((ROOT / "sheepy_pad" / "assets" / "styles").exists())
        self.assertTrue((ROOT / "README.md").is_file())


if __name__ == "__main__":
    unittest.main()
