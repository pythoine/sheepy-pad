"""Convert between Python code-point offsets and Qt UTF-16 text positions.

Qt QTextCursor/QSyntaxHighlighter use UTF-16 offsets; Python regex matches and
string slices use Unicode code-point indices. Keep conversions at the Qt API
boundary, without altering the text, editor palettes, or highlighting rules.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right


def utf16_length(text: str) -> int:
    """Number of UTF-16 code units used by *text* (without a Qt terminator)."""
    return len(text) + sum(ord(char) > 0xFFFF for char in text)


class Utf16Offsets:
    """Reusable index for a text string, storing only supplementary positions.

    Typical source text contains few supplementary characters, so regex spans
    are converted in logarithmic time without allocating an offset per char.
    """

    def __init__(self, text: str) -> None:
        self._length = len(text)
        self._extra_positions = [
            index for index, char in enumerate(text) if ord(char) > 0xFFFF
        ]
        # One extra UTF-16 unit is added by each supplementary code point.
        self._qt_ends = [
            index + extra_index + 2
            for extra_index, index in enumerate(self._extra_positions)
        ]

    def to_qt(self, python_offset: int) -> int:
        """Convert a code-point boundary into a QTextCursor/setFormat offset."""
        offset = max(0, min(self._length, python_offset))
        return offset + bisect_left(self._extra_positions, offset)

    def to_python(self, qt_offset: int) -> int:
        """Convert a UTF-16 cursor boundary to a Python string index.

        A position inside a surrogate pair, if supplied, is clamped to the
        beginning of that code point instead of slicing the pair apart.
        """
        offset = max(0, min(self._length + len(self._extra_positions), qt_offset))
        next_end = bisect_left(self._qt_ends, offset)
        if next_end < len(self._qt_ends) and offset == self._qt_ends[next_end] - 1:
            return self._extra_positions[next_end]
        return offset - bisect_right(self._qt_ends, offset)
