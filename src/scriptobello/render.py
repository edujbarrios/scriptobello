"""Small, escaped HTML renderer for the initial language subset."""
from collections.abc import Mapping, Sequence
from html import escape
import inspect
import re
from types import ModuleType
from urllib.parse import urlsplit

from .source import Document, Page
from .theme import theme_css


CSS = """
*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;color:var(--ink);background:var(--bg);font:17px/1.65 system-ui,sans-serif}
header{border-bottom:1px solid var(--line);background:var(--surface)}
nav{max-width:72rem;margin:auto;padding:1rem 2rem;display:flex;align-items:center;gap:1.5rem;flex-wrap:wrap}
.brand{font-size:1.3rem;font-weight:750;margin-right:auto;color:var(--ink)}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}a[aria-current]{font-weight:700}
main{max-width:52rem;margin:3rem auto;padding:0 2rem 4rem;min-height:60vh}
h1,h2,h3{line-height:1.2;letter-spacing:-.03em}h1{font-size:2.6rem}h2{font-size:1.8rem;margin-top:2rem}
.hero{background:var(--hero);border:1px solid var(--line);border-radius:1rem;padding:2.5rem;margin:1.5rem 0}.hero h1{margin:0}
.button{display:inline-block;background:var(--accent);color:var(--on-accent);padding:.65rem 1rem;border-radius:.5rem;font-weight:650}
.theme-toggle{display:inline-flex;align-items:center;gap:.45rem;background:var(--surface);color:var(--ink);border:1px solid var(--line);border-radius:.5rem;padding:.45rem .7rem;cursor:pointer;font:inherit;font-size:.85rem}
.theme-toggle:hover{border-color:var(--accent)}a:focus-visible,button:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
pre{overflow:auto;background:var(--code);padding:1rem;border-radius:.5rem}code{background:var(--code);padding:.1rem .25rem;border-radius:.2rem}
table{width:100%;border-collapse:collapse;display:block;overflow:auto}th,td{text-align:left;padding:.6rem 1rem;border-bottom:1px solid var(--line)}th{background:var(--code)}
footer{border-top:1px solid var(--line);text-align:center;padding:1.25rem;color:var(--muted);font-size:.875rem}
@media(max-width:600px){main{margin:1.5rem auto;padding:0 1rem 2rem}nav{padding:.75rem 1rem;gap:.8rem}h1{font-size:2rem}.hero{padding:1.5rem}}
"""

THEME_INIT = """
(() => {
    const root = document.documentElement;
    try {
        const saved = localStorage.getItem("scriptobello:theme:" + root.dataset.themeKey);
        if (saved === "light" || saved === "dark") root.dataset.theme = saved;
    } catch (error) { /* Default to dark when storage is unavailable. */ }
})();
"""

THEME_TOGGLE = """
(() => {
    const root = document.documentElement;
    const toggle = document.getElementById("theme-toggle");
    const icon = toggle.querySelector("[data-theme-icon]");
    const label = toggle.querySelector("[data-theme-label]");
    function update() {
        const isDark = root.dataset.theme !== "light";
        icon.textContent = isDark ? "☀" : "☾";
        label.textContent = isDark ? "Light mode" : "Dark mode";
        toggle.setAttribute("aria-label", isDark ? "Switch to light mode" : "Switch to dark mode");
    }
    toggle.addEventListener("click", () => {
        root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
        try {
            localStorage.setItem("scriptobello:theme:" + root.dataset.themeKey, root.dataset.theme);
        } catch (error) { /* Still allow toggling without storage. */ }
        update();
    });
    update();
    toggle.hidden = false;
})();
"""


def inline(value: str) -> str:
    # Treat HTML in source as literal; format only this MVP's inline elements.
    parts = re.split(r"(`[^`]+`|\*\*[^*]+\*\*)", value)
    rendered = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 2:
            rendered.append("<code>" + escape(part[1:-1]) + "</code>")
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            rendered.append("<strong>" + escape(part[2:-2]) + "</strong>")
        else:
            rendered.append(escape(part))
    return "".join(rendered)


def markdown(value: str) -> str:
    output, paragraph, code = [], [], []
    fenced = False

    def flush():
        if paragraph:
            output.append("<p>" + inline(" ".join(paragraph)) + "</p>")
            paragraph.clear()

    for line in value.splitlines():
        if line.startswith("```"):
            flush()
            if fenced:
                output.append("<pre><code>" + escape("\n".join(code)) + "</code></pre>")
                code.clear()
            fenced = not fenced
        elif fenced:
            code.append(line)
        elif not line.strip():
            flush()
        elif match := re.match(r"^(#{1,6})\s+(.+)$", line):
            flush()
            level = len(match[1])
            output.append(f"<h{level}>{inline(match[2])}</h{level}>")
        else:
            paragraph.append(line.strip())
    if fenced:
        raise ValueError("Unclosed fenced code block")
    flush()
    return "\n".join(output)


def button(value: str) -> str:
    label, sep, url = value.partition("|")
    url = url.strip()
    if not sep or not label.strip() or not url:
        raise ValueError("Button syntax: @button: Label | URL")
    if any(ord(char) < 32 for char in url) or "\\" in url:
        raise ValueError("Invalid button URL")
    parsed = urlsplit(url)
    if parsed.scheme not in {"", "http", "https", "mailto"} or url.startswith("//"):
        raise ValueError("Unsupported button URL")
    return f'<p><a class="button" href="{escape(url, quote=True)}">{inline(label.strip())}</a></p>'


def table(value) -> str:
    if callable(getattr(value, "to_dicts", None)):
        value = value.to_dicts()  # Polars
    elif callable(getattr(value, "to_dict", None)) and not isinstance(value, Mapping):
        value = value.to_dict(orient="records")  # Pandas
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise ValueError("@table expects a sequence of records or a dataframe")
    if not value:
        return "<p>No data.</p>"
    if not all(isinstance(row, Mapping) for row in value):
        raise ValueError("@table records must be mappings")
    columns = list(dict.fromkeys(key for row in value for key in row))
    headings = "".join(f"<th>{escape(str(key))}</th>" for key in columns)
    rows = "".join("<tr>" + "".join(f"<td>{escape(str(row.get(key, '')))}</td>"
                                  for key in columns) + "</tr>" for row in value)
    return f"<table><thead><tr>{headings}</tr></thead><tbody>{rows}</tbody></table>"


def autodoc(module: ModuleType) -> str:
    if not isinstance(module, ModuleType):
        raise ValueError("@autodoc expects an imported module")
    exports = getattr(module, "__all__", None)
    if exports is None:
        exports = [name for name, obj in vars(module).items()
                   if not name.startswith("_") and getattr(obj, "__module__", None) == module.__name__]
    result = [f"<h2>{escape(module.__name__)}</h2>"]
    if inspect.getdoc(module):
        result.append(f"<p>{escape(inspect.getdoc(module))}</p>")
    for name in sorted(exports):
        obj = vars(module).get(name)
        if not (inspect.isfunction(obj) or inspect.isclass(obj) or inspect.isbuiltin(obj)):
            continue
        try:
            signature = str(inspect.signature(obj))
        except (ValueError, TypeError):
            signature = ""
        result.append(f"<h3><code>{escape(name + signature)}</code></h3>")
        if doc := inspect.getdoc(obj):
            result.append(f"<pre>{escape(doc)}</pre>")
    return "\n".join(result)


def render(doc: Document, page: Page, namespace: Mapping) -> str:
    def lookup(name):
        if not name.isidentifier() or name not in namespace:
            raise ValueError(f"Unknown Python name: {name!r}")
        return namespace[name]

    blocks = []
    for block in page.blocks:
        try:
            if block.kind == "markdown":
                blocks.append(markdown(block.value))
            elif block.kind == "button":
                blocks.append(button(block.value))
            elif block.kind == "hero":
                blocks.append(f'<section class="hero"><h1>{inline(block.value)}</h1></section>')
            elif block.kind == "section":
                blocks.append(f"<h2>{inline(block.value)}</h2>")
            elif block.kind == "table":
                blocks.append(table(lookup(block.value)))
            elif block.kind == "autodoc":
                blocks.append(autodoc(lookup(block.value)))
        except ValueError as exc:
            raise ValueError(f"Line {block.line}: {exc}") from exc
    links = []
    for item in doc.pages:
        current = ' aria-current="page"' if item.path == page.path else ""
        links.append(f'<a href="{escape(item.path)}"{current}>{escape(item.title)}</a>')
    return f"""<!doctype html>
<html lang="en" data-theme="dark" data-theme-key="{escape(doc.title, quote=True)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(page.title)} · {escape(doc.title)}</title><script>{THEME_INIT}</script><style>{theme_css(doc.color)}{CSS}</style></head>
<body><header><nav><a class="brand" href="/">{escape(doc.title)}</a>{''.join(links)}<button class="theme-toggle" id="theme-toggle" type="button" aria-label="Switch to light mode" hidden><span data-theme-icon aria-hidden="true">☀</span><span data-theme-label>Light mode</span></button></nav></header>
<main>{''.join(blocks)}</main><footer>Built with ScriptoBello</footer><script>{THEME_TOGGLE}</script></body></html>"""
