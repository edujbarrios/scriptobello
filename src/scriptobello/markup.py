"""Escaped, dependency-free Markdown subset used by ScriptoBello."""
from html import escape
import re

from .fences import fence_length
from .navigation import Navigation, plain, safe_url
from .highlight import python_code
from .controls import code_block

_INLINE = re.compile(r"(`[^`\n]+`|\[[^\]\n]+\]\([^\s)]+\)|\*\*[^*\n]+\*\*|(?<!\*)\*[^*\n]+\*)")


def inline(value: str, nav: Navigation | None = None) -> str:
    rendered = []
    for part in _INLINE.split(value):
        if part.startswith("`") and part.endswith("`") and len(part) > 2:
            rendered.append("<code>" + escape(part[1:-1]) + "</code>")
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            rendered.append("<strong>" + escape(part[2:-2]) + "</strong>")
        elif match := re.fullmatch(r"\[([^\]]+)\]\(([^\s)]+)\)", part):
            try:
                url = nav.url(match[2]) if nav else safe_url(match[2])
                rendered.append(f'<a href="{escape(url, quote=True)}">{escape(match[1])}</a>')
            except ValueError:
                rendered.append(escape(part))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            rendered.append("<em>" + escape(part[1:-1]) + "</em>")
        else:
            rendered.append(escape(part))
    return "".join(rendered)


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

    for line in value.splitlines():
        next_fence = fence_length(line, fenced)
        if next_fence != fenced:
            flush()
            close_list()
            if fenced:
                source = "\n".join(code)
                rendered = python_code(source) if language.lower() in {"python", "py"} else escape(source)
                output.append(code_block(rendered, language, nav.language if nav else "en"))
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
