"""Small, escaped HTML renderer for the initial language subset."""
from collections.abc import Mapping, Sequence
import base64
from io import BytesIO
from dataclasses import dataclass
from html import escape

from .source import Document, Page
from .autodoc import autodoc, autodoc_package
from .markup import inline, markdown
from .media import image
from .navigation import Navigation, page_url, plain, safe_url, search_entries
from .search import SEARCH_JS, search_data, search_html
from .controls import COPY_JS
from .theme import theme_css


CSS = """
*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;color:var(--ink);background:var(--bg);font:17px/1.65 system-ui,sans-serif}
header{border-bottom:1px solid var(--line);background:var(--surface)}
nav{max-width:72rem;margin:auto;padding:1rem 2rem;display:flex;align-items:center;gap:1.5rem;flex-wrap:wrap}
.brand{font-size:1.3rem;font-weight:750;margin-right:auto;color:var(--ink)}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}a[aria-current]{font-weight:700}
main{min-width:0;max-width:52rem;margin:0 auto;width:100%;overflow-wrap:break-word}
.layout{max-width:78rem;margin:3rem auto;padding:0 2rem 4rem;min-height:60vh;display:grid;grid-template-columns: minmax(0,1fr);gap:3rem}
.layout.has-toc{grid-template-columns:minmax(0,1fr) minmax(0,13rem)}
.toc{align-self:start;position:sticky;top:1.5rem;border-left:1px solid var(--line);padding-left:1rem;font-size:.86rem;max-height:calc(100vh - 3rem);overflow:auto}
.toc h2{font-size:.92rem;margin:0 0 .65rem}.toc ul{list-style:none;padding:0;margin:0}.toc li{margin:.4rem 0;overflow-wrap:anywhere}.toc-level-1{padding-left:.6rem}.toc-level-2{padding-left:1.2rem}
.toc a{color:var(--muted)}.toc a:hover{color:var(--accent)}
h1,h2,h3,h4{scroll-margin-top:1.25rem}
hr{border:0;border-top:1px solid var(--line);margin:2rem 0}
blockquote{border-left:3px solid var(--accent);margin:1rem 0;padding:.6rem 1rem;color:var(--muted);background:var(--surface)}
.api-entry{border:1px solid var(--line);border-radius:.7rem;padding:1.25rem;margin:1.1rem 0;background:var(--surface)}
.api-entry h2,.api-entry h3,.api-entry h4{margin:0;overflow-wrap:anywhere}.api-kind{color:var(--muted);font-size:.83rem;margin:.5rem 0}
.api-fields{margin:.65rem 0}.api-fields dt{margin-top:.7rem;font-weight:650}.api-field-type{color:var(--muted);font-size:.85rem;font-weight:400;margin-left:.6rem}.api-fields dd{margin:.25rem 0 .7rem 1rem;color:var(--ink)}.api-fields dd p{margin:.2rem 0}
.api-signature{margin:.65rem 0;background:var(--code)}.api-section h5{font-size:.95rem;margin:1.1rem 0 .45rem}.docstring{white-space:pre-wrap;overflow-wrap:anywhere}.api-empty,.api-return{color:var(--muted)}
.callout{border:1px solid var(--line);border-left:4px solid var(--accent);background:var(--surface);padding:1rem;border-radius:.5rem;margin:1.3rem 0}.callout p{margin:.3rem 0 0}.callout strong{color:var(--accent)}
.plot{margin:1.5rem 0}.plot img{display:block;width:100%;height:auto;border-radius:.7rem}.plot figcaption{color:var(--muted);font-size:.9rem;margin:.6rem 0;text-align:center}
 .columns,.gallery{display:grid;grid-template-columns:repeat(var(--columns),minmax(0,1fr));gap:1rem;margin:1.5rem 0;align-items:stretch}
.card{min-width:0;background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:1.3rem}
.card h3{margin-top:0;font-size:1.25rem}.card>:last-child{margin-bottom:0}
.image{margin:1.5rem 0;min-width:0}.image img{display:block;width:100%;height:auto;border-radius:.65rem}
.image figcaption{font-size:.9rem;color:var(--muted);text-align:center;margin-top:.5rem}.gallery .image{margin:0}
@media(max-width:850px){.columns,.gallery{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.columns,.gallery{grid-template-columns:minmax(0,1fr)}}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.site-search{position:relative;min-width:10rem}.site-search input{width:100%;font:inherit;font-size:.9rem;padding:.5rem .75rem;border-radius:.5rem;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
.site-search input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.search-panel{position:absolute;top:calc(100% + .4rem);right:0;width:min(23rem,85vw);max-height:60vh;overflow:auto;background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.65rem;z-index:10;box-shadow:0 8px 24px #00000022}
.search-panel p{font-size:.82rem;color:var(--muted);margin:.2rem .25rem .5rem}.search-panel ul{list-style:none;margin:0;padding:0}
.search-panel a{display:block;padding:.6rem;border-radius:.4rem}.search-panel a:hover,.search-panel a:focus-visible{background:var(--hero);text-decoration:none}.search-panel small{display:block;color:var(--muted);font-size:.8rem}
h1,h2,h3{line-height:1.2;letter-spacing:-.03em}h1{font-size:2.6rem}h2{font-size:1.8rem;margin-top:2rem}
.hero{background:var(--hero);border:1px solid var(--line);border-radius:1rem;padding:2.5rem;margin:1.5rem 0}.hero h1{margin:0}
.button{display:inline-block;background:var(--accent);color:var(--on-accent);padding:.65rem 1rem;border-radius:.5rem;font-weight:650}
.theme-toggle{display:inline-flex;align-items:center;gap:.45rem;background:var(--surface);color:var(--ink);border:1px solid var(--line);border-radius:.5rem;padding:.45rem .7rem;cursor:pointer;font:inherit;font-size:.85rem}
.theme-toggle:hover{border-color:var(--accent)}a:focus-visible,button:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
pre{overflow:auto;background:var(--code);padding:1rem;border-radius:.5rem}code{background:var(--code);padding:.1rem .25rem;border-radius:.2rem}
table{width:100%;border-collapse:collapse;display:block;overflow:auto}th,td{text-align:left;padding:.6rem 1rem;border-bottom:1px solid var(--line)}th{background:var(--code)}
.syntax-keyword,.syntax-builtin{color:var(--accent);font-weight:650}.syntax-string{color:var(--ink)}.syntax-number{color:var(--accent)}.syntax-comment{color:var(--muted);font-style:italic}
pre code{padding:0;background:transparent}
.skip-link{position:absolute;left:1rem;top:.5rem;z-index:20;background:var(--surface);padding:.6rem 1rem;border:1px solid var(--accent);border-radius:.5rem;transform:translateY(-200%)}
.skip-link:focus{transform:translateY(0)}
.details{border:1px solid var(--line);border-radius:.8rem;margin:1.2rem 0;background:var(--surface);overflow-wrap:anywhere}
.details summary{padding:1rem 1.2rem;font-weight:650;cursor:pointer;color:var(--ink)}
.details summary:hover{color:var(--accent)}
.details summary:focus-visible{outline:2px solid var(--accent);outline-offset:-3px}
.details-body{padding:0 1.2rem 1rem}.details-body>:first-child{margin-top:0}.details-body>:last-child{margin-bottom:0}
.metric{min-width:0;background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:1.3rem;display:flex;flex-direction:column;justify-content:center;gap:.45rem;overflow-wrap:anywhere}
.metric-label{font-size:.92rem;color:var(--muted);font-weight:650}.metric-value{font-size:clamp(1.65rem,3vw,2.4rem);line-height:1.15;font-weight:750;color:var(--accent);font-variant-numeric:tabular-nums}.metric-detail{font-size:.88rem;color:var(--muted)}
.code-block{position:relative;margin:1rem 0;min-width:0}.code-block pre{margin:0}.code-block:has(.copy-code:not([hidden])) pre{padding-top:2.85rem}
.copy-code{position:absolute;top:.45rem;right:.45rem;max-width:calc(100% - .9rem);border:1px solid var(--line);border-radius:.4rem;background:var(--surface);color:var(--ink);font:inherit;font-size:.78rem;padding:.3rem .55rem;cursor:pointer}
.copy-code:hover{border-color:var(--accent)}
.legal-links{display:flex;flex-wrap:wrap;justify-content:center;gap:.5rem 1rem;margin:.5rem 0}.legal-notice{margin:.5rem 0;overflow-wrap:anywhere}
footer{border-top:1px solid var(--line);text-align:center;padding:1.25rem;color:var(--muted);font-size:.875rem}
@media(max-width:850px){.layout.has-toc{grid-template-columns:minmax(0,1fr)}.toc{position:static;max-height:none;grid-row:1;border:1px solid var(--line);padding:.8rem 1rem;border-radius:.5rem}}
@media(max-width:600px){.layout{margin:1.5rem auto;padding:0 1rem 2rem;gap:1.5rem}nav{padding:.75rem 1rem;gap:.8rem}h1{font-size:2rem}.hero{padding:1.5rem}.site-search{flex:1 0 100%;order:2}.search-panel{right:0;left:0;width:100%}}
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
    const labels = toggle.dataset || {};
    function update() {
        const isDark = root.dataset.theme !== "light";
        icon.textContent = isDark ? "☀" : "☾";
        label.textContent = isDark ? labels.light || "Light mode" : labels.dark || "Dark mode";
        toggle.setAttribute("aria-label", isDark ? labels.switchLight || "Switch to light mode" : labels.switchDark || "Switch to dark mode");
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


def button(value: str, nav: Navigation | None = None) -> str:
    label, sep, url = value.partition("|")
    if not sep or not label.strip() or not url.strip():
        raise ValueError("Button syntax: @button: Label | URL")
    url = nav.url(url) if nav else safe_url(url)
    return f'<p><a class="button" href="{escape(url, quote=True)}">{inline(label.strip(), nav)}</a></p>'


def callout(value: str, nav: Navigation) -> str:
    kind, sep, content = value.partition("|")
    kind = kind.strip().lower()
    if not sep or kind not in {"note", "tip", "info", "warning"} or not content.strip():
        raise ValueError("Callout syntax: @callout note|tip|info|warning | Text")
    return f'<aside class="callout"><strong>{escape(nav.tr(kind.title()))}</strong><p>{inline(content.strip(), nav)}</p></aside>'


def plot(value, caption: str) -> str:
    """Embed a matplotlib-compatible figure without a runtime dependency."""
    savefig = getattr(value, "savefig", None)
    if not callable(savefig):
        raise ValueError("@plot expects a matplotlib Figure (or compatible savefig object)")
    output = BytesIO()
    savefig(output, format="png", bbox_inches="tight")
    data = output.getvalue()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("@plot did not return a PNG")
    image = base64.b64encode(data).decode("ascii")
    label = escape(caption, quote=True)
    return f'<figure class="plot"><img src="data:image/png;base64,{image}" alt="{label}" loading="lazy"><figcaption>{escape(caption)}</figcaption></figure>'


def table(value, nav: Navigation | None = None) -> str:
    if callable(getattr(value, "to_dicts", None)):
        value = value.to_dicts()  # Polars
    elif callable(getattr(value, "to_dict", None)) and not isinstance(value, Mapping):
        value = value.to_dict(orient="records")  # Pandas
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise ValueError("@table expects a sequence of records or a dataframe")
    if not value:
        return f"<p>{escape(nav.tr('No data.') if nav else 'No data.')}</p>"
    if not all(isinstance(row, Mapping) for row in value):
        raise ValueError("@table records must be mappings")
    columns = list(dict.fromkeys(key for row in value for key in row))
    headings = "".join(f'<th scope="col">{escape(str(key))}</th>' for key in columns)
    rows = "".join("<tr>" + "".join(f"<td>{escape(str(row.get(key, '')))}</td>"
                                  for key in columns) + "</tr>" for row in value)
    return f"<table><thead><tr>{headings}</tr></thead><tbody>{rows}</tbody></table>"


@dataclass
class RenderedPage:
    page: Page
    nav: Navigation
    content: str


def render_content(doc: Document, page: Page, namespace: Mapping) -> RenderedPage:
    nav = Navigation(page.path, {item.path for item in doc.pages}, language=doc.language)

    def lookup(name, *, dotted=False):
        names = name.split(".") if dotted else [name]
        if not all(item.isidentifier() for item in names) or names[0] not in namespace:
            raise ValueError(f"Unknown Python name: {name!r}")
        value = namespace[names[0]]
        for part in names[1:]:
            if part.startswith("_"):
                raise ValueError(f"Non-public Python member: {name!r}")
            try:
                value = vars(value)[part]
            except (TypeError, KeyError) as exc:
                raise ValueError(f"Unknown Python member: {name!r}") from exc
        return value

    def render_block(block):
        try:
            if block.kind == "markdown":
                return markdown(block.value, nav)
            if block.kind == "button":
                return button(block.value, nav)
            if block.kind in {"hero", "section"}:
                rendered = inline(block.value, nav)
                heading = nav.heading(1 if block.kind == "hero" else 2, plain(rendered), rendered)
                return f'<section class="hero">{heading}</section>' if block.kind == "hero" else heading
            if block.kind == "table":
                return table(lookup(block.value), nav)
            if block.kind == "autodoc":
                return autodoc(lookup(block.value, dotted=True), nav)
            if block.kind == "autodoc-package":
                return autodoc_package(lookup(block.value, dotted=True), nav)
            if block.kind == "callout":
                return callout(block.value, nav)
            if block.kind == "plot":
                name, sep, caption = block.value.partition("|")
                if not sep or not caption.strip():
                    raise ValueError("Plot syntax: @plot figure | Description")
                return plot(lookup(name.strip()), caption.strip())
            if block.kind == "image":
                return image(block.value, doc.source, nav)
            if block.kind in {"columns", "gallery"}:
                content = "".join(render_block(child) for child in block.children)
                return f'<div class="{block.kind}" style="--columns:{int(block.value)}">{content}</div>'
            if block.kind == "details":
                summary = inline(block.value, nav)
                content = "".join(render_block(child) for child in block.children)
                return f'<details class="details"><summary>{summary}</summary><div class="details-body">{content}</div></details>'
            if block.kind == "metric":
                parts = [part.strip() for part in block.value.split("|", 2)]
                if len(parts) < 2 or not parts[0] or not parts[1]:
                    raise ValueError("Metric syntax: @metric variable | Label | Optional description")
                value = escape(str(lookup(parts[0])))
                label = inline(parts[1], nav)
                detail = f'<div class="metric-detail">{inline(parts[2], nav)}</div>' if len(parts) == 3 and parts[2] else ""
                return f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div>{detail}</div>'
            if block.kind == "card":
                title = inline(block.value, nav)
                heading = nav.heading(3, plain(title), title) if block.value else ""
                content = "".join(render_block(child) for child in block.children)
                return f'<section class="card">{heading}{content}</section>'
            raise ValueError(f"Unsupported block {block.kind!r}")
        except ValueError as exc:
            raise ValueError(f"Line {block.line}: {exc}") from exc

    return RenderedPage(page, nav, "".join(render_block(block) for block in page.blocks))


def legal_footer(doc: Document, nav: Navigation) -> str:
    values = doc.legal
    if not values:
        return ""
    spanish = doc.language.lower().split("-")[0] == "es"
    labels = {
        "terms": ("Terms and conditions", "Términos y condiciones"),
        "privacy": ("Privacy policy", "Privacidad"),
        "cookies": ("Cookie policy", "Política de cookies"),
        "legal": ("Legal notice", "Aviso legal"),
        "contact": ("Contact", "Contacto"),
    }
    notice = []
    if "copyright" in values:
        year, _, owner = values["copyright"].partition("|")
        notice.append(f"© {year.strip()} {owner.strip()}")
    if "rights" in values:
        notice.append(values["rights"])
    if "license" in values:
        notice.append(("Licencia: " if spanish else "License: ") + values["license"])
    links = []
    for key, names in labels.items():
        if key not in values:
            continue
        target = values[key]
        if key == "contact" and "@" in target and ":" not in target and "/" not in target:
            target = "mailto:" + target
        url = escape(nav.url(target), quote=True)
        links.append(f'<a href="{url}">{escape(names[int(spanish)])}</a>')
    result = f'<p class="legal-notice">{escape(" · ".join(notice))}</p>' if notice else ""
    if links:
        label = "Información legal" if spanish else "Legal information"
        result += f'<div class="legal-links" role="group" aria-label="{label}">{"".join(links)}</div>'
    return result


def render_page(doc: Document, item: RenderedPage, entries: list[dict]) -> str:
    page, nav = item.page, item.nav
    links = []
    for target in doc.pages:
        current = ' aria-current="page"' if target.path == page.path else ""
        links.append(f'<a href="{escape(page_url(page.path, target.path), quote=True)}"{current}>{escape(target.title)}</a>')
    toc = nav.toc()
    layout = "layout has-toc" if toc else "layout"
    description = f'<meta name="description" content="{escape(doc.description, quote=True)}">' if doc.description else ""
    seo = ""
    if doc.seo:
        title = doc.seo.get("seo-title", f"{page.title} · {doc.title}")
        summary = doc.seo.get("seo-description", doc.description)
        tags = {"og:title": title, "og:description": summary}
        if "seo-image" in doc.seo:
            from urllib.parse import urlsplit
            image_url = safe_url(doc.seo["seo-image"])
            parsed = urlsplit(image_url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError("@seo-image requires an absolute HTTP(S) URL")
            tags["og:image"] = image_url
        seo = "".join(f'<meta property="{key}" content="{escape(value, quote=True)}">' for key, value in tags.items() if value)
        if "seo-description" in doc.seo:
            description = f'<meta name="description" content="{escape(summary, quote=True)}">'
    footer = inline(doc.footer if doc.footer is not None else nav.tr("Built with ScriptoBello"), nav)
    tr = lambda message: escape(nav.tr(message), quote=True)
    return f"""<!doctype html>
<html lang="{escape(doc.language, quote=True)}" data-theme="dark" data-theme-key="{escape(doc.title, quote=True)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(page.title)} · {escape(doc.title)}</title>{description}{seo}<script>{THEME_INIT}</script><style>{theme_css(doc.color)}{CSS}</style></head>
<body><a class="skip-link" href="#main-content">{tr("Skip to content")}</a><header><nav aria-label="{tr("Main navigation")}"><a class="brand" href="{escape(page_url(page.path, "/"), quote=True)}">{escape(doc.title)}</a>{''.join(links)}{search_html(doc.language)}<button class="theme-toggle" id="theme-toggle" type="button" aria-label="{tr("Switch to light mode")}" data-light="{tr("Light mode")}" data-dark="{tr("Dark mode")}" data-switch-light="{tr("Switch to light mode")}" data-switch-dark="{tr("Switch to dark mode")}" hidden><span data-theme-icon aria-hidden="true">☀</span><span data-theme-label>{tr("Light mode")}</span></button></nav></header>
<div class="{layout}"><main id="main-content" tabindex="-1">{item.content}</main>{toc}</div><footer>{legal_footer(doc, nav)}{footer}</footer>
<script>{THEME_TOGGLE}</script><script id="site-search-data" type="application/json">{search_data(entries, page.path)}</script><script id="site-search-runtime">{SEARCH_JS}</script><script id="code-copy-runtime">{COPY_JS}</script></body></html>"""


def render_site(doc: Document, namespace: Mapping) -> list[tuple[str, str]]:
    """Render each page once, then add a shared cross-page search index."""
    rendered = [render_content(doc, page, namespace) for page in doc.pages]
    entries = [entry for item in rendered for entry in search_entries(item.page.path, item.page.title, item.content)]
    return [(item.page.path.strip("/"), render_page(doc, item, entries)) for item in rendered]


def render(doc: Document, page: Page, namespace: Mapping) -> str:
    """Render a page with the full document search index."""
    return dict(render_site(doc, namespace))[page.path.strip("/")]
