#!/usr/bin/env python3
"""Canonical Sheepy Pad source launcher."""

import sys


def main() -> int:
    # Version reporting must also work with ``python -S`` and without PyQt6.
    if "--version" in sys.argv[1:]:
        from sheepy_pad import APP_NAME, APP_VERSION
        print(f"{APP_NAME} {APP_VERSION}")
        return 0

    from sheepy_pad.app import main as app_main
    return app_main()


if __name__ == "__main__":
    raise SystemExit(main())
