"""ScriptoBello: Python-native web publishing."""
import argparse
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import sys
import tempfile

from .render import render_site
from .output import write_site
from .source import read_document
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


__all__ = ["build", "run", "serve"]
