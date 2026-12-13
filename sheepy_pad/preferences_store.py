# Sheepy Pad
# Copyright (C) 2026 Bruno Machado
# SPDX-License-Identifier: GPL-3.0-or-later
"""Atomic, cross-window-safe preference commits without a Qt dependency."""

from __future__ import annotations

import copy
import errno
import json
import os
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Mapping

from sheepy_pad.file_io import (
    FileTooLargeError,
    UnsupportedFileError,
    ensure_private_directory,
    fsync_directory,
    read_regular_file,
)

MAX_PREFERENCES_BYTES = 1024 * 1024
_MISSING = object()


class PreferencesConflictError(OSError):
    """A different window has independently edited the same preference."""


class PreferencesWriteError(OSError):
    """A settings commit was rejected or could not be persisted."""


def _read_mapping(path: Path) -> dict[str, object]:
    try:
        payload, _snapshot = read_regular_file(
            path, MAX_PREFERENCES_BYTES, follow_symlinks=False
        )
    except FileNotFoundError:
        return {}
    except (FileTooLargeError, UnsupportedFileError, OSError) as error:
        raise PreferencesWriteError(f"Cannot safely read preferences: {error}") from error
    try:
        value = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as error:
        raise PreferencesWriteError("Preferences file is not valid JSON; it was not overwritten.") from error
    if not isinstance(value, dict):
        raise PreferencesWriteError("Preferences must be a JSON object; file was not overwritten.")
    return value


def read_preferences(path: Path) -> dict[str, object]:
    """Read validated on-disk preferences; preserve the missing-file case."""
    return _read_mapping(path)


@contextmanager
def _exclusive_lock(config_file: Path):
    """Serialize cooperating Sheepy Pad windows, including separate processes."""
    ensure_private_directory(config_file.parent)
    lock_path = config_file.with_name(config_file.name + ".lock")
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_CLOEXEC", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(lock_path, flags, 0o600)
    deadline = time.monotonic() + 3.0
    try:
        if os.name == "nt":
            import msvcrt
            if os.fstat(descriptor).st_size == 0:
                os.write(descriptor, b"0")
            while True:
                try:
                    os.lseek(descriptor, 0, os.SEEK_SET)
                    msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
                    break
                except OSError as error:
                    if time.monotonic() >= deadline:
                        raise PreferencesWriteError("Preferences are busy in another window.") from error
                    time.sleep(0.05)
        else:
            import fcntl
            while True:
                try:
                    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except OSError as error:
                    if error.errno not in (errno.EACCES, errno.EAGAIN):
                        raise
                    if time.monotonic() >= deadline:
                        raise PreferencesWriteError("Preferences are busy in another window.") from error
                    time.sleep(0.05)
        yield
    finally:
        if os.name == "nt":
            try:
                import msvcrt
                os.lseek(descriptor, 0, os.SEEK_SET)
                msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)
            except OSError:
                pass
        else:
            import fcntl
            fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


def save_preferences(
    path: Path,
    baseline: Mapping[str, object],
    desired: Mapping[str, object],
    *,
    disk_baseline: Mapping[str, object] | None = None,
    expected_exists: bool | None = None,
) -> dict[str, object]:
    """Commit only changed fields, preserving independent changes from other windows.

    `baseline` contains the local effective settings, used to identify edits.
    `disk_baseline`, when supplied, contains the raw values loaded from disk;
    comparing against it prevents false conflicts when older settings are
    missing keys or contain values normalised during load.

    `expected_exists` distinguishes a previously present file deleted by
    another process from a valid first-use configuration. In all cases a no-op
    save still reads and validates the current file under the commit lock.
    Callers retain their local baseline, so independently edited remote values
    do not become local edits on the next save.
    """
    changed = {
        key: copy.deepcopy(value)
        for key, value in desired.items()
        if value != baseline.get(key, _MISSING)
    }
    try:
        with _exclusive_lock(path):
            current_exists = os.path.lexists(path)
            current = _read_mapping(path)
            if expected_exists is True and not current_exists:
                raise PreferencesWriteError(
                    "The preferences file was removed since this window loaded it. "
                    "No new settings file was created."
                )
            if not changed:
                # A no-change close must not conceal a damaged or missing
                # configuration, and must never re-write someone else's edits.
                return dict(current)
            old_raw = disk_baseline if disk_baseline is not None else baseline
            for key, value in changed.items():
                old = old_raw.get(key, _MISSING)
                latest = current.get(key, _MISSING)
                if latest != old and latest != value:
                    raise PreferencesConflictError(
                        f"'{key}' was changed by another Sheepy Pad window. "
                        "No settings were overwritten."
                    )
            merged = dict(current)
            merged.update(changed)
            raw = (json.dumps(merged, indent=2) + "\n").encode("utf-8")
            if len(raw) > MAX_PREFERENCES_BYTES:
                raise PreferencesWriteError("Preferences exceed the 1 MiB storage limit.")
            temporary: Path | None = None
            fd: int | None = None
            try:
                fd, raw_path = tempfile.mkstemp(
                    prefix=".sheepy-pad-", suffix=".json.tmp", dir=path.parent
                )
                temporary = Path(raw_path)
                if hasattr(os, "fchmod"):
                    os.fchmod(fd, 0o600)
                with os.fdopen(fd, "wb") as handle:
                    fd = None
                    handle.write(raw)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temporary, path)
                temporary = None
                fsync_directory(path.parent)
            finally:
                if fd is not None:
                    os.close(fd)
                if temporary is not None:
                    try:
                        temporary.unlink()
                    except OSError:
                        pass
            return merged
    except (PreferencesConflictError, PreferencesWriteError):
        raise
    except OSError as error:
        raise PreferencesWriteError(f"Could not save preferences: {error}") from error
