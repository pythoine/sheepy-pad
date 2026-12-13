#!/usr/bin/env python3
"""Generate and verify the Pythoine canonical source integrity manifest.

The authoritative manifest lives in sheepy_pad/SOURCE_MANIFEST.sha256 and
contains source-root-relative POSIX paths without `./` or traversal segments.
"""
from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path, PurePosixPath

SOURCE_ROOT = Path(__file__).resolve().parents[2]
MANIFEST = SOURCE_ROOT / "sheepy_pad" / "SOURCE_MANIFEST.sha256"
IGNORED = {".git", ".venv", "venv", "build", "dist", "__pycache__", ".pytest_cache"}


def digest_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for data in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(data)
    return h.hexdigest()


def expected_paths(root: Path = SOURCE_ROOT) -> dict[str, Path]:
    manifest = root / "sheepy_pad" / "SOURCE_MANIFEST.sha256"
    result = {}
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(p in IGNORED for p in rel.parts) or path.suffix in {".pyc", ".pyo"}:
            continue
        if path == manifest:
            continue
        if path.is_symlink():
            raise ValueError(f"symbolic link in source tree: {rel}")
        if path.is_file():
            result[rel.as_posix()] = path
    return result


def validated_key(value: str) -> str:
    if (not value or value.startswith(("/", "./"))
        or "\\" in value or "//" in value or "\x00" in value
        or any(part in {"", ".", ".."} for part in value.split("/"))
        or ":" in value.split("/")[0]
        or PurePosixPath(value).as_posix() != value):
        raise ValueError(f"Unsafe or non-portable source-relative path: {value!r}")
    return value


def render(root: Path = SOURCE_ROOT) -> str:
    return "".join(f"{digest_file(path)}  {key}\n" for key, path in sorted(expected_paths(root).items()))


def verify(root: Path = SOURCE_ROOT) -> None:
    path = root / "sheepy_pad" / "SOURCE_MANIFEST.sha256"
    records = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if not match:
            raise ValueError(f"Invalid source manifest line: {line[:100]!r}")
        digest, key = match.groups()
        validated_key(key)
        if key in records:
            raise ValueError(f"Duplicate source manifest path: {key}")
        records[key] = digest
    sources = expected_paths(root)
    if set(records) != set(sources):
        missing, extra = set(sources) - set(records), set(records) - set(sources)
        raise ValueError(f"Manifest coverage mismatch: missing={sorted(missing)}, extra={sorted(extra)}")
    for key, path in sources.items():
        if digest_file(path) != records[key]:
            raise ValueError(f"Source checksum mismatch: {key}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate canonical manifest")
    args = parser.parse_args()
    if args.write:
        MANIFEST.write_text(render(), encoding="utf-8")
    verify()
    print("Canonical SOURCE_MANIFEST.sha256 verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
