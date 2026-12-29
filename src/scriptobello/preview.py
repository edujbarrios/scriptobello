"""Development preview with isolated rebuilds and a browser reload endpoint."""
from base64 import b64decode
import json
import os
from pathlib import Path
from socketserver import ThreadingMixIn
import subprocess
import sys
import tempfile
from threading import Lock
from uuid import uuid4
from wsgiref.simple_server import WSGIServer, WSGIRequestHandler, make_server

from .server import _application_from_snapshot

_RELOAD_PATH = "/__scriptobello_reload__"
_IGNORED = {"__pycache__", "build", "dist", "_site", "node_modules", "venv"}
_WATCH_EXTENSIONS = {".py", ".sbd", ".md", ".txt", ".json", ".csv", ".toml", ".css", ".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".js", ".jsx", ".ts", ".tsx", ".sh", ".bash", ".html", ".xml", ".sql", ".yaml", ".yml", ".r"}
_RELOAD_SCRIPT = """
(() => {
    const revision = __REVISION__;
    let notice;
    function errorMessage(message) {
        if (!message) {
            if (notice) notice.hidden = true;
            return;
        }
        if (!notice) {
            notice = document.createElement("aside");
            notice.setAttribute("role", "status");
            notice.style.cssText = "position:fixed;bottom:1rem;left:1rem;right:1rem;z-index:1000;max-width:42rem;margin:auto;padding:1rem;border:1px solid var(--accent);border-radius:.7rem;background:var(--surface);color:var(--ink);box-shadow:0 6px 25px #00000033";
            document.body.append(notice);
        }
        notice.textContent = message;
        notice.hidden = false;
    }
    async function check() {
        try {
            const response = await fetch("/__scriptobello_reload__", {cache: "no-store"});
            if (response.ok) {
                const state = await response.json();
                if (state.revision !== revision) {
                    window.location.reload();
                    return;
                }
                errorMessage(state.error);
            }
        } catch (error) { /* Preview server may have stopped. */ }
        window.setTimeout(check, 800);
    }
    window.setTimeout(check, 800);
})();
"""


def watch_snapshot(source: Path) -> dict[str, tuple[int, int]]:
    """Record the source and local Python/data files, excluding generated trees."""
    files = {source}
    for root, directories, names in os.walk(source.parent, followlinks=False):
        directories[:] = [name for name in directories
                          if not name.startswith(".") and name not in _IGNORED
                          and not (Path(root) / name).is_symlink()]
        for name in names:
            path = Path(root) / name
            if (not name.startswith(".") and not path.is_symlink()
                    and path.suffix.lower() in _WATCH_EXTENSIONS):
                files.add(path)
    snapshot = {}
    for path in files:
        try:
            stat = path.stat()
        except OSError:
            continue
        snapshot[str(path)] = (stat.st_mtime_ns, stat.st_size)
    # A missing source is distinguishable from the previous snapshot.
    return snapshot


class PreviewState:
    """Keep the last successful in-memory WSGI app and serialize refreshes."""

    def __init__(self, source: Path, source_format: str):
        self.source = source.resolve()
        self.source_format = source_format
        self.app = None
        self.revision = 0
        self.error = ""
        self.snapshot = None
        self.lock = Lock()

    def _rebuild(self, snapshot):
        self.snapshot = snapshot
        # A fresh interpreter and unused cache prefix prevent stale bytecode
        # for same-length edits. -B ensures no bytecode or HTML is written.
        cache = Path(tempfile.gettempdir()) / f"scriptobello-unused-{uuid4().hex}"
        command = [sys.executable, "-B", "-X", f"pycache_prefix={cache}",
                   "-m", "scriptobello._preview_worker", str(self.source), self.source_format]
        try:
            result = subprocess.run(command, capture_output=True, timeout=90)
            if result.stderr:
                print(result.stderr.decode("utf-8", errors="replace").rstrip(), file=sys.stderr, flush=True)
            if result.returncode:
                raise RuntimeError(f"Source build failed (exit {result.returncode})")
            payload = json.loads(result.stdout)
            payload["assets"] = {name: b64decode(value, validate=True)
                                 for name, value in payload["assets"].items()}
            revision = self.revision + 1
            if payload["runtime"] != "static":
                snippet = _RELOAD_SCRIPT.replace("__REVISION__", str(revision))
                pages = []
                for route, html in payload["pages"]:
                    head, ending, tail = html.rpartition("</body>")
                    if not ending:
                        raise RuntimeError("Missing body in generated page")
                    pages.append((route, head + f'<script id="scriptobello-live-reload">{snippet}</script>' + ending + tail))
                payload["pages"] = pages
            app = _application_from_snapshot(payload)
        except (OSError, RuntimeError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
            self.error = "Preview build failed. Fix the source and save again; see the terminal for details."
            print(f"ScriptoBello: {exc}", file=sys.stderr, flush=True)
            return
        self.app = app
        self.revision = revision
        self.error = ""

    def refresh(self):
        with self.lock:
            current = watch_snapshot(self.source)
            if current != self.snapshot:
                self._rebuild(current)
            return self.app, {"revision": self.revision, "error": self.error}


def _response(start_response, status, content_type, data, method):
    start_response(status, [("Content-Type", content_type), ("Content-Length", str(len(data))),
                            ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"),
                            ("X-ScriptoBello-Runtime", "python")])
    return [] if method == "HEAD" else [data]


def preview(source: Path, *, source_format="auto", host="127.0.0.1", port=8000):
    """Start an in-memory development server that rebuilds on browser polling."""
    state = PreviewState(source, source_format)
    state.refresh()
    script = _RELOAD_SCRIPT.replace("__REVISION__", "0")
    placeholder = (
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>ScriptoBello preview</title>'
        '<body style="background:#161820;color:#f5f5f5;font:18px system-ui;padding:2rem">'
        '<h1>Preview build failed</h1><p>Fix the source and save to retry.</p>'
        f'<script id="scriptobello-live-reload">{script}</script></body>').encode("utf-8")

    def application(environ, start_response):
        method = environ.get("REQUEST_METHOD", "GET").upper()
        path = environ.get("PATH_INFO", "/")
        if method not in {"GET", "HEAD"}:
            # Do not let unsupported methods trigger code execution.
            start_response("405 Method Not Allowed", [("Allow", "GET, HEAD"),
                           ("Content-Type", "text/plain; charset=utf-8"), ("Content-Length", "0")])
            return []
        app, status = state.refresh()
        if path == _RELOAD_PATH:
            return _response(start_response, "200 OK", "application/json; charset=utf-8",
                             json.dumps(status).encode("utf-8"), method)
        if app is None:
            return _response(start_response, "200 OK", "text/html; charset=utf-8", placeholder, method)
        return app(environ, start_response)

    class PreviewServer(ThreadingMixIn, WSGIServer):
        daemon_threads = True

    class Handler(WSGIRequestHandler):
        def log_message(self, format, *args):
            if self.path.split("?", 1)[0] != _RELOAD_PATH:
                super().log_message(format, *args)

    with make_server(host, port, application, server_class=PreviewServer, handler_class=Handler) as server:
        print(f"ScriptoBello: http://{host}:{server.server_port}", flush=True)
        if host not in {"127.0.0.1", "localhost", "::1"}:
            print("Development preview is not intended for public production use.", file=sys.stderr, flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
