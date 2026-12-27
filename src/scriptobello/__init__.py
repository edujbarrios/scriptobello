"""ScriptoBello: Python-native web publishing."""
import argparse
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import sys
import tempfile

from .render import render_site
from .source import read_document

__version__ = "0.1.0.dev2"


def _build_document(document, output, namespace):
    output = Path(output).resolve()
    # Render everything before touching output files, so source errors leave it intact.
    pages = render_site(document, namespace or {})
    targets = [(output / route / "index.html", html) for route, html in pages]
    for target, _ in targets:
        if not target.resolve().is_relative_to(output):
            raise ValueError("Output path escapes destination")
    for target, html in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
    return output


def build(source: str | Path, output: str | Path = "_site", *, namespace=None,
          source_format: str = "auto") -> Path:
    """Render a document and the supplied Python namespace as HTML.

    Args:
        source: Native Python file or direct ScriptoBello document.
        output: Directory for generated pages.
        namespace: Python variables available to data and API macros.
        source_format: Auto-detect the source, or use python or dsl.

    Returns:
        The absolute output directory.

    Notes:
        This function does not execute source code. The CLI executes trusted
        documents and passes the resulting namespace to the renderer.
    """
    document, _ = read_document(Path(source), source_format)
    return _build_document(document, output, namespace)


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
    parser.add_argument("--build", action="store_true", help="Generate static HTML")
    parser.add_argument("--output", default="_site", help="Static output directory")
    parser.add_argument("--host", default="127.0.0.1", help="Preview bind address")
    parser.add_argument("--port", type=int, default=8000, help="Preview port")
    args = parser.parse_args(argv)
    document = document if document is not None else read_document(Path(source))[0]
    if args.build:
        print(_build_document(document, args.output, namespace))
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
