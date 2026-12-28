"""Small, dependency-free, theme-aware SVG charts generated in Python."""
from collections.abc import Mapping, Sequence
from html import escape
import math


_KINDS = {"bar": "Bar chart", "line": "Line chart", "scatter": "Scatter chart", "donut": "Donut chart"}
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


def _records(value, x, y, kind):
    if callable(getattr(value, "to_dicts", None)):
        value = value.to_dicts()
    elif callable(getattr(value, "to_dict", None)) and not isinstance(value, Mapping):
        value = value.to_dict(orient="records")
    maximum = 5 if kind == "donut" else 60
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)) or not 1 <= len(value) <= maximum:
        raise ValueError(f"{kind} charts expect 1–{maximum} records")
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


def _domain(values, zero=False):
    low, high = min(values), max(values)
    if zero:
        low, high = min(low, 0), max(high, 0)
    if low == high:
        if zero:
            high = 1
        else:
            delta = max(abs(low) * .1, 1)
            low, high = low - delta, high + delta
    return low, high


def _short(text, limit=11):
    return escape(text[:limit - 1] + "…" if len(text) > limit else text)


def _cartesian(kind, rows, x, y):
    x0, x1, y0, y1 = 76, 700, 22, 274
    w, h = x1 - x0, y1 - y0
    values = [row[1] for row in rows]
    low, high = _domain(values, zero=kind == "bar")
    def sy(value):
        return y1 - (value - low) / (high - low) * h

    items = []
    for i in range(5):
        number = low + (high - low) * i / 4
        yy = sy(number)
        items.append(f'<line class="chart-grid" x1="{x0}" y1="{yy:.2f}" x2="{x1}" y2="{yy:.2f}"/>')
        items.append(f'<text x="{x0 - 9}" y="{yy + 4:.2f}" text-anchor="end">{_fmt(number)}</text>')
    items.append(f'<text x="15" y="{(y0 + y1) / 2}" transform="rotate(-90 15 {(y0 + y1) / 2})" text-anchor="middle">{_short(y, 30)}</text>')
    items.append(f'<text x="{(x0 + x1) / 2}" y="334" text-anchor="middle">{_short(x, 45)}</text>')
    items.append(f'<line class="chart-axis" x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}"/>')
    if low < 0 < high:
        items.append(f'<line class="chart-axis" x1="{x0}" y1="{sy(0):.2f}" x2="{x1}" y2="{sy(0):.2f}"/>')
    if kind == "scatter":
        xlow, xhigh = _domain([row[2] for row in rows])
        def sx(value):
            return x0 + (value - xlow) / (xhigh - xlow) * w
        for i in range(5):
            number = xlow + (xhigh - xlow) * i / 4
            xx = sx(number)
            items.append(f'<text x="{xx:.2f}" y="{y1 + 28}" text-anchor="middle">{_fmt(number)}</text>')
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
        if kind == "line" and len(points) > 1:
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
    return "".join(items), "0 0 720 294", '<ul class="chart-legend">' + "".join(legend) + "</ul>"


def chart(kind, value, x, y, title, nav):
    """Render a bar, line, scatter or donut visualization with its exact data table."""
    if kind not in _KINDS:
        raise ValueError("Chart kind must be bar, line, scatter or donut")
    rows = _records(value, x, y, kind)
    shapes, view_box, legend = _donut(rows) if kind == "donut" else _cartesian(kind, rows, x, y)
    title_id = nav.unique_id("chart-" + title)
    label = escape(nav.tr(_KINDS[kind]))
    table_rows = "".join(f'<tr><td>{escape(row[0])}</td><td>{escape(row[3])}</td></tr>' for row in rows)
    table = (f'<details class="chart-data"><summary>{escape(nav.tr("Chart data"))}</summary>'
             f'<table><thead><tr><th scope="col">{escape(x)}</th><th scope="col">{escape(y)}</th></tr></thead><tbody>{table_rows}</tbody></table></details>')
    return (f'<figure class="chart" data-kind="{kind}"><figcaption class="chart-title" id="{title_id}">{escape(title)}</figcaption>'
            f'<div class="chart-viewport"><svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}" role="img" aria-labelledby="{title_id}">'
            f'<desc>{label}: {escape(x)} / {escape(y)}</desc>{shapes}</svg></div>{legend}{table}</figure>')
