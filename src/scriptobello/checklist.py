"""Validated, accessible read-only checklists for reports and documentation."""
from html import escape

from .markup import inline
from .navigation import plain


_STATES = {
    "done": ("Completed", "✓"),
    "pending": ("Not completed", "○"),
    "blocked": ("Blocked", "!"),
}


def check_parts(value):
    """Validate the grammar without executing document Python."""
    parts = [part.strip() for part in value.split("|", 2)]
    if len(parts) < 2 or parts[0] not in _STATES or not parts[1]:
        raise ValueError("Check syntax: @check done|pending|blocked | Label | Description (optional)")
    return parts[0], parts[1], parts[2] if len(parts) == 3 else ""


def checklist(value, children, nav):
    """Count completed tasks and render native progress and explicit states."""
    title = inline(value, nav)
    label_id = nav.unique_id("checklist-" + plain(title))
    entries = [check_parts(child.value) for child in children]
    completed = sum(state == "done" for state, _, _ in entries)
    total = len(entries)
    summary = escape(nav.tr("{completed} of {total} completed").format(completed=completed, total=total), quote=True)
    rows = []
    for state, label, detail in entries:
        status, symbol = _STATES[state]
        description = f'<p class="check-detail">{inline(detail, nav)}</p>' if detail else ""
        rows.append(
            f'<li class="check-row" data-state="{state}">'
            f'<span class="check-symbol" aria-hidden="true">{symbol}</span>'
            f'<div class="check-content"><span class="check-label">{inline(label, nav)}</span>{description}</div>'
            f'<span class="check-state">{escape(nav.tr(status))}</span></li>'
        )
    return (
        f'<section class="checklist progress-card" aria-labelledby="{label_id}">'
        f'<div class="progress-header"><span id="{label_id}">{title}</span>'
        f'<span class="progress-value">{summary}</span></div>'
        f'<progress aria-labelledby="{label_id}" aria-valuetext="{summary}" value="{completed}" max="{total}">{summary}</progress>'
        f'<ul class="check-list" role="list">{"".join(rows)}</ul></section>'
    )
