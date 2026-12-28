"""Recognize backtick code fences consistently in parsing and rendering."""
import re

_FENCE = re.compile(r"^(`{3,})([^`]*)$")


def fence_length(line: str, current: int) -> int:
    """Track a fence width; shorter or labelled inner fences stay literal."""
    match = _FENCE.fullmatch(line)
    if not match:
        return current
    width, tail = len(match[1]), match[2]
    if current:
        return 0 if width >= current and not tail.strip() else current
    return width
