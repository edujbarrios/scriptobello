"""Approved official documentation application, served directly by Python."""
from pathlib import Path
import sys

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
    return scriptobello.create_app(document, execute=True)


if __name__ == "__main__":
    # Vercel's build check prepares an in-memory application, never HTML files.
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    create_official_app()
    print("Approved Python application validated; no HTML files generated.")
