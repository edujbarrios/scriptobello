"""ScriptoBello: Python-native web publishing."""
import argparse
from collections import Counter
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from pathlib import Path
import sys

from .render import render_site
from .output import write_site
from .source import check_source, read_document
from .starter import create_starter
from .theme import palette
from .audit import audit_site
from .seo import page_robots, page_title, publication_files, publication_paths
from .server import create_app, _application, serve_app
from .agents import diagnose_document, get_schema

__version__ = "0.1.3"


def _build_document(document, output, namespace, *, strict=False):
    # Render everything before touching output files, so source errors leave it intact.
    assets = publication_files(document, namespace)
    pages = render_site(document, namespace or {}, validate_data=False)
    if strict:
        issues = audit_site(pages, assets=publication_paths(document))
        if issues:
            raise ValueError("Link validation failed:\n" + "\n".join(issues))
    if (document.download_source and document.source is not None
            and (Path(output).resolve() / document.download_source).resolve() == document.source.resolve()):
        raise ValueError("Source download output must not overwrite the original document")
    return write_site(output, pages, assets=assets)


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


def _export_document(document, output, namespace):
    target = Path(output).absolute()
    if target.suffix.lower() != ".zip":
        raise ValueError("Archive output must have a .zip extension")
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"Refusing to overwrite {target}")
    assets = publication_files(document, namespace)
    pages = render_site(document, namespace or {}, validate_data=False)
    issues = audit_site(pages, assets=publication_paths(document))
    if issues:
        raise ValueError("Link validation failed:\n" + "\n".join(issues))
    files = {f"{route}/index.html" if route else "index.html": html for route, html in pages}
    files.update(assets)
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        for name, content in sorted(files.items()):
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as file:
        try:
            file.write(buffer.getbuffer())
        except OSError:
            file.close()
            target.unlink(missing_ok=True)
            raise
    return target


def export_zip(source: str | Path, output: str | Path = "site.zip", *,
               namespace=None, source_format: str = "auto") -> Path:
    """Export a validated, reproducible ZIP archive ready for static hosting.

    Args:
        source: Native Python file or direct ScriptoBello document.
        output: Destination ZIP file; existing files are never overwritten.
        namespace: Precomputed values for Python-backed macros.
        source_format: Auto-detect the source, or use python or dsl.

    Returns:
        Absolute path to the archive.

    Notes:
        The archive contains rendered pages and opt-in publication assets,
        not the build manifest or Python source unless explicitly exported.
        Identical rendered inputs produce identical bytes. Link validation
        runs before writing. Python document code is never executed here.
    """
    document = check_source(Path(source), source_format)
    return _export_document(document, output, namespace)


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


def inspect_document(source: str | Path, *, source_format: str = "auto") -> dict:
    """Inspect document metadata and components without executing Python.

    Args:
        source: Native Python file or direct ScriptoBello document.
        source_format: Auto-detect the source, or use python or dsl.

    Returns:
        JSON-serializable metadata, page routes and navigation settings,
        per-page counts of parsed block kinds, and planned publication assets.

    Notes:
        Checks source syntax and declared source assets. It does not evaluate
        variables, render pages, validate generated links or write output.
        Use validate() for render-time and link checks.
    """
    document = check_source(Path(source), source_format)

    def kinds(blocks):
        for block in blocks:
            yield block.kind
            yield from kinds(block.children)

    return {
        "title": document.title,
        "color": document.color,
        "language": document.language,
        "theme": document.theme,
        "runtime": document.runtime,
        "navigation": document.navigation_style,
        "pagination": document.pagination,
        "text_align": document.text_align,
        "back_to_top": document.back_to_top,
        "pages": [
            {
                "title": page.title,
                "route": page.path,
                "output": page.path.strip("/") + "/index.html" if page.path != "/" else "index.html",
                "visible_in_navigation": page.navigation,
                "group": page.nav_group,
                "navigation_label": page.nav_label or page.title,
                "toc_state": "open" if page.toc_open is not False else "closed",
                "toc": page.toc,
                "toc_depth": page.toc_depth,
                "searchable": page.searchable and document.runtime == "interactive",
                "width": page.width,
                "text_align": page.text_align or document.text_align,
                "hero_style": page.hero_style,
                "hero_size": page.hero_size or "standard",
                "hero_align": page.hero_align or ("center" if page.hero_style == "banner" else "start"),
                "hero_kicker": page.hero_kicker,
                "hero_image": page.hero_image is not None,
                "hero_command": page.hero_command is not None,
                "hero_actions": len(page.hero_actions),
                "section_style": page.section_style,
                "density": page.density,
                "seo_overrides": dict(page.seo),
                "browser_title": page_title(document, page),
                "robots": page_robots(document, page),
                "heading_links": page.heading_links,
                "updated": page.updated,
                "explicit_anchors": sorted(page.explicit_ids),
                "components": dict(sorted(Counter(kinds(page.blocks)).items())),
            }
            for page in document.pages
        ],
        "publication_assets": sorted(publication_paths(document)),
    }


def init_document(path: str | Path, *, template: str = "website",
                  color: str = "#8B5CF6", source_format: str = "dsl") -> Path:
    """Create an editable starter .py document without overwriting existing files.

    Args:
        path: Destination Python document.
        template: website, docs, report, portfolio or dashboard.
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
    serve_app(_application(document, namespace), host, port)


def serve(source: str | Path, *, namespace=None, host: str = "127.0.0.1",
          port: int = 8000, source_format: str = "auto") -> None:
    """Serve a document directly from memory (local development server).

    Args:
        source: Python or ScriptoBello document.
        namespace: Python variables available to the renderer.
        host: Address to bind the development server to.
        port: Local server port.
        source_format: Source format or automatic detection.
    """
    serve_app(create_app(source, namespace=namespace, source_format=source_format), host, port)


def _dispatch(source, namespace, argv, *, document=None):
    parser = argparse.ArgumentParser(description="Publish a Python document.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--archive", metavar="SITE.zip", help="Export a validated ZIP archive")
    mode.add_argument("--serve", action="store_true", help="Serve directly from Python without writing HTML")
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
    elif args.archive:
        try:
            print(_export_document(document, args.archive, namespace))
        except (ValueError, OSError) as exc:
            parser.exit(1, f"ScriptoBello: {exc}\n")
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


__all__ = ["build", "create_app", "diagnose_document", "get_schema", "export_zip", "generate_palette", "init_document", "inspect_document", "render_pages", "run", "serve", "validate"]
