"""ScriptoBello: Python-native web publishing."""
import argparse
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import sys
import tempfile

from .render import render_site
from .output import write_site
from .source import check_source, read_document
from .starter import create_starter
from .theme import palette
from .audit import audit_site
from .seo import publication_files, publication_paths

__version__ = "0.1.0"


def _build_document(document, output, namespace, *, strict=False):
    # Render everything before touching output files, so source errors leave it intact.
    pages = render_site(document, namespace or {})
    if strict:
        issues = audit_site(pages, assets=publication_paths(document))
        if issues:
            raise ValueError("Link validation failed:\n" + "\n".join(issues))
    if (document.download_source and document.source is not None
            and (Path(output).resolve() / document.download_source).resolve() == document.source.resolve()):
        raise ValueError("Source download output must not overwrite the original document")
    return write_site(output, pages, assets=publication_files(document))


def build(source: str | Path, output: str | Path = "_site", *, namespace=None,
          source_format: str = "auto", strict: bool = False) -> Path:
    """Render a document and the supplied Python namespace as HTML.

    Args:
        source: Native Python file or direct ScriptoBello document.
        output: Directory for generated pages.
        namespace: Python variables available to data and API macros.
        source_format: Auto-detect the source, or use python or dsl.
        strict: Reject broken local links and duplicate anchors before writing output.

    Returns:
        The absolute output directory.

    Notes:
        This function does not execute source code. The CLI executes trusted
        documents and passes the resulting namespace to the renderer.
    """
    document, _ = read_document(Path(source), source_format)
    return _build_document(document, output, namespace, strict=strict)



def render_pages(source: str | Path, *, namespace=None,
                 source_format: str = "auto") -> dict[str, str]:
    """Render a trusted document to in-memory HTML pages without writing files.

    Args:
        source: Native Python file or direct ScriptoBello document.
        namespace: Values for Python-backed macros.
        source_format: Auto-detect the source, or use python or dsl.

    Returns:
        Mapping of portable output paths (index.html, docs/index.html, etc.)
        to complete HTML documents. Optional publication assets are not included.

    Notes:
        Source syntax is checked, but Python document code is never executed.
        Use build() to write the site and its optional assets to disk.
    """
    document = check_source(Path(source), source_format)
    return {f"{route}/index.html" if route else "index.html": html
            for route, html in render_site(document, namespace or {})}


def validate(source: str | Path, *, namespace=None, source_format: str = "auto",
             links: bool = True) -> list[str]:
    """Validate a document without executing its Python blocks or writing files.

    Args:
        source: Document to validate.
        namespace: Precomputed values for Python-backed macros.
        source_format: Auto-detect the source, or use python or dsl.
        links: Also audit internal page links, asset links and anchors.

    Returns:
        A list of local link issues, or an empty list when checks pass.

    Raises:
        ValueError: Invalid document structure, values or rendering.
        SyntaxError: Invalid Python source.

    Notes:
        External URLs are never fetched. Unlike the CLI's execution-based
        check, this function requires the caller to supply referenced values.
    """
    document = check_source(Path(source), source_format)
    pages = render_site(document, namespace or {})
    return audit_site(pages, assets=publication_paths(document)) if links else []


def init_document(path: str | Path, *, template: str = "website",
                  color: str = "#8B5CF6", source_format: str = "dsl") -> Path:
    """Create an editable starter .py document without overwriting existing files.

    Args:
        path: Destination Python document.
        template: website, docs or report.
        color: A three- or six-digit hexadecimal color.
        source_format: dsl for direct macros, or python for native Python.

    Returns:
        Absolute path to the new document.
    """
    return create_starter(Path(path), template=template, color=color, source_format=source_format)


def generate_palette(color: str, *, dark: bool = True) -> dict[str, str]:
    """Generate the same semantic HEX colors used by the site renderer.

    Args:
        color: Brand seed as #RGB or #RRGGBB.
        dark: Generate the dark palette if true, otherwise the light palette.

    Returns:
        Named color values including seed, bg, surface, ink, accent and
        syntax-specific colors. Useful for matching Python plots and reports.
    """
    return palette(color, dark=dark)

def _serve_document(document, namespace, host, port):
    with tempfile.TemporaryDirectory(prefix="scriptobello-") as directory:
        output = _build_document(document, directory, namespace)
        handler = partial(SimpleHTTPRequestHandler, directory=str(output))
        with HTTPServer((host, port), handler) as server:
            print(f"ScriptoBello: http://{host}:{server.server_port}", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


def serve(source: str | Path, *, namespace=None, host: str = "127.0.0.1",
          port: int = 8000, source_format: str = "auto") -> None:
    """Serve a generated snapshot locally (development server only).

    Args:
        source: Python or ScriptoBello document.
        namespace: Python variables available to the renderer.
        host: Address to bind the development server to.
        port: Local server port.
        source_format: Source format or automatic detection.
    """
    document, _ = read_document(Path(source), source_format)
    _serve_document(document, namespace, host, port)


def _dispatch(source, namespace, argv, *, document=None):
    parser = argparse.ArgumentParser(description="Publish a Python document.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--build", action="store_true", help="Generate static HTML")
    mode.add_argument("--check", action="store_true", help="Execute and validate without writing output")
    mode.add_argument("--check-links", action="store_true", help="Validate generated local links and anchors without writing output")
    parser.add_argument("--strict", action="store_true", help="Audit links before writing a static build")
    parser.add_argument("--output", default="_site", help="Static output directory")
    parser.add_argument("--host", default="127.0.0.1", help="Preview bind address")
    parser.add_argument("--port", type=int, default=8000, help="Preview port")
    args = parser.parse_args(argv)
    if args.strict and not args.build:
        parser.error("--strict requires --build")
    document = document if document is not None else read_document(Path(source))[0]
    if args.check or args.check_links:
        pages = render_site(document, namespace or {})
        if args.check_links:
            issues = audit_site(pages, assets=publication_paths(document))
            if issues:
                for issue in issues:
                    print(f"ScriptoBello: {issue}", file=sys.stderr)
                parser.exit(1, f"Link validation failed: {len(issues)} issue(s).\n")
            print(f"Validated {len(pages)} page(s) and their local links.")
        else:
            print(f"Validated {len(pages)} page(s).")
    elif args.build:
        try:
            print(_build_document(document, args.output, namespace, strict=args.strict))
        except (ValueError, OSError) as exc:
            parser.exit(1, f"ScriptoBello: {exc}\n")
    else:
        _serve_document(document, namespace, args.host, args.port)


def run():
    """Publish the calling Python file after its ordinary code has executed."""
    caller = sys._getframe(1)
    source = caller.f_globals.get("__file__")
    if not source:
        raise RuntimeError("run() requires a Python file")
    _dispatch(source, caller.f_globals, sys.argv[1:])


__all__ = ["build", "generate_palette", "init_document", "render_pages", "run", "serve", "validate"]
