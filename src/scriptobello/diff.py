"""Bounded, escaped, dependency-free text comparisons for documentation."""
from difflib import unified_diff
from html import escape

from .markup import inline

MAX_CHARS = 128_000
MAX_LINES = 500


def _lines(value):
    if not isinstance(value, str) or len(value) > MAX_CHARS:
        raise ValueError("@diff expects two strings of at most 128,000 characters each")
    # Normalize platform line endings without losing final-newline changes.
    lines = value.replace("\r\n", "\n").replace("\r", "\n").splitlines(keepends=True)
    if len(lines) > MAX_LINES:
        raise ValueError("@diff accepts at most 500 lines per text")
    return lines


def code_diff(before, after, title, nav):
    """Compare two in-memory strings, never accessing files or executing them."""
    original, revised = _lines(before), _lines(after)
    changes = list(unified_diff(original, revised, n=3, lineterm=""))
    rows = []
    added = removed = 0
    for line in changes[2:]:  # no synthetic filename headers
        if line.startswith("@@"):
            kind = "hunk"
        elif line.startswith("+"):
            kind = "added"
            added += 1
        elif line.startswith("-"):
            kind = "removed"
            removed += 1
        else:
            kind = "context"
        # Unified diff lines include the original newline; hunks do not.
        rows.append(f'<span class="diff-line" data-kind="{kind}">{escape(line.rstrip(chr(10)))}</span>')
        if kind != "hunk" and not line.endswith("\n"):
            rows.append(f'<span class="diff-line" data-kind="note">\\ {escape(nav.tr("No newline at end of file"))}</span>')
    label = inline(title, nav) if title else escape(nav.tr("Code changes"))
    statistics = (f'<span class="diff-stat diff-add"><span class="sr-only">{escape(nav.tr("Added lines"))}: </span>+{added}</span>'
                  f'<span class="diff-stat diff-remove"><span class="sr-only">{escape(nav.tr("Removed lines"))}: </span>−{removed}</span>')
    caption = f'<figcaption class="diff-caption"><span>{label}</span><span class="diff-stats">{statistics}</span></figcaption>'
    body = ('<pre class="diff-code"><code>' + "".join(rows) + '</code></pre>' if rows else
            f'<p class="diff-empty">{escape(nav.tr("No changes"))}</p>')
    return f'<figure class="code-diff">{caption}{body}</figure>'
