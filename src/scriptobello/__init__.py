"""ScriptoBello: Python-native web publishing."""
import argparse
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import sys
import tempfile

from .render import render
from .source import read_document

__version__ = "0.1.0.dev1"


def build(source, output="_site", *, namespace=None, source_format="auto", _document=None):
    """Render a document and the supplied Python namespace as HTML."""
    document = _document if _document is not None else read_document(Path(source), source_format)[0]
    output = Path(output).resolve()
    # Render everything before touching output files, so source errors leave it intact.
    pages = [(page.path.strip("/"), render(document, page, namespace or {}))
             for page in document.pages]
    for route, html in pages:
        target = output / route / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.resolve().is_relative_to(output):
            raise ValueError("Output path escapes destination")
        target.write_text(html, encoding="utf-8")
    return output


def serve(source, *, namespace=None, host="127.0.0.1", port=8000, source_format="auto", _document=None):
    """Serve a generated snapshot locally (development server only)."""
    with tempfile.TemporaryDirectory(prefix="scriptobello-") as directory:
        output = build(source, directory, namespace=namespace, source_format=source_format, _document=_document)
        handler = partial(SimpleHTTPRequestHandler, directory=str(output))
        with HTTPServer((host, port), handler) as server:
            print(f"ScriptoBello: http://{host}:{server.server_port}", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


def _dispatch(source, namespace, argv, *, document=None):
    parser = argparse.ArgumentParser(description="Publish a Python document.")
    parser.add_argument("--build", action="store_true", help="Generate static HTML")
    parser.add_argument("--output", default="_site", help="Static output directory")
    parser.add_argument("--host", default="127.0.0.1", help="Preview bind address")
    parser.add_argument("--port", type=int, default=8000, help="Preview port")
    args = parser.parse_args(argv)
    if args.build:
        print(build(source, args.output, namespace=namespace, _document=document))
    else:
        serve(source, namespace=namespace, host=args.host, port=args.port, _document=document)


def run():
    """Publish the calling Python file after its ordinary code has executed."""
    caller = sys._getframe(1)
    source = caller.f_globals.get("__file__")
    if not source:
        raise RuntimeError("run() requires a Python file")
    _dispatch(source, caller.f_globals, sys.argv[1:])


__all__ = ["build", "run", "serve"]
