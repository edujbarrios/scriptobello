"""Parse native Python comments or direct ScriptoBello documents."""
import ast
import io
from dataclasses import dataclass, field
from difflib import get_close_matches
from pathlib import Path
import re
import tokenize

from .fences import fence_length
from .document_meta import crumb_parts, date_parts, iso_date, validate_crumbs
from .seo import normalize_base_url, normalize_social_image
from .theme import DEFAULT_COLOR, normalize_hex
from .i18n import translate
from .navigation import heading_id_parts, safe_url, validate_anchor
from .references import footnote_parts
from .checklist import check_parts
from .metrics import goal_parts, metric_change_parts
from .tables import table_parts


@dataclass
class Block:
    kind: str
    value: str
    line: int
    children: list['Block'] = field(default_factory=list)
    code: str | None = None


@dataclass
class Page:
    title: str
    path: str
    blocks: list[Block] = field(default_factory=list)
    navigation: bool = True
    description: str = ""
    nav_group: str = ""
    nav_label: str | None = None
    toc_open: bool | None = None
    toc: bool = True
    width: str = "normal"
    searchable: bool = True
    hero_style: str = "panel"
    hero_size: str | None = None
    hero_align: str | None = None
    hero_kicker: str | None = None
    hero_image: tuple[str, str] | None = None
    hero_command: str | None = None
    hero_actions: list[str] = field(default_factory=list)
    heading_links: bool = False
    updated: str | None = None
    explicit_ids: set[str] = field(default_factory=set)
    footnotes: dict[str, tuple[str, int]] = field(default_factory=dict)
    toc_depth: int = 4
    text_align: str | None = None
    section_style: str = "line"
    density: str = "comfortable"
    browser_title: str | None = None
    robots: str | None = None
    seo: dict[str, str] = field(default_factory=dict)


@dataclass
class Document:
    title: str
    pages: list[Page]
    color: str = DEFAULT_COLOR
    source: Path | None = None
    description: str = ""
    language: str = "en"
    footer: str | None = None
    legal: dict[str, str] = field(default_factory=dict)
    footer_links: list[tuple[str, str]] = field(default_factory=list)
    base_url: str | None = None
    robots: str = "index"
    download_source: str | None = None
    logo: str | None = None
    runtime: str = "interactive"
    theme: str = "dark"
    navigation_style: str = "top"
    pagination: bool = False
    data_exports: dict[str, tuple[str, int]] = field(default_factory=dict)
    seo: dict[str, str] = field(default_factory=dict)
    text_align: str = "start"
    back_to_top: bool = False


_LEGAL = {"copyright", "rights", "license", "terms", "privacy", "cookies", "legal", "contact"}
_SEO = {"seo-title", "seo-description", "seo-image"}
_PAGE_SEO = {"page-" + name for name in _SEO}
_HERO_SETTINGS = {"hero-size", "hero-command", "hero-align", "hero-kicker", "hero-image", "hero-action"}
# Direct-only shortcuts share the inert @code path. @python remains executable.
_CODE_SHORTCUTS = {"semauri", "suri", "typescript", "ts", "tsx", "javascript", "js", "jsx", "css", "html"}
_DIRECTIVES = _CODE_SHORTCUTS | _LEGAL | _SEO | _PAGE_SEO | _HERO_SETTINGS | {"nav-label", "toc-state", "details-open", "comparison", "compare", "glossary", "highlights", "highlight", "section-index", "banner", "link-list", "link-item", "page-density", "title", "site", "color", "page", "button", "table", "data-table", "autodoc", "autodoc-package", "hero", "section", "callout", "plot", "image", "columns", "card", "gallery", "details", "metric", "metric-goal", "metric-change", "end", "description", "language", "footer", "copyright", "footer-link", "include", "base-url", "page-description", "page-browser-title", "page-robots", "robots", "download-source", "logo", "tabs", "tab", "progress", "code-file", "steps", "step", "runtime", "theme", "exec", "code", "result", "markdown", "lead", "badge", "admonition", "quote", "definition", "chart", "chart-series", "file-tree", "endpoint", "shortcut", "grid", "link-card", "profile", "timeline", "event", "faq", "question", "accordion", "panel", "split", "pane", "properties", "property", "diff", "width", "navigation", "actions", "nav-group", "pagination", "toc", "search", "download-data", "hero-style", "section-style", "heading", "subsection", "heading-links", "updated", "published", "reviewed", "page-updated", "breadcrumbs", "crumb", "footnote", "anchor", "heading-id", "toc-depth", "checklist", "check", "text-align", "page-text-align", "back-to-top"}
_DIRECTIVE = re.compile(r"^@([a-zA-Z][\w-]*)(?:\s*:\s*|\s+|$)(.*)$")


def _route(value: str) -> str:
    value = value.strip().strip("/")
    if value and not all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", x)
                         for x in value.split("/")):
        raise ValueError(f"Invalid page route: {value!r}")
    if any(re.fullmatch(r"(?i:con|prn|aux|nul|com[1-9]|lpt[1-9])", part) for part in value.split("/")):
        raise ValueError(f"Invalid page route: {value!r} contains a reserved Windows path name")
    return "/" + value + "/" if value else "/"


def _parse_lines(path: Path, lines: list[tuple[int, str]], cells=None) -> Document:
    title = path.stem.replace("_", " ").title()
    color = DEFAULT_COLOR
    description = ""
    language = "en"
    footer = None
    legal = {}
    footer_links = []
    base_url = None
    robots = "index"
    download_source = None
    logo = None
    runtime = "interactive"
    theme = "dark"
    navigation_style = "top"
    pagination = False
    text_align = "start"
    back_to_top = False
    data_exports = {}
    seo = {}
    export_names = set()
    stack: list[Block] = []
    pages: list[Page] = []
    current = implicit_home = Page("Home", "/")
    explicit_page = False
    pending: list[str] = []
    start_line = 0
    fenced = 0
    fence_start = 0
    cell_names = set()

    def add(block):
        (stack[-1].children if stack else current.blocks).append(block)

    def flush():
        if pending:
            value = "\n".join(pending).strip("\n")
            if value.strip():
                add(Block("markdown", value, start_line))
            pending.clear()

    i = 0
    while i < len(lines):
        line, text = lines[i]
        i += 1
        next_fence = fence_length(text, fenced)
        if next_fence != fenced:
            if next_fence:
                fence_start = line
            fenced = next_fence
        elif not fenced and text.startswith("@"):
            flush()
            match = _DIRECTIVE.fullmatch(text)
            if not match:
                raise ValueError(f"{path}:{line}: invalid directive {text!r}")
            name, value = match[1], match[2].strip()
            if name in {"hero", "section", "subsection"} and not value:
                if i < len(lines) and lines[i][1].strip() and not lines[i][1].startswith("@"):
                    value = lines[i][1].strip()
                    i += 1
            if name in _CODE_SHORTCUTS:
                raise ValueError(f"{path}:{line}: @{name} requires direct mode. Use a Markdown fence in native Python")
            if name not in _DIRECTIVES:
                matches = get_close_matches(name, sorted(_DIRECTIVES | {"python"}), n=1, cutoff=.7)
                suggestion = f"; did you mean @{matches[0]}?" if matches else ""
                raise ValueError(f"{path}:{line}: invalid directive @{name}{suggestion}")
            if (not value and name not in {"end", "card", "actions", "grid", "timeline", "faq", "split", "pane", "properties", "breadcrumbs"}):
                raise ValueError(f"{path}:{line}: invalid directive {text!r}")
            try:
                if name == "end":
                    if value or not stack:
                        raise ValueError("Unexpected @end")
                    closed = stack.pop()
                    if closed.kind == "actions" and (not closed.children or any(child.kind not in {"button", "download-data"} for child in closed.children)):
                        raise ValueError("@actions must contain only @button or @download-data directives")
                    group_children = {"tabs": "tab", "steps": "step", "timeline": "event", "faq": "question", "accordion": "panel", "split": "pane", "properties": "property", "checklist": "check", "link-list": "link-item", "highlights": "highlight", "comparison": "compare", "glossary": "definition"}
                    if closed.kind in group_children:
                        child_kind = group_children[closed.kind]
                        if not closed.children or any(child.kind != child_kind for child in closed.children):
                            raise ValueError(f"@{closed.kind} must contain only @{child_kind} blocks")
                    if closed.kind == "accordion" and sum(
                            child.value.partition("|")[2].strip() == "open"
                            for child in closed.children) > 1:
                        raise ValueError("@accordion allows at most one initially open panel")
                    if closed.kind == "panel" and not closed.children:
                        raise ValueError("@panel must contain content")
                    if closed.kind == "breadcrumbs":
                        validate_crumbs(closed.children)
                    if closed.kind == "split" and len(closed.children) != 2:
                        raise ValueError("@split requires exactly two @pane blocks")
                    if closed.kind == "pane" and not closed.children:
                        raise ValueError("@pane must contain content")
                    if closed.kind == "question" and not closed.children:
                        raise ValueError("@question must contain an answer")
                    if closed.kind == "banner" and not closed.children:
                        raise ValueError("@banner must contain content")
                    if closed.kind == "grid" and not closed.children:
                        raise ValueError("@grid must contain at least one component")
                elif name == "code":
                    if cells is None or line not in cells:
                        raise ValueError("@code is available in direct document mode; native Python can use fenced code")
                    snippet_language, _, _ = value.partition("|")
                    if not re.fullmatch(r"[a-zA-Z0-9_+-]+", snippet_language.strip()):
                        raise ValueError("@code expects a language, optionally followed by | Filename")
                    add(Block("code", value, line, code=cells[line]))
                elif name == "exec":
                    if cells is None or line not in cells:
                        raise ValueError("@exec is available in direct document mode; native Python can use @result")
                    label = value.partition("|")[0].strip()
                    if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]*", label) or label in cell_names:
                        raise ValueError("@exec requires a unique cell ID, optionally followed by | Title")
                    cell_names.add(label)
                    add(Block("exec", value, line, code=cells[line]))
                elif name == "breadcrumbs":
                    if value or stack or any(block.kind == "breadcrumbs" for block in current.blocks):
                        raise ValueError("@breadcrumbs must be an unlabelled top-level block, once per page")
                    block = Block(name, value, line)
                    add(block)
                    stack.append(block)
                elif name == "crumb":
                    if not stack or stack[-1].kind != "breadcrumbs":
                        raise ValueError("@crumb must be a direct child of @breadcrumbs")
                    crumb_parts(value)
                    add(Block(name, value, line))
                elif name == "footnote":
                    if stack:
                        raise ValueError("@footnote must be a top-level page definition")
                    key, body = footnote_parts(value)
                    if key in current.footnotes:
                        raise ValueError(f"Duplicate footnote {key!r}")
                    current.footnotes[key] = (body, line)
                    add(Block(name, value, line))
                elif name in {"anchor", "heading-id"}:
                    anchor = validate_anchor(value) if name == "anchor" else heading_id_parts(value)[1]
                    if anchor in current.explicit_ids:
                        raise ValueError(f"Duplicate explicit anchor {anchor!r}")
                    current.explicit_ids.add(anchor)
                    add(Block(name, value, line))
                elif name in {"updated", "published", "reviewed"}:
                    date_parts(value)
                    add(Block(name, value, line))
                elif name == "check":
                    if not stack or stack[-1].kind != "checklist":
                        raise ValueError("@check must be a direct child of @checklist")
                    check_parts(value)
                    add(Block(name, value, line))
                elif name == "compare":
                    if not stack or stack[-1].kind != "comparison":
                        raise ValueError("@compare must be a direct child of @comparison")
                    parts = [part.strip() for part in value.split("|")]
                    expected = len(stack[-1].value.split("|")) - 1
                    if len(parts) != expected or not all(parts):
                        raise ValueError(f"@compare expects {expected} nonempty cells")
                    add(Block(name, value, line))
                elif name == "definition":
                    term, sep, detail = value.partition("|")
                    if not sep or not term.strip() or not detail.strip():
                        raise ValueError("Definition syntax: @definition Term | Definition")
                    add(Block(name, value, line))
                elif name in {"table", "data-table"}:
                    table_parts(value, name)
                    add(Block(name, value, line))
                elif name == "metric-goal":
                    goal_parts(value)
                    add(Block(name, value, line))
                elif name == "metric-change":
                    metric_change_parts(value)
                    add(Block(name, value, line))
                elif name == "highlight":
                    if not stack or stack[-1].kind != "highlights":
                        raise ValueError("@highlight must be a direct child of @highlights")
                    label, _, detail = value.partition("|")
                    if not label.strip() or not detail.strip():
                        raise ValueError("@highlight expects Label | Description")
                    add(Block(name, value, line))
                elif name == "link-item":
                    if not stack or stack[-1].kind != "link-list":
                        raise ValueError("@link-item must be a direct child of @link-list")
                    parts = [part.strip() for part in value.split("|", 2)]
                    if len(parts) < 2 or not all(parts[:2]):
                        raise ValueError("@link-item expects Label | URL | Optional description")
                    safe_url(parts[1])
                    add(Block(name, value, line))
                elif name == "property":
                    if not stack or stack[-1].kind != "properties":
                        raise ValueError("@property must be a direct child of @properties")
                    term, sep, detail = value.partition("|")
                    if not sep or not term.strip() or not detail.strip():
                        raise ValueError("Property syntax: @property Name | Value")
                    add(Block(name, value, line))
                elif name in {"columns", "gallery", "card", "details", "details-open", "tabs", "tab", "steps", "step", "admonition", "actions", "endpoint", "grid", "profile", "timeline", "event", "faq", "question", "accordion", "panel", "split", "pane", "properties", "checklist", "banner", "link-list", "highlights", "comparison", "glossary"}:
                    child_parents = {"tab": "tabs", "step": "steps", "event": "timeline", "question": "faq", "panel": "accordion", "pane": "split"}
                    if name in child_parents and (not stack or stack[-1].kind != child_parents[name]):
                        raise ValueError(f"@{name} must be a direct child of its parent layout")
                    if len(stack) >= 8:
                        raise ValueError("Layout nesting is limited to eight levels")
                    if name == "comparison":
                        parts = [part.strip() for part in value.split("|")]
                        if not 4 <= len(parts) <= 7 or not all(parts):
                            raise ValueError("@comparison expects Title | Row heading | Two to five options")
                    if name == "panel":
                        panel_title, sep, option = value.partition("|")
                        if not panel_title.strip() or (sep and option.strip() != "open"):
                            raise ValueError("@panel expects Title | open (optional)")
                    if name == "banner":
                        banner_title, sep, variant = value.partition("|")
                        if not banner_title.strip() or (sep and variant.strip() not in {"neutral", "accent"}):
                            raise ValueError("@banner expects Title | neutral or accent (optional)")
                    if name == "split" and value not in {"", "equal", "left", "right"}:
                        raise ValueError("@split expects equal, left or right")
                    if name == "grid" and value not in {"", "compact", "balanced", "spacious"}:
                        raise ValueError("@grid expects compact, balanced or spacious")
                    if name in {"columns", "gallery"} and value not in {"2", "3", "4"}:
                        raise ValueError(f"@{name} expects 2, 3 or 4")
                    block = Block(name, value, line)
                    add(block)
                    stack.append(block)
                elif name in ({"title", "site", "color", "page", "description", "language", "footer", "footer-link", "base-url", "page-description", "page-browser-title", "page-robots", "robots", "download-source", "logo", "runtime", "theme", "navigation", "nav-group", "nav-label", "toc-state", "pagination", "toc", "search", "width", "hero-style", "section-style", "page-density", "heading-links", "page-updated", "toc-depth", "text-align", "page-text-align", "back-to-top"} | _LEGAL | _SEO | _PAGE_SEO | _HERO_SETTINGS) and stack:
                    raise ValueError(f"@{name} is not allowed inside a layout block")
                elif name in {"title", "site"}:
                    title = value
                elif name == "color":
                    color = normalize_hex(value)
                elif name == "runtime":
                    if value not in {"interactive", "static"}:
                        raise ValueError("@runtime expects interactive or static")
                    runtime = value
                elif name == "navigation":
                    if value not in {"top", "sidebar"}:
                        raise ValueError("@navigation expects top or sidebar")
                    navigation_style = value
                elif name in {"pagination", "toc", "search", "heading-links"}:
                    if value not in {"on", "off"}:
                        raise ValueError(f"@{name} expects on or off")
                    if name == "pagination":
                        pagination = value == "on"
                    elif name == "toc":
                        current.toc = value == "on"
                    elif name == "heading-links":
                        current.heading_links = value == "on"
                    else:
                        current.searchable = value == "on"
                elif name in {"text-align", "page-text-align"}:
                    if value not in {"start", "justify"}:
                        raise ValueError(f"@{name} expects start or justify")
                    if name == "text-align":
                        text_align = value
                    else:
                        current.text_align = value
                elif name == "back-to-top":
                    if value not in {"on", "off"}:
                        raise ValueError("@back-to-top expects on or off")
                    back_to_top = value == "on"
                elif name == "toc-state":
                    if value not in {"open", "closed"} or current.toc_open is not None:
                        raise ValueError("@toc-state expects open or closed, once per page")
                    current.toc_open = value == "open"
                elif name == "toc-depth":
                    if value not in {"2", "3", "4"}:
                        raise ValueError("@toc-depth expects 2, 3 or 4")
                    current.toc_depth = int(value)
                elif name == "page-updated":
                    if current.updated is not None:
                        raise ValueError("Duplicate @page-updated")
                    current.updated = iso_date(value).isoformat()
                elif name == "hero-style":
                    if value not in {"panel", "minimal", "banner", "spotlight"}:
                        raise ValueError("@hero-style expects panel, minimal, banner or spotlight")
                    current.hero_style = value
                elif name == "hero-size":
                    if value not in {"standard", "compact"} or current.hero_size is not None:
                        raise ValueError("@hero-size expects standard or compact, once per page")
                    current.hero_size = value
                elif name == "hero-align":
                    if value not in {"start", "center"} or current.hero_align is not None:
                        raise ValueError("@hero-align expects start or center, once per page")
                    current.hero_align = value
                elif name == "hero-kicker":
                    if current.hero_kicker is not None:
                        raise ValueError("Duplicate @hero-kicker")
                    current.hero_kicker = value
                elif name == "hero-image":
                    parts = [part.strip() for part in value.split("|")]
                    if len(parts) != 2 or not all(parts) or current.hero_image is not None:
                        raise ValueError("@hero-image expects path-or-url | Alternative text, once per page")
                    current.hero_image = tuple(parts)
                elif name == "hero-command":
                    if current.hero_command is not None:
                        raise ValueError("Duplicate @hero-command")
                    current.hero_command = value
                elif name == "hero-action":
                    parts = [part.strip() for part in value.split("|")]
                    if len(parts) not in {2, 3} or not all(parts) or (len(parts) == 3 and parts[2] not in {"primary", "secondary", "ghost"}):
                        raise ValueError("@hero-action expects Label | URL | primary, secondary or ghost (optional)")
                    safe_url(parts[1])
                    if len(current.hero_actions) >= 4:
                        raise ValueError("At most four @hero-action directives are allowed per page")
                    current.hero_actions.append(value)
                elif name == "page-density":
                    if value not in {"comfortable", "compact"}:
                        raise ValueError("@page-density expects comfortable or compact")
                    current.density = value
                elif name == "section-style":
                    if value not in {"line", "plain", "accent"}:
                        raise ValueError("@section-style expects line, plain or accent")
                    current.section_style = value
                elif name in {"heading", "subsection"}:
                    details = value
                    if name == "heading":
                        level, sep, details = value.partition("|")
                        if not sep or level.strip() not in {"2", "3", "4"}:
                            raise ValueError("@heading expects 2, 3 or 4 | Title | Optional description")
                    if not details.partition("|")[0].strip():
                        raise ValueError(f"@{name} requires a title")
                    add(Block(name, value, line))
                elif name == "section-index":
                    if stack or any(block.kind == name for block in current.blocks):
                        raise ValueError("@section-index must appear once at most, at page level")
                    if value not in {"inline", "list"}:
                        raise ValueError("@section-index expects inline or list")
                    add(Block(name, value, line))
                elif name == "width":
                    if value not in {"normal", "wide", "reading"}:
                        raise ValueError("@width expects normal, wide or reading")
                    current.width = value
                elif name == "nav-label":
                    if current.nav_label is not None:
                        raise ValueError("Duplicate @nav-label")
                    current.nav_label = value
                elif name == "nav-group":
                    current.nav_group = value
                elif name == "download-data":
                    parts = [part.strip() for part in value.split("|", 2)]
                    if len(parts) != 3 or not all(parts):
                        raise ValueError("Download syntax: @download-data filename.csv|json | variable | Label")
                    filename, variable, _ = parts
                    stem = filename.rsplit(".", 1)[0]
                    if (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*\.(csv|json)", filename)
                            or re.fullmatch(r"(?i:con|prn|aux|nul|com[1-9]|lpt[1-9])", stem)
                            or len(filename) > 120):
                        raise ValueError("@download-data expects a simple, portable .csv or .json filename")
                    if not variable.isidentifier():
                        raise ValueError("@download-data expects a Python variable name")
                    if filename.casefold() in export_names:
                        raise ValueError(f"Duplicate data export filename: {filename}")
                    export_names.add(filename.casefold())
                    data_exports[filename] = (variable, line)
                    add(Block("download-data", value, line))
                elif name == "theme":
                    if value not in {"dark", "light"}:
                        raise ValueError("@theme expects dark or light")
                    theme = value
                elif name == "description":
                    description = value
                elif name == "page-description":
                    current.description = value
                elif name == "page-browser-title":
                    if current.browser_title is not None:
                        raise ValueError("Duplicate @page-browser-title")
                    current.browser_title = value
                elif name == "page-robots":
                    if current.robots is not None or value not in {"index", "noindex"}:
                        raise ValueError("@page-robots expects index or noindex, once per page")
                    current.robots = value
                elif name == "download-source":
                    if (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*\.py", value)
                            or re.fullmatch(r"(?i:con|prn|aux|nul|com[1-9]|lpt[1-9])", value[:-3])):
                        raise ValueError("@download-source expects a simple, portable .py filename")
                    if download_source is not None:
                        raise ValueError("Duplicate @download-source")
                    download_source = value
                elif name == "logo":
                    if logo is not None:
                        raise ValueError("Duplicate @logo")
                    logo = value
                elif name == "base-url":
                    base_url = normalize_base_url(value)
                elif name == "robots":
                    if value not in {"index", "noindex"}:
                        raise ValueError("@robots expects index or noindex")
                    robots = value
                elif name == "language":
                    if not re.fullmatch(r"[a-zA-Z]{2,3}(?:-[a-zA-Z0-9]{2,8})*", value):
                        raise ValueError("Invalid language tag; use en, es or en-US")
                    language = value
                elif name == "footer":
                    footer = value
                elif name in _SEO:
                    if name in seo:
                        raise ValueError(f"Duplicate @{name}")
                    seo[name] = normalize_social_image(value) if name == "seo-image" else value
                elif name in _PAGE_SEO:
                    key = name.removeprefix("page-")
                    if key in current.seo:
                        raise ValueError(f"Duplicate @{name}")
                    current.seo[key] = normalize_social_image(value) if key == "seo-image" else value
                elif name in _LEGAL:
                    if name in legal:
                        raise ValueError(f"Duplicate @{name}")
                    if name == "copyright":
                        year, sep, owner = value.partition("|")
                        if not sep or not year.strip() or not owner.strip():
                            raise ValueError("Copyright syntax: @copyright Year | Owner")
                    elif name in {"terms", "privacy", "cookies", "legal", "contact"}:
                        if name == "contact" and "@" in value and ":" not in value and "/" not in value:
                            value = "mailto:" + value
                        value = safe_url(value)
                    legal[name] = value
                elif name == "footer-link":
                    label, sep, url = value.partition("|")
                    if not sep or not label.strip() or not url.strip():
                        raise ValueError("Footer link syntax: @footer-link Label | URL")
                    footer_links.append((label.strip(), safe_url(url)))
                elif name == "page":
                    parts = [part.strip() for part in value.split("|")]
                    if len(parts) > 3 or (len(parts) == 3 and parts[2] != "hidden"):
                        raise ValueError("Page syntax: @page Label | Route | hidden (optional)")
                    label = parts[0]
                    route = parts[1] if len(parts) > 1 else ""
                    navigation = len(parts) < 3
                    if not label:
                        raise ValueError("Missing page title")
                    if (current.description or current.nav_group or current.nav_label or current.toc_open is not None or not current.toc or not current.searchable or current.width != "normal" or current.hero_style != "panel" or current.hero_size or current.hero_align is not None or current.hero_kicker or current.hero_image or current.hero_command or current.hero_actions or current.heading_links or current.updated is not None or current.toc_depth != 4 or current.text_align is not None or current.section_style != "line" or current.density != "comfortable" or current.seo or current.browser_title is not None or current.robots is not None) and not current.blocks and not explicit_page:
                        raise ValueError("Place page settings after their @page directive")
                    if current.blocks or explicit_page:
                        pages.append(current)
                    default = "/" if not pages else re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
                    current = Page(label, _route(route or default), navigation=navigation)
                    explicit_page = True
                else:
                    add(Block("generated-markdown" if name == "markdown" else name, value, line))
            except ValueError as exc:
                raise ValueError(f"{path}:{line}: {exc}") from exc
            continue
        if not pending:
            start_line = line
        pending.append(text)

    flush()
    if fenced:
        raise ValueError(f"{path}:{fence_start}: unclosed fenced code block")
    if stack:
        raise ValueError(f"{path}:{stack[-1].line}: unclosed @{stack[-1].kind} (expected @end)")
    pages.append(current)
    if len({page.path.casefold() for page in pages}) != len(pages):
        raise ValueError("Duplicate page route (routes must also be unique ignoring case)")
    for page in pages:
        if (page.hero_size or page.hero_align is not None or page.hero_kicker or page.hero_image or page.hero_command or page.hero_actions) and not any(block.kind == "hero" for block in page.blocks):
            raise ValueError(f"{path}: page {page.path} requires a top-level @hero for its hero settings")
    if pages[0] is implicit_home:
        implicit_home.title = translate(language, "Home")
    if pages[0].path != "/":
        raise ValueError("The first page must use the root route /")
    return Document(title, pages, color, path.resolve(), description, language, footer, legal, footer_links, base_url, robots, download_source, logo, runtime, theme, navigation_style, pagination, data_exports, seo, text_align, back_to_top)


def parse(path: Path) -> Document:
    """Parse only top-level comments in a valid Python source file."""
    lines = []
    with tokenize.open(path) as source:
        text = source.read()
    # Validate forced native format before tokenizing, so incomplete Python
    # yields a useful SyntaxError rather than an uncaught TokenError.
    ast.parse(text, filename=str(path))
    with io.StringIO(text) as source:
        last_line = 0
        for token in tokenize.generate_tokens(source.readline):
            if token.type != tokenize.COMMENT or token.start[1] != 0:
                continue
            line = token.start[0]
            text = token.string[1:].removeprefix(" ")
            if (line == 1 and text.startswith("!")) or (
                line <= 2 and re.match(r".*coding[:=]\s*[-\w.]+", text)
            ):
                continue
            if line > last_line + 1 and lines:
                lines.append((last_line + 1, ""))
            last_line = line
            lines.append((line, text))
    return _parse_lines(path, lines)


def parse_dsl(path: Path) -> tuple[Document, str]:
    """Extract prose and Python, keeping original code line numbers."""
    with tokenize.open(path) as source:
        raw_lines = source.read().splitlines()
    document_lines: list[tuple[int, str]] = []
    code = [""] * len(raw_lines)
    python_start = None
    cell_lines = []
    cells = {}
    cell_start = None
    cell_kind = None
    fenced = 0
    leading = True
    for line, text in enumerate(raw_lines, 1):
        if cell_start is not None:
            if text.rstrip() == "@end":
                body = "\n".join(cell_lines)
                if not body.strip():
                    raise ValueError(f"{path}:{cell_start}: empty @{cell_kind} block")
                if cell_kind == "exec":
                    # Validate each complete top-level cell before any trusted code runs.
                    compile("\n" * cell_start + body + "\n", str(path), "exec")
                    code[cell_start - 1] = f"__scriptobello_run_cell__({cell_start})"
                cells[cell_start] = body
                cell_start = None
                cell_lines.clear()
            else:
                cell_lines.append(text)
            continue
        if python_start is not None:
            if text.rstrip() == "@end":
                python_start = None
            else:
                code[line - 1] = text
            continue
        fenced = fence_length(text, fenced)
        if not fenced and (match := _DIRECTIVE.fullmatch(text)) and match[1] in ({"exec", "code"} | _CODE_SHORTCUTS):
            cell_start = line
            cell_kind = match[1]
            leading = False
            if cell_kind in _CODE_SHORTCUTS:
                filename = match[2].strip().removeprefix("|").strip()
                text = f"@code {cell_kind}" + (f" | {filename}" if filename else "")
            document_lines.append((line, text))
            continue
        if not fenced and text.rstrip() == "@python":
            python_start = line
            leading = False
            document_lines.append((line, ""))
            continue
        if leading and not text.strip():
            continue
        if leading and re.match(r"^(?:import\s+|from\s+)", text):
            try:
                tree = ast.parse(text)
            except SyntaxError:
                tree = None
            if tree and all(isinstance(node, (ast.Import, ast.ImportFrom)) for node in tree.body):
                code[line - 1] = text
                continue
        leading = False
        document_lines.append((line, text))
    if python_start is not None:
        raise ValueError(f"{path}:{python_start}: unclosed @python block (expected @end)")
    if cell_start is not None:
        raise ValueError(f"{path}:{cell_start}: unclosed @{cell_kind} block (expected @end)")
    return _parse_lines(path, document_lines, cells), "\n".join(code) + "\n"


def detect_format(path: Path, source_format: str = "auto") -> str:
    """Distinguish native Python and direct macros, both authored as .py."""
    if source_format != "auto":
        if source_format not in {"python", "dsl"}:
            raise ValueError(f"Invalid source format: {source_format!r}")
        return source_format
    if path.suffix.lower() == ".sbd":
        return "dsl"  # Legacy explicit direct-document extension.
    with tokenize.open(path) as source:
        text = source.read()
    try:
        ast.parse(text, filename=str(path))
    except SyntaxError:
        # Keep a real Python syntax error unless a direct directive is present.
        if any((match := _DIRECTIVE.fullmatch(line)) and
               match[1] in _DIRECTIVES | {"python"} for line in text.splitlines()):
            return "dsl"
        raise
    return "python"


def read_document(path: Path, source_format: str = "auto") -> tuple[Document, str | None]:
    if detect_format(path, source_format) == "dsl":
        return parse_dsl(path)
    return parse(path), None


def check_source(path: Path, source_format: str = "auto") -> Document:
    """Check document structure and compile Python without executing it."""
    from .includes import markdown_include
    from .markup import markdown
    from .media import logo_source
    from .snippets import code_file

    document, program = read_document(path, source_format)
    if program is None:
        with tokenize.open(path) as source:
            program = source.read()
    compile(program, str(path), "exec")
    if document.logo:
        logo_source(document.logo, document.source)

    def validate(block):
        if block.kind in {"include", "code-file"}:
            try:
                if block.kind == "include":
                    markdown(markdown_include(block.value, document.source))
                else:
                    code_file(block.value, document.source)
            except ValueError as exc:
                raise ValueError(f"{path}:{block.line}: {exc}") from exc
        for child in block.children:
            validate(child)

    for page in document.pages:
        for block in page.blocks:
            validate(block)
    return document
