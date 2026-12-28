"""Escaped, dependency-free Markdown subset used by ScriptoBello."""
from html import escape
import re

from .fences import fence_length
from .navigation import Navigation, plain, safe_url
from .highlight import highlight_code
from .controls import code_block

_INLINE = re.compile(r"(`[^`\n]+`|\[[^\]\n]+\]\([^\s)]+\)|\*\*[^*\n]+\*\*|(?<!\*)\*[^*\n]+\*|~~[^~\n]+~~)")


def inline(value: str, nav: Navigation | None = None) -> str:
    rendered = []
    for part in _INLINE.split(value):
        if part.startswith("`") and part.endswith("`") and len(part) > 2:
            rendered.append("<code>" + escape(part[1:-1]) + "</code>")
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
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            rendered.append("<em>" + escape(part[1:-1]) + "</em>")
        else:
            rendered.append(escape(part))
    return "".join(rendered)


def _pipe_cells(line: str) -> list[str] | None:
    """Split an explicitly pipe-delimited row, supporting escaped and code pipes."""
    line = line.strip()
    if not line.startswith("|") or not line.endswith("|"):
        return None
    cells, cell = [], []
    code = False
    inner = line[1:-1]
    i = 0
    while i < len(inner):
        char = inner[i]
        if char == "\\" and i + 1 < len(inner) and inner[i + 1] in {"|", "\\"}:
            cell.append(inner[i + 1])
            i += 2
            continue
        if char == chr(96):
            code = not code
        if char == "|" and not code:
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


def _markdown_table(labels, alignment, rows, nav):
    def cells(values, tag):
        scope = ' scope="col"' if tag == "th" else ""
        return "".join(f'<{tag}{scope} class="align-{align}">{inline(value, nav)}</{tag}>'
                       for value, align in zip(values, alignment))

    head = "<thead><tr>" + cells(labels, "th") + "</tr></thead>"
    body = "<tbody>" + "".join("<tr>" + cells(row, "td") + "</tr>" for row in rows) + "</tbody>"
    return '<table class="markdown-table">' + head + body + "</table>"


def markdown(value: str, nav: Navigation | None = None) -> str:
    output, paragraph, code = [], [], []
    list_type = None
    fenced = 0
    language = ""

    def flush():
        if paragraph:
            output.append("<p>" + inline(" ".join(paragraph), nav) + "</p>")
            paragraph.clear()

    def close_list():
        nonlocal list_type
        if list_type:
            output.append(f"</{list_type}>")
            list_type = None

    lines = value.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        next_fence = fence_length(line, fenced)
        if next_fence != fenced:
            flush()
            close_list()
            if fenced:
                source = "\n".join(code)
                rendered = highlight_code(source, language)
                output.append(code_block(rendered, language, nav.language if nav else "en", interactive=nav.interactive if nav else True))
                code.clear()
            else:
                language = line[next_fence:].strip()
                if not re.fullmatch(r"[a-zA-Z0-9_+-]*", language):
                    language = ""
            fenced = next_fence
        elif fenced:
            code.append(line)
        elif not line.strip():
            flush()
            close_list()
        elif index < len(lines) and (table := _table_start(line, lines[index])):
            flush()
            close_list()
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
            close_list()
            level = len(match[1])
            rendered = inline(match[2], nav)
            output.append(nav.heading(level, plain(rendered), rendered) if nav else f"<h{level}>{rendered}</h{level}>")
        elif re.fullmatch(r"\s*(?:-{3,}|\*{3,}|_{3,})\s*", line):
            flush()
            close_list()
            output.append("<hr>")
        elif match := re.match(r"^\s*([-*+]|\d+\.)\s+(.+)$", line):
            flush()
            kind = "ol" if match[1][-1] == "." else "ul"
            if kind != list_type:
                close_list()
                start = int(match[1][:-1]) if kind == "ol" else 1
                output.append(f'<ol start="{start}">' if kind == "ol" and start != 1 else f"<{kind}>")
                list_type = kind
            task = re.fullmatch(r"\[([ xX])\]\s+(.+)", match[2]) if kind == "ul" else None
            if task:
                checked = task[1].lower() == "x"
                status = "Completed" if checked else "Not completed"
                label = escape(nav.tr(status) if nav else status, quote=True)
                output.append(f'<li class="task-item"><span class="task-check" role="img" aria-label="{label}">'
                              f'{"☑" if checked else "☐"}</span> {inline(task[2], nav)}</li>')
            else:
                output.append("<li>" + inline(match[2], nav) + "</li>")
        elif line.startswith("> "):
            flush()
            close_list()
            output.append("<blockquote>" + inline(line[2:], nav) + "</blockquote>")
        else:
            close_list()
            paragraph.append(line.strip())
    if fenced:
        raise ValueError("Unclosed fenced code block")
    flush()
    close_list()
    return "\n".join(output)
