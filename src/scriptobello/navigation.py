"""Portable links, stable section anchors and a compact static search index."""
from dataclasses import dataclass, field
from html import escape
from html.parser import HTMLParser
import posixpath
import re
import unicodedata
from urllib.parse import urlsplit, urlunsplit

from .i18n import translate
from .references import Footnotes


def page_url(current: str, target: str) -> str:
    """Relative links also work from a subdirectory or file:// export."""
    start = current.strip("/") or "."
    end = posixpath.join(target.strip("/"), "index.html")
    return posixpath.relpath(end, start=start)


def safe_url(url: str, *, current: str = "/", routes: set[str] | None = None, assets: set[str] | None = None) -> str:
    url = url.strip()
    if not url or any(ord(char) < 32 for char in url) or "\\" in url:
        raise ValueError("Invalid URL")
    parsed = urlsplit(url)
    if parsed.scheme not in {"", "http", "https", "mailto"} or url.startswith("//"):
        raise ValueError("Unsupported URL")
    if assets and not parsed.scheme and parsed.path.startswith("/") and parsed.path.lstrip("/") in assets:
        relative = posixpath.relpath(parsed.path.lstrip("/"), start=current.strip("/") or ".")
        return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
    if routes is not None and not parsed.scheme and parsed.path.startswith("/"):
        # Authors may link to a generated page by its directory URL or the
        # explicit HTML filename. Both must remain portable in static exports
        # opened from file:// or hosted below a path prefix.
        target = parsed.path.removesuffix("index.html") if parsed.path.endswith("/index.html") else parsed.path
        canonical = "/" + target.strip("/") + "/" if target.strip("/") else "/"
        if canonical in routes:
            relative = page_url(current, canonical)
            return urlunsplit(("", "", relative, parsed.query, parsed.fragment))
    return url


def slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"[^\w]+", "-", value.lower(), flags=re.UNICODE).strip("-_") or "section"


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain(html: str) -> str:
    parser = _Text()
    parser.feed(html)
    return " ".join(" ".join(parser.parts).split())


@dataclass
class Heading:
    anchor: str
    label: str
    level: int


# Runtime controls and landmarks must never collide with user heading IDs.
_RESERVED_IDS = {"main-content", "theme-toggle", "site-search", "site-search-input",
                 "site-search-results", "site-search-status", "site-search-list",
                 "site-search-data", "site-search-runtime", "code-copy-runtime",
                 "scriptobello-live-reload", "tabs-runtime", "toc-runtime"}



def validate_anchor(value: str) -> str:
    """Check a deliberately chosen, portable fragment ID."""
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", value):
        raise ValueError("Anchor must use 1–64 lowercase letters, digits, hyphens or underscores and start with a letter")
    if value in _RESERVED_IDS:
        raise ValueError(f"Anchor {value!r} is reserved for the site runtime")
    return value


def heading_id_parts(value: str) -> tuple[int, str, str, str]:
    parts = [part.strip() for part in value.split("|", 3)]
    if len(parts) < 3 or parts[0] not in {"2", "3", "4"} or not parts[2]:
        raise ValueError("@heading-id expects 2, 3 or 4 | Anchor | Title | Optional description")
    return int(parts[0]), validate_anchor(parts[1]), parts[2], parts[3] if len(parts) == 4 else ""


@dataclass
class Navigation:
    current: str
    routes: set[str]
    headings: list[Heading] = field(default_factory=list)
    used: set[str] = field(default_factory=lambda: set(_RESERVED_IDS))
    language: str = "en"
    assets: set[str] = field(default_factory=set)
    interactive: bool = True
    heading_links: bool = False
    explicit_ids: set[str] = field(default_factory=set)
    notes: Footnotes | None = None

    def __post_init__(self):
        # Reserve author-chosen fragments before automatically generating any IDs.
        self.explicit_ids = set(self.explicit_ids)
        for anchor in self.explicit_ids:
            validate_anchor(anchor)
            if anchor in self.used:
                raise ValueError(f"Duplicate anchor {anchor!r}")
        self.used.update(self.explicit_ids)

    def claim_anchor(self, anchor: str) -> str:
        """Consume an author-reserved ID, while leaving it unavailable for auto IDs."""
        if anchor not in self.explicit_ids:
            raise ValueError(f"Duplicate or undeclared anchor {anchor!r}")
        self.explicit_ids.remove(anchor)
        return anchor

    def tr(self, message: str) -> str:
        return translate(self.language, message)

    def heading(self, level: int, label: str, rendered: str | None = None, *, anchor: str | None = None) -> str:
        anchor = self.claim_anchor(anchor) if anchor is not None else self.unique_id(label)
        self.headings.append(Heading(anchor, label, level))
        body = escape(label) if rendered is None else rendered
        heading = f'<h{level} id="{escape(anchor, quote=True)}">{body}</h{level}>'
        if self.heading_links and 2 <= level <= 4:
            label = escape(self.tr("Link to section: {title}").format(title=label), quote=True)
            href = escape(anchor, quote=True)
            return (f'<div class="heading-line" data-level="{level}">{heading}'
                    f'<a class="heading-anchor" href="#{href}" aria-label="{label}"></a></div>')
        return heading

    def unique_id(self, prefix: str) -> str:
        """Reserve a stable HTML ID without creating a table of contents entry."""
        base = slug(prefix)
        value = base
        number = 2
        while value in self.used:
            value = f"{base}-{number}"
            number += 1
        self.used.add(value)
        return value

    def download_attribute(self, url: str) -> str:
        """Make opted-in source links actual downloads on static hosts."""
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            return ""
        path = posixpath.normpath(posixpath.join(self.current.strip("/"), parsed.path))
        if path in self.assets and path.endswith((".py", ".csv", ".json")):
            return ' download'
        return ""

    def url(self, url: str) -> str:
        return safe_url(url, current=self.current, routes=self.routes, assets=self.assets)

    def section_index(self, style: str) -> str:
        """Link to the resolved H2 anchors, including explicit and duplicate IDs."""
        links = "".join(
            f'<li><a href="#{escape(item.anchor, quote=True)}">{escape(item.label)}</a></li>'
            for item in self.headings if item.level == 2 and item.label.strip()
        )
        if not links:
            return ""
        label = escape(self.tr("Jump to section"), quote=True)
        return (f'<nav class="section-index" data-style="{escape(style, quote=True)}" aria-label="{label}">'
                f'<ul>{links}</ul></nav>')

    def toc(self, depth: int = 4, *, initially_open: bool = True) -> str:
        entries = [item for item in self.headings if 2 <= item.level <= depth]
        if not entries:
            return ""
        base = min(entry.level for entry in entries)
        items = "".join(f'<li class="toc-level-{entry.level - base}"><a href="#{escape(entry.anchor)}">'
                        f'{escape(entry.label)}</a></li>' for entry in entries)
        label = escape(self.tr("On this page"), quote=True)
        opened = " open" if initially_open else ""
        return (f'<aside class="toc" aria-label="{label}"><details class="toc-disclosure"{opened}>'
                f'<summary>{label}</summary><ul>{items}</ul></details></aside>')


class _Sections(HTMLParser):
    def __init__(self, path: str, title: str):
        super().__init__(convert_charrefs=True)
        self.path, self.title = path, title
        self.items = []
        self.anchor = ""
        self.label = title
        self.text = []
        self.heading_level = None
        self.heading_text = []
        self.heading_anchor = ""

    def finish_section(self):
        text = " ".join(" ".join(self.text).split())
        if self.anchor or text:
            self.items.append({"path": self.path, "anchor": self.anchor,
                               "title": self.title, "label": self.label,
                               "excerpt": text[:240], "terms": text[:1500]})
        self.text.clear()

    def handle_starttag(self, tag, attrs):
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            ids = dict(attrs)
            if ids.get("id"):
                self.finish_section()
                self.heading_level = tag
                self.heading_anchor = ids["id"]
                self.heading_text = []

    def handle_data(self, data):
        if self.heading_level:
            self.heading_text.append(data)
        else:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag == self.heading_level:
            self.anchor = self.heading_anchor
            self.label = " ".join(" ".join(self.heading_text).split())
            self.heading_level = None

    def finish(self):
        self.finish_section()
        # A page-level result always exists, including pages with only headings.
        if not self.items or self.items[0]["anchor"]:
            self.items.insert(0, {"path": self.path, "anchor": "", "title": self.title,
                                  "label": self.title, "excerpt": "", "terms": ""})
        return self.items


def search_entries(path: str, title: str, html: str) -> list[dict]:
    parser = _Sections(path, title)
    parser.feed(html)
    return parser.finish()


# Progressive reading-location tracking. Native fragment links remain usable
# when scripts are disabled, and no scrolling or history entries are imposed.
TOC_JS = """
(() => {
    const links = Array.from(document.querySelectorAll(".toc-disclosure a[href^='#']"));
    const headings = links.map(link => ({
        link, heading: document.getElementById(link.getAttribute("href").slice(1))
    })).filter(item => item.heading);
    if (!headings.length) return;
    let active = null;
    let pending = false;
    function update() {
        pending = false;
        const threshold = Math.min(120, window.innerHeight * .25);
        const visible = headings.filter(({heading}) => heading.getClientRects().length &&
            !heading.closest("[hidden], details:not([open])") && heading.getBoundingClientRect().height > 0);
        const root = document.scrollingElement;
        const atBottom = root.scrollHeight > root.clientHeight + 2 &&
            root.scrollTop + root.clientHeight >= root.scrollHeight - 2;
        let item = null;
        for (const candidate of visible) {
            const top = candidate.heading.getBoundingClientRect().top;
            if (top <= threshold || atBottom) item = candidate;
        }
        if (!item && visible.length && visible[0].heading.getBoundingClientRect().top < window.innerHeight)
            item = visible[0];
        if (item === active) return;
        if (active) active.link.removeAttribute("aria-current");
        if (item) item.link.setAttribute("aria-current", "location");
        active = item;
    }
    function schedule() {
        if (!pending) {
            pending = true;
            window.requestAnimationFrame(update);
        }
    }
    window.addEventListener("scroll", schedule, {passive: true});
    window.addEventListener("resize", schedule, {passive: true});
    window.addEventListener("hashchange", schedule);
    window.addEventListener("load", schedule);
    // Tabs and native disclosures can change which headings are visible.
    const main = document.getElementById("main-content");
    if (main) new MutationObserver(schedule).observe(main, {
        subtree: true, attributes: true, attributeFilter: ["hidden", "open"]
    });
    schedule();
})();
"""
