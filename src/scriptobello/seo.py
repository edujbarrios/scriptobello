"""Optional publication metadata and a portable XML sitemap."""
from html import escape
from .data import data_files
import ipaddress
import re
from urllib.parse import urlsplit, urlunsplit
from xml.etree import ElementTree


def normalize_base_url(value: str) -> str:
    """Require an absolute HTTP(S) deployment URL with a simple path prefix."""
    if any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value) or "\\" in value:
        raise ValueError("Base URL must not contain whitespace or backslashes")
    try:
        parts = urlsplit(value)
        port = parts.port
    except ValueError as exc:
        raise ValueError("Invalid base URL") from exc
    if (parts.scheme not in {"https", "http"} or not parts.hostname or parts.username is not None
            or parts.password is not None or parts.query or parts.fragment or "?" in value or "#" in value
            or not re.fullmatch(r"[a-zA-Z0-9.:-]+", parts.hostname)
            or port == 0):
        raise ValueError("Base URL must be an absolute HTTP(S) address without credentials, query or fragment")
    try:
        ipaddress.ip_address(parts.hostname)
    except ValueError:
        if not all(re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", label)
                   for label in parts.hostname.rstrip(".").split(".")):
            raise ValueError("Invalid base URL host")
    if parts.netloc.endswith(":"):
        raise ValueError("Invalid base URL port")
    prefix = parts.path.strip("/")
    segments = prefix.split("/") if prefix else []
    if ("//" in parts.path or any(part in {".", ".."} or
                                  not re.fullmatch(r"[a-zA-Z0-9._~-]+", part) for part in segments)):
        raise ValueError("Base URL path must use ordinary URL path segments")
    return urlunsplit((parts.scheme, parts.netloc.lower(), "/" + prefix + "/" if prefix else "/", "", ""))


def canonical_url(base_url: str, route: str) -> str:
    return base_url + route.lstrip("/")


def normalize_social_image(value: str) -> str:
    """Validate an explicit absolute social preview image without fetching it."""
    if any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value) or "\\" in value:
        raise ValueError("@seo-image requires an absolute HTTP(S) URL without whitespace")
    try:
        parts = urlsplit(value)
        # Reuse the host/port validation from canonical addresses.
        normalize_base_url(urlunsplit((parts.scheme, parts.netloc, "/", "", "")))
    except ValueError as exc:
        raise ValueError("@seo-image requires an absolute HTTP(S) URL without credentials") from exc
    return value


def page_title(document, page) -> str:
    """Return the browser title, separate from visible navigation labels."""
    return page.browser_title or f"{page.title} · {document.title}"


def page_robots(document, page) -> str:
    """A page can opt out of indexing, never override a site-wide opt-out."""
    return "noindex" if document.robots == "noindex" or page.robots == "noindex" else "index"


def metadata(document, page) -> str:
    """Build escaped page-specific metadata without remote requests."""
    seo = {**document.seo, **page.seo}
    title = seo.get("seo-title", page_title(document, page))
    description = seo.get("seo-description", page.description or document.description)
    result = []
    if description:
        result.append(f'<meta name="description" content="{escape(description, quote=True)}">')
    if page_robots(document, page) == "noindex":
        result.append('<meta name="robots" content="noindex, nofollow">')
    if document.base_url:
        url = escape(canonical_url(document.base_url, page.path), quote=True)
        result.append(f'<link rel="canonical" href="{url}">')
    if document.base_url or seo:
        result.extend(('<meta property="og:type" content="website">',
                       f'<meta property="og:title" content="{escape(title, quote=True)}">'))
        if document.base_url:
            result.append(f'<meta property="og:url" content="{url}">')
        if description:
            result.append(f'<meta property="og:description" content="{escape(description, quote=True)}">')
        if "seo-image" in seo:
            image = escape(seo["seo-image"], quote=True)
            result.append(f'<meta property="og:image" content="{image}">')
    return "".join(result)


def publication_paths(document) -> set[str]:
    """Paths known to be exported alongside the pages."""
    paths = {"sitemap.xml"} if document.base_url and any(page_robots(document, page) == "index" for page in document.pages) else set()
    if document.download_source:
        paths.add(document.download_source)
    paths.update(document.data_exports)
    return paths


def publication_files(document, namespace=None) -> dict[str, str | bytes]:
    """Export the optional sitemap and explicitly opted-in document source."""
    files = data_files(document, namespace or {})
    if "sitemap.xml" in publication_paths(document):
        root = ElementTree.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        for page in document.pages:
            if page_robots(document, page) == "noindex":
                continue
            item = ElementTree.SubElement(root, "url")
            ElementTree.SubElement(item, "loc").text = canonical_url(document.base_url, page.path)
            if page.updated:
                ElementTree.SubElement(item, "lastmod").text = page.updated
        ElementTree.indent(root, space="  ")
        files["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n' +
                                ElementTree.tostring(root, encoding="unicode") + "\n")
    if document.download_source:
        if not document.source or not document.source.is_file():
            raise ValueError("Source download requires an existing document file")
        # Preserve its original bytes, including any Python encoding declaration.
        files[document.download_source] = document.source.read_bytes()
    return files
