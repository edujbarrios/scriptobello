"""Approved official documentation application, served directly by Python."""
from pathlib import Path
import sys
import json

from .build import hosting_mode, verify_release
from .sync_docs import generate

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"


def create_official_app():
    """Load the approved preview checkout or reviewed pinned PyPI release."""
    mode = hosting_mode(WEBSITE)
    if mode == "preview":
        # The function bundle contains this exact checkout; no PyPI release exists yet.
        source_root = ROOT / "src"
        if not (source_root / "scriptobello/__init__.py").is_file():
            raise ValueError("Development hosting requires the bundled checkout")
        sys.path.insert(0, str(source_root))
        import scriptobello
        if Path(scriptobello.__file__).resolve().parent != source_root / "scriptobello":
            raise ValueError("Development hosting must use the bundled ScriptoBello source")
    else:
        verify_release(WEBSITE, verify_installed=True)
        import scriptobello
    document = WEBSITE / "scriptobello_web.py"
    if document.read_text(encoding="utf-8") != generate(ROOT):
        raise ValueError("Official documentation is stale; run python website/sync_docs.py")
    app = scriptobello.create_app(document, execute=True)
    return _agent_resources(app, scriptobello, preview=mode == "preview")


def _agent_resources(app, package, *, preview):
    """Serve version-matched machine-readable resources directly from Python."""
    base = "https://scriptobello.vercel.app"
    guide = f"""# ScriptoBello

> Python-native websites, documentation and data reports for humans and AI agents.
> Version {package.__version__}; {"development preview, not published on PyPI" if preview else "approved release"}.

Use one .py document. Direct macros are parsed by ScriptoBello, not CPython.
Use native Python comment mode when an ordinary executable Python file is required.
Install from an editable checkout during development. Do not execute untrusted documents.

## References
- [Agent workflow]({base}/agents/): source checks, trusted validation and deployment.
- [Macro catalog JSON]({base}/schema.json): versioned names, common examples and API signatures.
- [Authoring guide]({base}/authoring/): component syntax.
- [Python API]({base}/api/): real signatures and docstrings.
- [One-file example]({base}/data/#one-file-quickstart): metrics and a chart.
- [Publishing]({base}/publishing/): preview, links, direct Python hosting.

## Commands
- python -m scriptobello --schema: discover without executing a document.
- python -m scriptobello web.py --diagnose: inspect source without executing it.
- python -m scriptobello web.py --check-links: render and check local links; trusted input only.
- python -m scriptobello web.py --serve: run a trusted document in memory.
"""
    resources = {
        "/llms.txt": ("text/plain; charset=utf-8", guide.encode("utf-8")),
        "/schema.json": ("application/json; charset=utf-8",
                         (json.dumps(package.get_schema(), ensure_ascii=False, indent=2) + "\n").encode("utf-8")),
    }

    def dispatch(environ, start_response):
        path = environ.get("PATH_INFO", "")
        if path not in resources:
            return app(environ, start_response)
        method = environ.get("REQUEST_METHOD", "GET").upper()
        content_type, body = resources[path]
        headers = [("X-ScriptoBello-Runtime", "python"),
                   ("X-Content-Type-Options", "nosniff"), ("Cache-Control", "no-store")]
        if preview:
            headers.append(("X-Robots-Tag", "noindex, nofollow"))
        if method not in {"GET", "HEAD"}:
            body = b"Method not allowed"
            headers.extend([("Allow", "GET, HEAD"), ("Content-Type", "text/plain; charset=utf-8"),
                            ("Content-Length", str(len(body)))])
            start_response("405 Method Not Allowed", headers)
            return [body]
        headers.extend([("Content-Type", content_type), ("Content-Length", str(len(body)))])
        start_response("200 OK", headers)
        return [] if method == "HEAD" else [body]

    return dispatch


if __name__ == "__main__":
    # Vercel's build check prepares an in-memory application, never HTML files.
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    create_official_app()
    print("Approved Python application validated; no HTML files generated.")
