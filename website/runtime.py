"""Approved official documentation application, served directly by Python."""
from pathlib import Path
import sys
import json
import importlib.metadata
import os
import shutil
import subprocess

from .build import hosting_mode, pinned_version, verify_release
from .sync_docs import generate
from .deployment import matches_published
from .presentation import reading_layout

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"
PUBLISHED = WEBSITE / "_published"


def verified_pin():
    """Require the exact independently verified PyPI version."""
    version = pinned_version(WEBSITE)
    if not matches_published(ROOT):
        raise ValueError("The exact PyPI package must be verified before hosting")
    if f'expected_version = "{version}"' not in (WEBSITE / "scriptobello_web.py").read_text(encoding="utf-8").splitlines():
        raise ValueError("Official documentation must match the pinned PyPI version")
    return version


def install_published():
    """Install the public wheel into the function bundle, never at request time."""
    verified_pin()
    if PUBLISHED.exists():
        shutil.rmtree(PUBLISHED)
    uv = shutil.which("uv")
    if uv:
        command = [uv, "pip", "install", "--target", str(PUBLISHED)]
    else:
        command = [sys.executable, "-m", "pip", "--isolated", "install", "--target", str(PUBLISHED)]
    subprocess.run([*command, "--index-url", "https://pypi.org/simple", "--no-deps",
                    "--only-binary=:all:", "-r", str(WEBSITE / "requirements.txt")], check=True)
    print("Installed pinned ScriptoBello wheel from PyPI.")



def create_official_app(*, published=None):
    """Serve the verified PyPI wheel, or use the checkout in local source tests."""
    mode = hosting_mode(WEBSITE)
    if published is None:
        if os.environ.get("VERCEL_ENV") == "preview":
            published = False
        else:
            published = PUBLISHED.is_dir() or os.environ.get("VERCEL") == "1" or mode == "release"
    if published:
        version = verified_pin()
        sys.path.insert(0, str(PUBLISHED))
        import scriptobello
        distribution = importlib.metadata.distribution("scriptobello")
        if (distribution.version != version or distribution.read_text("direct_url.json") is not None
                or Path(scriptobello.__file__).resolve().parent != PUBLISHED / "scriptobello"):
            raise ValueError("Hosting requires the pinned PyPI wheel in the function bundle")
        # Compare the public wheel and checkout, not just the version string.
        source_root = ROOT / "src/scriptobello"
        wheel_root = PUBLISHED / "scriptobello"
        for pattern in ("**/*.py", "assets/*.png"):
            expected = {p.relative_to(source_root) for p in source_root.glob(pattern)}
            actual = {p.relative_to(wheel_root) for p in wheel_root.glob(pattern)}
            if expected != actual:
                raise ValueError("Published wheel and documentation checkout differ")
            for relative in expected:
                a, b = source_root / relative, wheel_root / relative
                if relative.suffix == ".py":
                    matches = a.read_text(encoding="utf-8") == b.read_text(encoding="utf-8")
                else:
                    matches = a.read_bytes() == b.read_bytes()
                if not matches:
                    raise ValueError(f"Published wheel and checkout differ: {relative}")
        if mode == "release":
            verify_release(WEBSITE, verify_installed=True)
    else:
        if mode != "preview":
            raise ValueError("A final release cannot run from a source checkout")
        source_root = ROOT / "src"
        if not (source_root / "scriptobello/__init__.py").is_file():
            raise ValueError("Local source validation requires the bundled checkout")
        sys.path.insert(0, str(source_root))
        import scriptobello
        if Path(scriptobello.__file__).resolve().parent != source_root / "scriptobello":
            raise ValueError("Local source validation must use the bundled ScriptoBello source")
    document = WEBSITE / "scriptobello_web.py"
    if document.read_text(encoding="utf-8") != generate(ROOT):
        raise ValueError("Official documentation is stale; run python website/sync_docs.py")
    app = scriptobello.create_app(document, execute=True)
    application = _agent_resources(reading_layout(app), scriptobello, preview=mode == "preview", published=published)
    def dispatch(environ, start_response):
        def respond(status, headers, exc_info=None):
            headers = [*headers, ("X-ScriptoBello-Package", "pypi" if published else "checkout")]
            if exc_info is None:
                return start_response(status, headers)
            return start_response(status, headers, exc_info)
        return application(environ, respond)
    return dispatch


def _agent_resources(app, package, *, preview, published):
    """Serve version-matched machine-readable resources directly from Python."""
    base = "https://scriptobello.vercel.app"
    description = ("approved release" if not preview else "documentation preview; package installation via PyPI" if published else "unreleased source preview; PyPI package may differ")
    guide = f"""# ScriptoBello

> Python-native websites, documentation and data reports for humans and AI agents.
> Version {package.__version__}; {description}.

Use one .py document. Direct macros are parsed by ScriptoBello, not CPython.
Use native Python comment mode when an ordinary executable Python file is required.
Install with pip install scriptobello. Do not execute untrusted documents.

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
    parser.add_argument("--install-published", action="store_true", help="Install the pinned PyPI wheel before validation")
    parser.add_argument("--deployment", action="store_true", help="Prepare the Vercel preview or verified production runtime")
    args = parser.parse_args()
    published = args.install_published or (args.deployment and os.environ.get("VERCEL_ENV") != "preview")
    if published:
        install_published()
    create_official_app(published=published if args.deployment or args.install_published else None)
    print("Approved Python application validated; no HTML files generated.")
