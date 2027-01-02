"""Escaped, dependency-free Markdown subset used by ScriptoBello."""
from html import escape
import re
from urllib.parse import urlsplit

from .fences import fence_length
from .navigation import Navigation, plain, safe_url
from .highlight import highlight_code
from .controls import code_block
from .references import NOTE_REFERENCE, NOTE_TOKEN

# Match complete delimiter runs so longer inline spans can contain literal backticks.
_CODE_PATTERN = r"(?<!`)(?P<ticks>`{1,32})(?!`)(?P<code>[^\n]+?)(?<!`)(?P=ticks)(?!`)"
_AUTO_PATTERN = r"<(?i:https?://|mailto:)[^\s<>]+>"
_INLINE = re.compile(_CODE_PATTERN + r"|\[[^\]\n]+\]\([^\s)]+\)|\*\*[^*\n]+\*\*|(?<!\*)\*[^*\n]+\*|~~[^~\n]+~~|" + _AUTO_PATTERN + "|" + NOTE_TOKEN)
_CODE_SPAN = re.compile(_CODE_PATTERN)


def inline(value: str, nav: Navigation | None = None, *, notes: bool = False) -> str:
    rendered = []
    end = 0
    for token in _INLINE.finditer(value):
        rendered.append(escape(value[end:token.start()]))
        end = token.end()
        part = token.group()
        if token.group("ticks"):
            content = token.group("code")
            # Padded spans allow literal backticks at either edge.
            if content.startswith(" ") and content.endswith(" ") and content.strip(" "):
                content = content[1:-1]
            rendered.append("<code>" + escape(content) + "</code>")
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            rendered.append("<strong>" + escape(part[2:-2]) + "</strong>")
        elif part.startswith("~~") and part.endswith("~~") and len(part) > 4:
            rendered.append("<del>" + escape(part[2:-2]) + "</del>")
        elif match := re.fullmatch(r"\[([^\]]+)\]\(([^\s)]+)\)", part):
            try:
                url = nav.url(match[2]) if nav else safe_url(match[2])
                download = nav.download_attribute(url) if nav else ""
                rendered.append(f'<a href="{escape(url, quote=True)}"{download}>{escape(match[1])}</a>')
            except ValueError:
                rendered.append(escape(part))
        elif re.fullmatch(_AUTO_PATTERN, part):
            try:
                url = nav.url(part[1:-1]) if nav else safe_url(part[1:-1])
                parsed = urlsplit(url)
                if parsed.scheme in {"http", "https"} and not parsed.netloc:
                    raise ValueError("Autolink requires a host")
                rendered.append(f'<a href="{escape(url, quote=True)}">{escape(part[1:-1])}</a>')
            except ValueError:
                rendered.append(escape(part))
        elif notes and nav is not None and nav.notes is not None and (match := re.fullmatch(NOTE_REFERENCE, part)):
            rendered.append(nav.notes.reference(match[1], nav))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            rendered.append("<em>" + escape(part[1:-1]) + "</em>")
        else:
            rendered.append(escape(part))
    rendered.append(escape(value[end:]))
    return "".join(rendered)


def _pipe_cells(line: str) -> list[str] | None:
    """Split an explicitly pipe-delimited row, supporting escaped and code pipes."""
    line = line.strip()
    if not line.startswith("|") or not line.endswith("|"):
        return None
    cells, cell = [], []
    inner = line[1:-1]
    spans = {match.start(): match for match in _CODE_SPAN.finditer(inner)}
    i = 0
    while i < len(inner):
        if i in spans:
            match = spans[i]
            cell.append(match.group())
            i = match.end()
            continue
        char = inner[i]
        if char == "\\" and i + 1 < len(inner) and inner[i + 1] in {"|", "\\"}:
            cell.append(inner[i + 1])
            i += 2
            continue
        if char == "|":
            cells.append("".join(cell).strip())
            cell = []
        else:
            cell.append(char)
        i += 1
    cells.append("".join(cell).strip())
    return cells


def _table_start(header: str, separator: str):
    labels, cells = _pipe_cells(header), _pipe_cells(separator)
    if not labels or not cells or len(labels) != len(cells):
        return None
    if not all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
        return None
    alignment = ["center" if cell.startswith(":") and cell.endswith(":")
                 else "right" if cell.endswith(":") else "left" for cell in cells]
    return labels, alignment


def scrollable_table(html, nav=None, *, label=""):
    """Keep the native table semantics and make overflow keyboard reachable."""
    title = label or (nav.tr("Scrollable table") if nav else "Scrollable table")
    return f'<div class="table-scroll" role="region" aria-label="{escape(title, quote=True)}" tabindex="0">{html}</div>'


def _markdown_table(labels, alignment, rows, nav):
    def cells(values, tag):
        scope = ' scope="col"' if tag == "th" else ""
        return "".join(f'<{tag}{scope} class="align-{align}">{inline(value, nav, notes=True)}</{tag}>'
                       for value, align in zip(values, alignment))

    head = "<thead><tr>" + cells(labels, "th") + "</tr></thead>"
    body = "<tbody>" + "".join("<tr>" + cells(row, "td") + "</tr>" for row in rows) + "</tbody>"
    return scrollable_table('<table class="markdown-table">' + head + body + "</table>", nav)


_LIST = re.compile(r"^(?P<indent>[ \t]*)(?P<marker>[-*+]|\d+\.)\s+(?P<body>.+)$")


def _list_match(line):
    match = _LIST.match(line)
    if not match:
        return None
    indent = len(match["indent"].expandtabs(4))
    kind = "ol" if match["marker"].endswith(".") else "ul"
    return indent, kind, match["marker"], match["body"]


def _render_list(lines, start_index, nav, depth=0):
    """Render adjacent, indented lists while preserving alternating list types."""
    if depth >= 8:
        raise ValueError("Markdown list nesting is limited to eight levels")
    indent, kind, marker, _ = _list_match(lines[start_index])
    start = int(marker[:-1]) if kind == "ol" else 1
    html = [f'<ol start="{start}">' if kind == "ol" and start != 1 else f"<{kind}>"]
    index = start_index
    while index < len(lines):
        match = _list_match(lines[index])
        if not match or match[:2] != (indent, kind):
            break
        _, _, _, body = match
        task = re.fullmatch(r"\[([ xX])\]\s+(.+)", body) if kind == "ul" else None
        if task:
            checked = task[1].lower() == "x"
            status = "Completed" if checked else "Not completed"
            label = escape(nav.tr(status) if nav else status, quote=True)
            html.append(f'<li class="task-item"><span class="task-check" role="img" aria-label="{label}">'
                        f'{"☑" if checked else "☐"}</span> {inline(task[2], nav, notes=True)}')
        else:
            html.append("<li>" + inline(body, nav, notes=True))
        index += 1
        while index < len(lines) and (child := _list_match(lines[index])) and child[0] > indent:
            nested, index = _render_list(lines, index, nav, depth + 1)
            html.append(nested)
        html.append("</li>")
    html.append(f"</{kind}>")
    return "".join(html), index


def _quote(lines, index, nav):
    rows = []
    while index < len(lines) and re.match(r"^>(?: |$)", lines[index]):
        rows.append(lines[index][1:].removeprefix(" "))
        index += 1
    alert = re.fullmatch(r"\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", rows[0], re.I)
    if alert:
        kind = alert[1].lower()
        label = nav.tr(kind.title()) if nav else kind.title()
        rows = rows[1:]
        opening = f'<aside class="callout admonition" data-kind="{kind}"><strong>{escape(label)}</strong><div class="admonition-body">'
        ending = "</div></aside>"
    else:
        opening, ending = "<blockquote>", "</blockquote>"
    paragraphs = []
    for part in "\n".join(rows).split("\n\n"):
        if part.strip():
            paragraphs.append("<p>" + inline(" ".join(part.splitlines()), nav, notes=True) + "</p>")
    return opening + "".join(paragraphs) + ending, index


def markdown(value: str, nav: Navigation | None = None) -> str:
    output, paragraph, code = [], [], []
    fenced = 0
    language = ""
    filename = ""

    def flush():
        if paragraph:
            output.append("<p>" + inline(" ".join(paragraph), nav, notes=True) + "</p>")
            paragraph.clear()

    lines = value.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        next_fence = fence_length(line, fenced)
        if next_fence != fenced:
            flush()
            if fenced:
                source = "\n".join(code)
                rendered = highlight_code(source, language)
                output.append(code_block(rendered, language, nav.language if nav else "en", filename, interactive=nav.interactive if nav else True))
                code.clear()
            else:
                language, _, filename = line[next_fence:].strip().partition("|")
                language, filename = language.strip().removeprefix("@"), filename.strip()
                if not re.fullmatch(r"[a-zA-Z0-9_+-]*", language):
                    language = ""
            fenced = next_fence
        elif fenced:
            code.append(line)
        elif not line.strip():
            flush()
        elif index < len(lines) and (table := _table_start(line, lines[index])):
            flush()
            labels, alignment = table
            index += 1  # consume the separator line
            rows = []
            while index < len(lines):
                cells = _pipe_cells(lines[index])
                if cells is None or len(cells) != len(labels):
                    break
                rows.append(cells)
                index += 1
            output.append(_markdown_table(labels, alignment, rows, nav))
        elif match := re.match(r"^(#{1,6})\s+(.+)$", line):
            flush()
            level = len(match[1])
            rendered = inline(match[2], nav)
            output.append(nav.heading(level, plain(rendered), rendered) if nav else f"<h{level}>{rendered}</h{level}>")
        elif re.fullmatch(r"\s*(?:-{3,}|\*{3,}|_{3,})\s*", line):
            flush()
            output.append("<hr>")
        elif _list_match(line):
            flush()
            nested, index = _render_list(lines, index - 1, nav)
            output.append(nested)
        elif re.match(r"^>(?: |$)", line):
            flush()
            quote, index = _quote(lines, index - 1, nav)
            output.append(quote)
        else:
            paragraph.append(line.strip())
    if fenced:
        raise ValueError("Unclosed fenced code block")
    flush()
    return "\n".join(output)
