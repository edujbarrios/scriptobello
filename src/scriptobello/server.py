"""In-memory HTTP publishing through a standard Python WSGI application."""
from dataclasses import dataclass
from hashlib import sha256
from html import escape
from http import HTTPStatus
from pathlib import Path
import runpy
import sys
from types import MappingProxyType
from urllib.parse import quote
from wsgiref.simple_server import make_server

from .audit import audit_site
from .execution import execute_document
from .render import render_site
from .seo import page_robots, publication_files, publication_paths
from .source import check_source, read_document
from .theme import theme_css
from .i18n import translate


@dataclass(frozen=True)
class _Resource:
    body: bytes
    content_type: str
    filename: str | None = None

    @property
    def etag(self):
        return '"' + sha256(self.body).hexdigest() + '"'


def _bytes(value):
    return value.encode("utf-8") if isinstance(value, str) else value


def _execute(source, document, program):
    """Run trusted author code with the same import context as the CLI."""
    previous_argv = sys.argv
    previous_path = sys.path[:]
    try:
        sys.argv = [str(source)]
        sys.path.insert(0, str(source.parent))
        if program is None:
            return runpy.run_path(str(source), run_name="__scriptobello__")
        namespace = {"__name__": "__scriptobello__", "__file__": str(source), "__package__": None}
        execute_document(document, program, namespace, str(source))
        return namespace
    finally:
        sys.argv = previous_argv
        sys.path[:] = previous_path


def _snapshot(document, namespace, *, strict=True):
    assets = publication_files(document, namespace)
    pages = render_site(document, namespace or {}, validate_data=False)
    if strict:
        issues = audit_site(pages, assets=publication_paths(document))
        if issues:
            raise ValueError("Link validation failed:\n" + "\n".join(issues))

    return {
        "pages": pages, "assets": assets, "robots": document.robots,
        "noindex_pages": [page.path for page in document.pages if page_robots(document, page) == "noindex"],
        "title": document.title, "color": document.color, "theme": document.theme,
        "language": document.language, "runtime": document.runtime,
    }


def _error_page(status, snapshot, prefix):
    language = snapshot["language"]
    label = translate(language, "Page not found" if status == HTTPStatus.NOT_FOUND else "Method not allowed")
    message = translate(language, "This page does not exist. Return to the homepage." if status == HTTPStatus.NOT_FOUND
                        else "This site only supports reading pages.")
    home = translate(language, "Back to home")
    color = theme_css(snapshot["color"])
    title = escape(snapshot["title"])
    return _Resource(_bytes(f'''<!doctype html><html lang="{escape(language)}" data-theme="{escape(snapshot["theme"])}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'">
<title>{status.value} · {escape(label)} · {title}</title><style>{color}
*{{box-sizing:border-box}}body{{margin:0;min-height:100vh;display:grid;place-items:center;padding:1.5rem;background:var(--bg);color:var(--ink);font:1rem/1.6 system-ui,sans-serif}}main{{width:min(100%,36rem);padding:clamp(1.5rem,5vw,3rem);background:var(--surface);border:1px solid var(--line);border-radius:1.25rem}}.status{{margin:0;color:var(--accent);font-weight:700;font-size:clamp(3rem,12vw,5rem);line-height:1}}h1{{line-height:1.2;font-size:clamp(1.6rem,5vw,2.4rem);margin:.75rem 0}}p{{color:var(--muted)}}a{{display:inline-block;margin-top:.7rem;padding:.65rem 1rem;border-radius:.65rem;background:var(--accent);color:var(--on-accent);font-weight:650;text-decoration:none}}a:focus-visible{{outline:3px solid var(--ink);outline-offset:4px}}
</style></head><body><main><p>{title}</p><p class="status">{status.value}</p><h1>{escape(label)}</h1>
<p>{escape(message)}</p><a href="{escape(prefix + "/", quote=True)}">{escape(home)}</a></main></body></html>'''), "text/html; charset=utf-8")


def _application_from_snapshot(snapshot, *, cache=False):
    pages, assets = snapshot["pages"], snapshot["assets"]
    routes, redirects = {}, {}
    noindex_routes = set()
    for route, html in pages:
        resource = _Resource(_bytes(html), "text/html; charset=utf-8")
        canonical = "/" + route + "/" if route else "/"
        routes[canonical] = resource
        routes[canonical + "index.html"] = resource
        if canonical in snapshot["noindex_pages"]:
            noindex_routes.update({canonical, canonical + "index.html"})
            if route:
                noindex_routes.add(canonical.rstrip("/"))
        if route:
            redirects[canonical.rstrip("/")] = canonical
    content_types = {
        ".py": "text/plain; charset=utf-8",
        ".csv": "text/csv; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".xml": "application/xml; charset=utf-8",
    }
    for name, value in assets.items():
        suffix = Path(name).suffix
        # The publication layer already validates filenames and opt-in assets.
        routes["/" + name] = _Resource(_bytes(value), content_types[suffix],
                                         name if suffix != ".xml" else None)
    routes = MappingProxyType(routes)
    redirects = MappingProxyType(redirects)
    robots = snapshot["robots"]
    # Compute once, not on every request. Aliases share identical validators.
    etags = {path: resource.etag for path, resource in routes.items()} if cache else {}

    def app(environ, start_response):
        method = environ.get("REQUEST_METHOD", "GET").upper()
        path = environ.get("PATH_INFO", "") or "/"
        headers = [("X-Content-Type-Options", "nosniff"),
                   ("Referrer-Policy", "strict-origin-when-cross-origin"),
                   ("Cache-Control", "no-store"),
                   ("X-ScriptoBello-Runtime", "python")]
        noindex = robots == "noindex" or path in noindex_routes
        if noindex:
            headers.append(("X-Robots-Tag", "noindex, nofollow"))
        prefix = environ.get("SCRIPT_NAME", "").rstrip("/")
        # Never construct a protocol-relative redirect or inject unquoted path data.
        prefix = quote(prefix, safe="/") if prefix.startswith("/") and not prefix.startswith("//") else ""
        if method not in {"GET", "HEAD"}:
            status = HTTPStatus.METHOD_NOT_ALLOWED
            resource = _error_page(status, snapshot, prefix)
            headers.append(("Allow", "GET, HEAD"))
        elif path in redirects:
            status = HTTPStatus.PERMANENT_REDIRECT
            resource = _Resource(b"", "text/plain; charset=utf-8")
            # SCRIPT_NAME is set by the WSGI server for mounted applications.
            location = prefix + redirects[path]
            query = environ.get("QUERY_STRING", "")
            if query and all(32 < ord(char) < 127 for char in query):
                location += "?" + query
            headers.append(("Location", location))
        elif path in routes:
            status = HTTPStatus.OK
            resource = routes[path]
            if cache:
                etag = etags[path]
                headers = [(key, value) for key, value in headers if key != "Cache-Control"]
                headers.extend([("Cache-Control", "private, no-cache"), ("ETag", etag)])
                validators = environ.get("HTTP_IF_NONE_MATCH", "").strip()
                if validators == "*" or any(token.strip().removeprefix("W/") == etag
                                             for token in validators.split(",")):
                    if resource.filename and not noindex:
                        headers.append(("X-Robots-Tag", "noindex, nofollow"))
                    start_response("304 Not Modified", headers)
                    return []
        else:
            status = HTTPStatus.NOT_FOUND
            resource = _error_page(status, snapshot, prefix)
        if status in {HTTPStatus.NOT_FOUND, HTTPStatus.METHOD_NOT_ALLOWED} and not noindex:
            headers.append(("X-Robots-Tag", "noindex, nofollow"))
        headers.extend([("Content-Type", resource.content_type),
                        ("Content-Length", str(len(resource.body)))])
        if resource.filename:
            headers.append(("Content-Disposition", f'attachment; filename="{resource.filename}"'))
            if not noindex:
                headers.append(("X-Robots-Tag", "noindex, nofollow"))
        start_response(f"{status.value} {status.phrase}", headers)
        return [] if method == "HEAD" else [resource.body]

    return app


def _application(document, namespace, *, strict=True, cache=False):
    return _application_from_snapshot(_snapshot(document, namespace, strict=strict), cache=cache)


def _load_snapshot(source, *, namespace=None, execute=False, source_format="auto", strict=True):
    source = Path(source).resolve()
    if execute:
        if namespace is not None:
            raise ValueError("Pass either namespace or execute=True, not both")
        document, program = read_document(source, source_format)
        namespace = _execute(source, document, program)
    else:
        document = check_source(source, source_format)
    return _snapshot(document, namespace, strict=strict)


def create_app(source: str | Path, *, namespace=None, execute: bool = False,
               source_format: str = "auto", strict: bool = True, cache: bool = False):
    """Create a WSGI application that serves a Python document directly from memory.

    Args:
        source: Primary native Python or direct-macro document.
        namespace: Precomputed Python values (does not execute source by default).
        execute: Explicitly run trusted document code once when creating the app.
        source_format: Auto-detect, python or dsl.
        strict: Validate local links before accepting requests.
        cache: Enable private browser revalidation via ETag/304 responses.
            The default sends Cache-Control: no-store; shared caches are never enabled.

    Returns:
        A standard WSGI callable for Python web servers and serverless functions.

    Notes:
        No HTML or publication files are written to disk. Pages and opted-in
        downloads are prepared once per application instance. Requests never
        execute document code or read arbitrary filesystem paths. Restart the
        application to refresh data. Only use execute=True with trusted sources.
    """
    if not isinstance(cache, bool):
        raise ValueError("cache must be a boolean")
    snapshot = _load_snapshot(source, namespace=namespace, execute=execute,
                              source_format=source_format, strict=strict)
    return _application_from_snapshot(snapshot, cache=cache)


def serve_app(app, host, port):
    """Run the standard-library WSGI server for local use."""
    with make_server(host, port, app) as server:
        print(f"ScriptoBello: http://{host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
