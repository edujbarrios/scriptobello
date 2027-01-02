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


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError("Metric change requires finite numeric values (int, float or Decimal)")
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Metric change requires finite numeric values") from exc
    if not number.is_finite() or (number and abs(number.adjusted()) > 300):
        raise ValueError("Metric change requires finite numbers within the supported magnitude range")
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
