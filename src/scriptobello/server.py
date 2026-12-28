"""In-memory HTTP publishing through a standard Python WSGI application."""
from dataclasses import dataclass
from http import HTTPStatus
from pathlib import Path
import runpy
import sys
from types import MappingProxyType
from wsgiref.simple_server import make_server

from .audit import audit_site
from .execution import execute_document
from .render import render_site
from .seo import publication_files, publication_paths
from .source import check_source, read_document


@dataclass(frozen=True)
class _Resource:
    body: bytes
    content_type: str
    filename: str | None = None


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


def _application(document, namespace, *, strict=True):
    assets = publication_files(document, namespace)
    pages = render_site(document, namespace or {}, validate_data=False)
    if strict:
        issues = audit_site(pages, assets=publication_paths(document))
        if issues:
            raise ValueError("Link validation failed:\n" + "\n".join(issues))

    routes, redirects = {}, {}
    for route, html in pages:
        resource = _Resource(_bytes(html), "text/html; charset=utf-8")
        canonical = "/" + route + "/" if route else "/"
        routes[canonical] = resource
        routes[canonical + "index.html"] = resource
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
    robots = document.robots

    def app(environ, start_response):
        method = environ.get("REQUEST_METHOD", "GET").upper()
        path = environ.get("PATH_INFO", "") or "/"
        headers = [("X-Content-Type-Options", "nosniff"),
                   ("Referrer-Policy", "strict-origin-when-cross-origin"),
                   ("Cache-Control", "no-store"),
                   ("X-ScriptoBello-Runtime", "python")]
        if robots == "noindex":
            headers.append(("X-Robots-Tag", "noindex, nofollow"))
        if method not in {"GET", "HEAD"}:
            status = HTTPStatus.METHOD_NOT_ALLOWED
            resource = _Resource(b"Method not allowed\n", "text/plain; charset=utf-8")
            headers.append(("Allow", "GET, HEAD"))
        elif path in redirects:
            status = HTTPStatus.PERMANENT_REDIRECT
            resource = _Resource(b"", "text/plain; charset=utf-8")
            # SCRIPT_NAME is set by the WSGI server for mounted applications.
            prefix = environ.get("SCRIPT_NAME", "")
            location = prefix + redirects[path]
            query = environ.get("QUERY_STRING", "")
            if query and all(32 < ord(char) < 127 for char in query):
                location += "?" + query
            headers.append(("Location", location))
        elif path in routes:
            status = HTTPStatus.OK
            resource = routes[path]
        else:
            status = HTTPStatus.NOT_FOUND
            resource = _Resource(b"Page not found\n", "text/plain; charset=utf-8")
        headers.extend([("Content-Type", resource.content_type),
                        ("Content-Length", str(len(resource.body)))])
        if resource.filename:
            headers.append(("Content-Disposition", f'attachment; filename="{resource.filename}"'))
            if robots != "noindex":
                headers.append(("X-Robots-Tag", "noindex, nofollow"))
        start_response(f"{status.value} {status.phrase}", headers)
        return [] if method == "HEAD" else [resource.body]

    return app


def create_app(source: str | Path, *, namespace=None, execute: bool = False,
               source_format: str = "auto", strict: bool = True):
    """Create a WSGI application that serves a Python document directly from memory.

    Args:
        source: Primary native Python or direct-macro document.
        namespace: Precomputed Python values (does not execute source by default).
        execute: Explicitly run trusted document code once when creating the app.
        source_format: Auto-detect, python or dsl.
        strict: Validate local links before accepting requests.

    Returns:
        A standard WSGI callable for Python web servers and serverless functions.

    Notes:
        No HTML or publication files are written to disk. Pages and opted-in
        downloads are prepared once per application instance. Requests never
        execute document code or read arbitrary filesystem paths. Restart the
        application to refresh data. Only use execute=True with trusted sources.
    """
    source = Path(source).resolve()
    if execute:
        if namespace is not None:
            raise ValueError("Pass either namespace or execute=True, not both")
        document, program = read_document(source, source_format)
        namespace = _execute(source, document, program)
    else:
        document = check_source(source, source_format)
    return _application(document, namespace, strict=strict)


def serve_app(app, host, port):
    """Run the standard-library WSGI server for local use."""
    with make_server(host, port, app) as server:
        print(f"ScriptoBello: http://{host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
