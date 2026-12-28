"""Development preview with isolated rebuilds and a browser reload endpoint."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Lock
from urllib.parse import urlsplit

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
    """Keep the last successful build and serialize refreshes."""

    def __init__(self, source: Path, source_format: str, root: Path):
        self.source = source.resolve()
        self.source_format = source_format
        self.root = root.resolve()
        self.directory: Path | None = None
        self.previous: Path | None = None
        self.revision = 0
        self.error = ""
        self.static_runtime = False
        self.snapshot = None
        self.lock = Lock()

    def _rebuild(self, snapshot):
        self.snapshot = snapshot
        staging = Path(tempfile.mkdtemp(prefix="build-", dir=self.root))
        output = staging / "site"
        # Run trusted source in a fresh interpreter, without reusing stale
        # bytecode from edited local imports. No module cache spans generations.
        command = [sys.executable, "-B", "-X", f"pycache_prefix={staging / 'bytecode'}",
                   "-m", "scriptobello", str(self.source), "--format", self.source_format,
                   "--build", "--output", str(output)]
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=90)
            if result.returncode:
                if result.stderr:
                    print(result.stderr.rstrip(), file=sys.stderr, flush=True)
                else:
                    print(f"Preview build exited with status {result.returncode}", file=sys.stderr, flush=True)
                raise RuntimeError("Source build failed")
            revision = self.revision + 1
            snippet = _RELOAD_SCRIPT.replace("__REVISION__", str(revision))
            static_runtime = False
            for path in output.rglob("index.html"):
                html = path.read_text(encoding="utf-8")
                if 'data-runtime="static"' in html.split("><head>", 1)[0]:
                    static_runtime = True
                    continue
                head, ending, tail = html.rpartition("</body>")
                if not ending:
                    raise RuntimeError(f"Missing body in generated page {path.name}")
                path.write_text(head + f'<script id="scriptobello-live-reload">{snippet}</script>' + ending + tail,
                                encoding="utf-8")
            if not (output / "index.html").is_file():
                raise RuntimeError("Preview build did not produce an index page")
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            self.error = "Preview build failed. Fix the source and save again; see the terminal for details."
            print(f"ScriptoBello: {exc}", file=sys.stderr, flush=True)
            shutil.rmtree(staging, ignore_errors=True)
            return
        if result.stdout.strip():
            # Exclude the CLI's last output-directory line; retain source print output.
            lines = result.stdout.rstrip().splitlines()
            if lines and Path(lines[-1]) == output:
                lines.pop()
            if lines:
                print("\n".join(lines), flush=True)
        old = self.previous
        self.previous = self.directory
        self.directory = output
        self.revision = revision
        self.static_runtime = static_runtime
        self.error = ""
        if old is not None and old.name == "site" and old.parent.parent == self.root:
            shutil.rmtree(old.parent, ignore_errors=True)

    def refresh(self):
        with self.lock:
            current = watch_snapshot(self.source)
            if current != self.snapshot:
                self._rebuild(current)
            return {"revision": self.revision, "error": self.error}


def preview(source: Path, *, source_format="auto", host="127.0.0.1", port=8000):
    """Start a development server that rebuilds on browser polling."""
    # The hidden prefix also keeps a fallback temp directory out of the watcher.
    with tempfile.TemporaryDirectory(prefix=".scriptobello-preview-") as directory:
        state = PreviewState(source, source_format, Path(directory))
        state.refresh()
        if state.directory is None:
            # Even an initially broken document should recover on the next save.
            placeholder = Path(directory) / "placeholder"
            placeholder.mkdir()
            script = _RELOAD_SCRIPT.replace("__REVISION__", "0")
            (placeholder / "index.html").write_text(
                '<!doctype html><meta charset="utf-8"><title>ScriptoBello preview</title>'
                '<body style="background:#161820;color:#f5f5f5;font:18px system-ui;padding:2rem">'
                '<h1>Preview build failed</h1><p>Fix the source and save to retry.</p>'
                f'<script id="scriptobello-live-reload">{script}</script></body>',
                encoding="utf-8")
            state.directory = placeholder
        class Handler(SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=str(state.directory), **kwargs)

            def do_GET(self):
                if urlsplit(self.path).path == _RELOAD_PATH:
                    status = state.refresh()
                    data = json.dumps(status).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                else:
                    if state.static_runtime:
                        state.refresh()
                        self.directory = str(state.directory)
                    super().do_GET()

            def end_headers(self):
                self.send_header("Cache-Control", "no-store")
                super().end_headers()

            def log_message(self, format, *args):
                if urlsplit(self.path).path != _RELOAD_PATH:
                    super().log_message(format, *args)

        class PreviewServer(ThreadingHTTPServer):
            daemon_threads = False
        with PreviewServer((host, port), Handler) as server:
            print(f"ScriptoBello: http://{host}:{server.server_port}", flush=True)
            if host not in {"127.0.0.1", "localhost", "::1"}:
                print("Development preview is not intended for public production use.", file=sys.stderr, flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
