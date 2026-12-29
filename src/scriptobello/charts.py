"""Small, dependency-free, theme-aware SVG charts generated in Python."""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from html import escape
import math

from .markup import scrollable_table


_KINDS = {"bar": "Bar chart", "line": "Line chart", "scatter": "Scatter chart", "donut": "Donut chart",
          "area": "Area chart", "horizontal": "Horizontal bar chart"}
_COLORS = ("accent", "syntax-string", "syntax-number", "syntax-property", "syntax-variable")


def _number(value):
    if isinstance(value, bool):
        raise ValueError("Chart values must be finite numbers, not booleans")
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Chart values must be finite numbers") from exc
    if not math.isfinite(result) or abs(result) > 1e100:
        raise ValueError("Chart values must be finite and within ±1e100")
    return result


def _sequence(value, kind, maximum):
    if callable(getattr(value, "to_dicts", None)):
        value = value.to_dicts()
    elif callable(getattr(value, "to_dict", None)) and not isinstance(value, Mapping):
        value = value.to_dict(orient="records")
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)) or not 1 <= len(value) <= maximum:
        raise ValueError(f"{kind} charts expect 1–{maximum} records")
    return value


def _records(value, x, y, kind):
    value = _sequence(value, kind, 5 if kind == "donut" else 60)
    if x == y:
        raise ValueError("Chart x and y columns must be distinct")
    rows = []
    for record in value:
        if not isinstance(record, Mapping) or x not in record or y not in record:
            raise ValueError(f"Every chart record must contain {x!r} and {y!r}")
        label = str(record[x])
        if not label or len(label) > 160:
            raise ValueError("Chart category labels must contain 1–160 characters")
        rows.append((label, _number(record[y]), _number(record[x]) if kind == "scatter" else None,
                     str(record[y])))
    return rows


def _fmt(number):
    return "0" if number == 0 else f"{number:.4g}"


@dataclass(frozen=True)
class _Scale:
    low: Decimal
    high: Decimal
    ticks: tuple[Decimal, ...]

    def fraction(self, value):
        # Decimal prevents underflow for subnormal floats and cancellation for
        # tightly clustered values at very large magnitudes.
        return float((Decimal(str(value)) - self.low) / (self.high - self.low))


def _scale(values, zero=False):
    numbers = [Decimal(str(value)) for value in values]
    low, high = min(numbers), max(numbers)
    if zero:
        low, high = min(low, Decimal(0)), max(high, Decimal(0))
    integer = all(number == number.to_integral_value() for number in numbers)
    if low == high:
        if zero:
            high = Decimal(1)
        else:
            delta = abs(low) / 10 or Decimal(1)
            if integer:
                delta = max(delta, Decimal(1))
            low, high = low - delta, high + delta
    raw = (high - low) / 4
    magnitude = Decimal(10) ** raw.adjusted()
    step = next(magnitude * Decimal(m) for m in ("1", "2", "2.5", "5", "10")
                if magnitude * Decimal(m) >= raw)
    if integer:
        # Keep integer-only datasets on integer ticks, including a 2.5 step.
        step = max(Decimal(1), step)
        if step != step.to_integral_value():
            step = Decimal(5)
    lower = (low / step).to_integral_value(rounding=ROUND_FLOOR) * step
    upper = (high / step).to_integral_value(rounding=ROUND_CEILING) * step
    count = int((upper - lower) / step)
    return _Scale(lower, upper, tuple(lower + i * step for i in range(count + 1)))


def _tick(number):
    if not number:
        return "0"
    number = number.normalize()
    # Do not silently round two different ticks to the same label.
    return format(number, "f") if -3 <= number.adjusted() <= 5 else format(number, "g")

def _short(text, limit=11):
    return escape(text[:limit - 1] + "…" if len(text) > limit else text)


def _left_margin(scale):
    return min(230, max(76, max(len(_tick(value)) for value in scale.ticks) * 7 + 34))


def _tick_stride(scale, width):
    longest = max(len(_tick(value)) for value in scale.ticks)
    return max(1, math.ceil((len(scale.ticks) - 1) * (longest * 7 + 10) / width))


def _horizontal(rows, x, y):
    scale = _scale([row[1] for row in rows], zero=True)
    label_width = min(220, max(110, max(len(row[0]) for row in rows) * 7 + 15))
    x0, x1, top = label_width, 720 - max(27, min(115, max(len(_tick(v)) for v in scale.ticks) * 4 + 8)), 24
    row_height = 32
    bottom = top + row_height * len(rows)
    def sx(value):
        return x0 + scale.fraction(value) * (x1 - x0)
    zero = sx(0)
    items = []
    stride = _tick_stride(scale, x1 - x0)
    for i, value in enumerate(scale.ticks):
        xx = sx(value)
        items.append(f'<line class="chart-grid" x1="{xx:.2f}" x2="{xx:.2f}" y1="{top}" y2="{bottom}"/>')
        if i % stride == 0:
            items.append(f'<text x="{xx:.2f}" y="{bottom + 23}" text-anchor="middle">{_tick(value)}</text>')
    items.append(f'<line class="chart-axis" x1="{zero:.2f}" x2="{zero:.2f}" y1="{top}" y2="{bottom}"/>')
    for index, row in enumerate(rows):
        yy = top + (index + .5) * row_height
        xx = sx(row[1])
        items.append(f'<text x="{x0 - 9}" y="{yy + 4:.2f}" text-anchor="end">{_short(row[0], min(28, (label_width - 12) // 7))}</text>')
        items.append(f'<rect class="chart-bar" x="{min(zero, xx):.2f}" y="{yy - 10:.2f}" width="{abs(xx - zero):.2f}" height="20" rx="3"><title>{escape(row[0])}: {escape(row[3])}</title></rect>')
    items.append(f'<text x="{(x0 + x1) / 2}" y="{bottom + 47}" text-anchor="middle">{_short(y, 45)}</text>')
    return "".join(items), f"0 0 720 {bottom + 62}", ""


def _cartesian(kind, rows, x, y):
    values = [row[1] for row in rows]
    scale = _scale(values, zero=kind in {"bar", "area"})
    x0, x1, y0, y1 = _left_margin(scale), 700, 26, 274
    if kind == "scatter":
        xscale = _scale([row[2] for row in rows])
        x1 = 720 - max(20, min(115, max(len(_tick(v)) for v in xscale.ticks) * 4 + 8))
    w, h = x1 - x0, y1 - y0
    def sy(value):
        return y1 - scale.fraction(value) * h

    items = []
    for number in scale.ticks:
        yy = sy(number)
        items.append(f'<line class="chart-grid" x1="{x0}" y1="{yy:.2f}" x2="{x1}" y2="{yy:.2f}"/>')
        items.append(f'<text x="{x0 - 9}" y="{yy + 4:.2f}" text-anchor="end">{_tick(number)}</text>')
    items.append(f'<text x="15" y="{(y0 + y1) / 2}" transform="rotate(-90 15 {(y0 + y1) / 2})" text-anchor="middle">{_short(y, 30)}</text>')
    items.append(f'<text x="{(x0 + x1) / 2}" y="334" text-anchor="middle">{_short(x, 45)}</text>')
    items.append(f'<line class="chart-axis" x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}"/>')
    if scale.low < 0 < scale.high:
        items.append(f'<line class="chart-axis" x1="{x0}" y1="{sy(0):.2f}" x2="{x1}" y2="{sy(0):.2f}"/>')
    if kind == "scatter":
        def sx(value):
            return x0 + xscale.fraction(value) * w
        for number in xscale.ticks[::_tick_stride(xscale, w)]:
            xx = sx(number)
            items.append(f'<text x="{xx:.2f}" y="{y1 + 28}" text-anchor="middle">{_tick(number)}</text>')
        points = [(sx(row[2]), sy(row[1])) for row in rows]
    else:
        n = len(rows)
        stride = max(1, math.ceil(n / 7))
        points = [(x0 + w * (i + .5) / n, sy(row[1])) for i, row in enumerate(rows)]
        for i, (row, (xx, yy)) in enumerate(zip(rows, points)):
            if i % stride == 0:
                items.append(f'<text x="{xx:.2f}" y="{y1 + 28}" text-anchor="middle">{_short(row[0])}</text>')
    if kind == "bar":
        width = min(58, w / len(rows) * .68)
        zero = sy(0)
        for row, (xx, yy) in zip(rows, points):
            top, height = min(yy, zero), abs(zero - yy)
            items.append(f'<rect class="chart-bar" x="{xx - width / 2:.2f}" y="{top:.2f}" width="{width:.2f}" height="{height:.2f}" rx="3"><title>{escape(row[0])}: {escape(row[3])}</title></rect>')
            if len(rows) <= 8:
                label_y = yy - 7 if row[1] >= 0 else yy + 14
                items.append(f'<text class="chart-value" x="{xx:.2f}" y="{label_y:.2f}" text-anchor="middle">{_fmt(row[1])}</text>')
    else:
        if kind == "area":
            coords = " ".join(f"{xx:.2f},{yy:.2f}" for xx, yy in points)
            baseline = sy(0)
            first, last = points[0][0], points[-1][0]
            items.append(f'<polygon class="chart-area" points="{first:.2f},{baseline:.2f} {coords} {last:.2f},{baseline:.2f}"/>')
        if kind in {"line", "area"} and len(points) > 1:
            coords = " ".join(f"{xx:.2f},{yy:.2f}" for xx, yy in points)
            items.append(f'<polyline class="chart-line" points="{coords}"/>')
        for row, (xx, yy) in zip(rows, points):
            items.append(f'<circle class="chart-point" cx="{xx:.2f}" cy="{yy:.2f}" r="5"><title>{escape(row[0])}: {escape(row[3])}</title></circle>')
    return "".join(items), "0 0 720 348", ""


def _donut(rows):
    if any(row[1] < 0 for row in rows):
        raise ValueError("Donut values must be non-negative")
    total = sum(row[1] for row in rows)
    if total <= 0:
        raise ValueError("Donut values must have a positive total")
    # Normalize the path to 100 units; no trigonometry or external renderer required.
    items = ['<circle cx="360" cy="147" r="95" fill="none" stroke="var(--line)" stroke-width="42"/>']
    legend = []
    offset = 0.0
    for row, color in zip(rows, _COLORS):
        percent = row[1] / total * 100
        if percent > 0:
            items.append(f'<circle cx="360" cy="147" r="95" pathLength="100" fill="none" stroke="var(--{color})" stroke-width="42" stroke-dasharray="{percent:.8f} {100 - percent:.8f}" stroke-dashoffset="{-offset:.8f}" transform="rotate(-90 360 147)"><title>{escape(row[0])}: {escape(row[3])} ({percent:.1f}%)</title></circle>')
        legend.append(f'<li><span class="chart-swatch" style="background:var(--{color})" aria-hidden="true"></span>{escape(row[0])} · {percent:.1f}%</li>')
        offset += percent
    items.append(f'<text x="360" y="152" text-anchor="middle" class="chart-total">{_fmt(total)}</text>')
    return "".join(items), "216 0 288 294", '<ul class="chart-legend">' + "".join(legend) + "</ul>"


def _figure(kind, title, label, columns, rows, shapes, view_box, legend, nav, *, compact=False):
    title_id = nav.unique_id("chart-" + title)
    headings = "".join(f'<th scope="col">{escape(column)}</th>' for column in columns)
    table_rows = "".join("<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in row) + "</tr>" for row in rows)
    data = scrollable_table(f'<table><thead><tr>{headings}</tr></thead><tbody>{table_rows}</tbody></table>', nav, label=nav.tr("Chart data") + ": " + title)
    table = f'<details class="chart-data"><summary>{escape(nav.tr("Chart data"))}</summary>{data}</details>'
    description = escape(nav.tr(label) + ": " + " / ".join(columns))
    compact_attr = ' data-compact="true"' if compact else ''
    return (f'<figure class="chart" data-kind="{kind}"{compact_attr}><figcaption class="chart-title" id="{title_id}">{escape(title)}</figcaption>'
            f'<div class="chart-viewport" role="region" aria-labelledby="{title_id}" tabindex="0"><svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}" role="img" aria-labelledby="{title_id}">'
            f'<desc>{description}</desc>{shapes}</svg></div>{legend}{table}</figure>')


def chart(kind, value, x, y, title, nav):
    """Render a native visualization with its exact data table."""
    if kind not in _KINDS:
        raise ValueError("Chart kind must be bar, line, scatter, donut, area or horizontal")
    rows = _records(value, x, y, kind)
    if kind == "donut":
        shapes, view_box, legend = _donut(rows)
    elif kind == "horizontal":
        shapes, view_box, legend = _horizontal(rows, x, y)
    else:
        shapes, view_box, legend = _cartesian(kind, rows, x, y)
    # Small, short-label integer bar charts can scale to a narrow container
    # without clipping. Dense charts retain their keyboard-scrollable viewport.
    compact = (kind == "bar" and len(rows) <= 5 and len(x) <= 12 and len(y) <= 12
               and all(len(row[0]) <= 6 and row[1].is_integer() and abs(row[1]) <= 500 for row in rows))
    return _figure(kind, title, _KINDS[kind], (x, y), [(r[0], r[3]) for r in rows],
                   shapes, view_box, legend, nav, compact=compact)


def _stack_segments(rows, percentage):
    """Produce adjacent signed intervals, or normalized nonnegative intervals."""
    intervals = []
    domain = [Decimal(0)]
    for _, values, _ in rows:
        numbers = [Decimal(str(value)) for value in values]
        if percentage:
            total = sum(numbers)
            if any(value < 0 for value in numbers) or total <= 0:
                raise ValueError("Percentage stacks require nonnegative values and a positive total in every category")
        positive = negative = Decimal(0)
        segments = []
        for number in numbers:
            if number >= 0:
                start, positive = positive, positive + number
                end = positive
            else:
                start, negative = negative, negative + number
                end = negative
            if percentage:
                start, end = start / total * 100, end / total * 100
            segments.append((start, end))
            domain.extend((start, end))
        intervals.append(segments)
    return intervals, domain


def series_chart(kind, value, x, series, title, nav):
    """Compare two to five numeric columns with a common axis and exact table."""
    if kind not in {"bar", "line", "stacked", "stacked-percent"}:
        raise ValueError("Series chart kind must be bar, line, stacked or stacked-percent")
    if not 2 <= len(series) <= len(_COLORS) or len(set(series)) != len(series) or x in series or not all(series):
        raise ValueError("Series charts require two to five distinct value columns, different from x")
    value = _sequence(value, kind, 60 if kind == "line" else 20)
    rows = []
    for record in value:
        if not isinstance(record, Mapping) or any(key not in record for key in (x, *series)):
            raise ValueError("Every series chart record must contain all requested columns")
        label = str(record[x])
        if not label or len(label) > 160:
            raise ValueError("Chart category labels must contain 1–160 characters")
        rows.append((label, tuple(_number(record[key]) for key in series),
                     tuple(str(record[key]) for key in series)))
    stacked = kind in {"stacked", "stacked-percent"}
    percentage = kind == "stacked-percent"
    if stacked:
        intervals, domain = _stack_segments(rows, percentage)
        scale = _scale([0, 100] if percentage else domain, zero=True)
    else:
        scale = _scale([number for row in rows for number in row[1]], zero=kind == "bar")
    x0, x1, y0, y1 = _left_margin(scale) + (10 if percentage else 0), 700, 26, 274
    width, height = x1 - x0, y1 - y0
    def sy(value):
        return y1 - scale.fraction(value) * height
    items = []
    for number in scale.ticks:
        yy = sy(number)
        items.append(f'<line class="chart-grid" x1="{x0}" y1="{yy:.2f}" x2="{x1}" y2="{yy:.2f}"/>')
        tick = _tick(number) + ("%" if percentage else "")
        items.append(f'<text x="{x0 - 9}" y="{yy + 4:.2f}" text-anchor="end">{tick}</text>')
    items.append(f'<line class="chart-axis" x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}"/>')
    if scale.low < 0 < scale.high:
        items.append(f'<line class="chart-axis" x1="{x0}" y1="{sy(0):.2f}" x2="{x1}" y2="{sy(0):.2f}"/>')
    n = len(rows)
    centers = [x0 + width * (i + .5) / n for i in range(n)]
    for i, (row, xx) in enumerate(zip(rows, centers)):
        if i % max(1, math.ceil(n / 7)) == 0:
            items.append(f'<text x="{xx:.2f}" y="{y1 + 28}" text-anchor="middle">{_short(row[0])}</text>')
    items.append(f'<text x="{(x0 + x1) / 2}" y="334" text-anchor="middle">{_short(x, 45)}</text>')
    legend = []
    dashes = ("", "8 4", "3 4", "12 4 3 4", "2 3")
    for j, (name, color) in enumerate(zip(series, _COLORS)):
        paint = f"var(--{color})"
        if kind == "line":
            # Use matching line patterns in the legend; the series are not
            # identified by color alone (including in monochrome printing).
            dash = f' stroke-dasharray="{dashes[j]}"' if dashes[j] else ""
            swatch = (f'<svg class="chart-line-swatch" viewBox="0 0 28 12" aria-hidden="true" focusable="false">'
                      f'<line x1="1" y1="6" x2="27" y2="6" stroke="{paint}" stroke-width="2.5"{dash}/></svg>')
        else:
            swatch = f'<span class="chart-swatch" style="background:{paint}" aria-hidden="true"></span>'
        legend.append(f'<li>{swatch}<span>{escape(name)}</span></li>')
        if stacked:
            stack_width = min(70, width / n * .7)
            for row, xx, segments in zip(rows, centers, intervals):
                lower, upper = segments[j]
                base, tip = sy(lower), sy(upper)
                suffix = f" ({abs(upper - lower):.1f}%)" if percentage else ""
                tooltip = escape(f"{row[0]} · {name}: {row[2][j]}{suffix}")
                items.append(f'<rect class="chart-stack-bar" fill="{paint}" x="{xx - stack_width / 2:.2f}" y="{min(base, tip):.2f}" width="{stack_width:.2f}" height="{abs(tip - base):.2f}"><title>{tooltip}</title></rect>')
            continue
        points = [(xx, sy(row[1][j])) for row, xx in zip(rows, centers)]
        if kind == "line" and len(points) > 1:
            coords = " ".join(f"{xx:.2f},{yy:.2f}" for xx, yy in points)
            dash = f' stroke-dasharray="{dashes[j]}"' if dashes[j] else ""
            items.append(f'<polyline class="chart-series-line" stroke="{paint}" points="{coords}"{dash}/>')
        group_width = min(78, width / n * .8)
        bar_width = group_width / len(series)
        for row, (xx, yy) in zip(rows, points):
            title_text = f"<title>{escape(row[0])} · {escape(name)}: {escape(row[2][j])}</title>"
            if kind == "bar":
                left = xx - group_width / 2 + bar_width * j
                baseline = sy(0)
                items.append(f'<rect class="chart-series-bar" fill="{paint}" x="{left:.2f}" y="{min(yy, baseline):.2f}" width="{bar_width * .88:.2f}" height="{abs(yy - baseline):.2f}" rx="2">{title_text}</rect>')
            else:
                items.append(f'<circle class="chart-series-point" fill="{paint}" cx="{xx:.2f}" cy="{yy:.2f}" r="4.5">{title_text}</circle>')
    labels = {"bar": "Grouped bar chart", "line": "Multi-series line chart",
              "stacked": "Stacked bar chart", "stacked-percent": "100% stacked bar chart"}
    compact = (kind == "line" and len(rows) <= 5 and len(series) <= 3 and len(x) <= 12
               and all(len(row[0]) <= 6 and all(number.is_integer() and abs(number) <= 500
                                               for number in row[1]) for row in rows))
    return _figure("series-" + kind, title, labels[kind],
                   (x, *series), [(row[0], *row[2]) for row in rows], "".join(items),
                   "0 0 720 348", '<ul class="chart-legend">' + "".join(legend) + "</ul>", nav,
                   compact=compact)
