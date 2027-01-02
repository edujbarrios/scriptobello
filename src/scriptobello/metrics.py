"""Computed KPI comparisons for read-only reports, without browser scripts."""
from decimal import Context, Decimal, InvalidOperation, ROUND_HALF_EVEN, localcontext
from html import escape

from .i18n import translate
from .markup import inline


def metric_change_parts(value):
    """Validate directive syntax without resolving or executing Python names."""
    parts = [part.strip() for part in value.split("|", 3)]
    if not 3 <= len(parts) <= 4 or not all(parts) or not all(name.isidentifier() for name in parts[:2]):
        raise ValueError("@metric-change expects Current variable | Baseline variable | Label | Optional baseline label")
    return parts


def _number(value, component="Metric change"):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError(f"{component} requires finite numeric values (int, float or Decimal)")
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{component} requires finite numeric values") from exc
    if not number.is_finite() or (number and abs(number.adjusted()) > 300):
        raise ValueError(f"{component} requires finite numbers within the supported magnitude range")
    return number if number else Decimal(0)


def _context(precision):
    # Report formatting must not inherit a document's arithmetic traps or rounding.
    return Context(prec=precision, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                   traps=[InvalidOperation])


def _display(value, *, signed=False, precision=12):
    """Limit visual precision without misleading fixed-point zeroes."""
    if not value:
        return "0"
    with localcontext(_context(precision)):
        rounded = (+value).normalize()
        text = format(rounded, "f" if -4 <= rounded.adjusted() < 12 else "e")
    return ("+" if signed and value > 0 else "") + text


def metric_change(value, lookup, nav):
    parts = metric_change_parts(value)
    current, baseline = (_number(lookup(name)) for name in parts[:2])
    with localcontext(_context(34)):
        delta = current - baseline
        # A non-positive baseline has no conventional percentage growth rate.
        percentage = delta / baseline * 100 if baseline > 0 else None
    direction, symbol = ("up", "↑") if delta > 0 else ("down", "↓") if delta < 0 else ("flat", "→")
    label = inline(parts[2], nav)
    baseline_label = inline(parts[3], nav) if len(parts) == 4 else escape(translate(nav.language, "Baseline"))
    change_label = escape(translate(nav.language, {"up": "Increase", "down": "Decrease", "flat": "No change"}[direction]))
    absolute = escape(_display(delta, signed=True))
    relative = f' <span class="metric-change-percent">({escape(_display(percentage, signed=True, precision=4))}%)</span>' if percentage is not None else ""
    return (f'<div class="metric metric-change" data-direction="{direction}">'
            f'<div class="metric-label">{label}</div><div class="metric-value">{escape(_display(current))}</div>'
            f'<div class="metric-comparison"><div class="metric-delta"><span aria-hidden="true">{symbol}</span> '
            f'<span><span class="sr-only">{change_label}: </span>{absolute}{relative}</span></div>'
            f'<div class="metric-baseline">{baseline_label}: {escape(_display(baseline))}</div></div></div>')


def goal_parts(value):
    """Validate variable references before executing a report."""
    parts = [part.strip() for part in value.split("|", 2)]
    if len(parts) != 3 or not parts[2] or not all(name.isidentifier() for name in parts[:2]):
        raise ValueError("@metric-goal expects Current variable | Target variable | Label")
    return parts


def metric_goal(value, lookup, nav):
    """Keep the true achievement and gap visible even when the bar is full."""
    from .navigation import plain

    current_name, target_name, title = goal_parts(value)
    current, target = (_number(lookup(name), "Metric goal") for name in (current_name, target_name))
    if current < 0 or target <= 0:
        raise ValueError("Metric goal requires current >= 0 and target > 0")
    label = inline(title, nav)
    ident = nav.unique_id("goal-" + plain(label))
    with localcontext(_context(34)):
        percent = current / target * 100
        gap = abs(target - current)
    state = "below" if current < target else "above" if current > target else "met"
    message = {"below": "{gap} remaining", "above": "{gap} above target", "met": "Target reached"}[state]
    detail = nav.tr(message).format(gap=_display(gap))
    ratio = _display(percent, precision=5) + "%"
    if ratio == "100%" and state != "met":
        ratio = "<100%" if state == "below" else ">100%"
    summary = nav.tr("{current} of {target}").format(current=_display(current), target=_display(target))
    accessible = escape(f"{summary} ({ratio}), {detail}")
    return (f'<div class="progress-card metric-goal" data-goal="{state}">'
            f'<div class="progress-header"><span id="{ident}">{label}</span>'
            f'<span class="progress-value">{escape(ratio)}</span></div>'
            f'<progress aria-labelledby="{ident}" aria-valuetext="{accessible}" '
            f'value="{min(current, target)}" max="{target}">{escape(ratio)}</progress>'
            f'<div class="goal-summary"><strong>{escape(summary)}</strong><span>{escape(detail)}</span></div></div>')
