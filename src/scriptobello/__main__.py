"""Run a trusted Python or ScriptoBello DSL document."""
import argparse
from difflib import get_close_matches
import json
from pathlib import Path
import runpy
import sys

from . import __version__, _dispatch, inspect_document, diagnose_document, get_schema
from .source import check_source, read_document
from .starter import STARTER_TEMPLATES, create_starter
from .preview import preview
from .execution import execute_document
from .server import create_app, serve_app


def main():
    parser = argparse.ArgumentParser(description="Publish a .py ScriptoBello document (direct macros or native Python)")
    parser.add_argument("--version", action="version", version=f"ScriptoBello {__version__}")
    parser.add_argument("source", nargs="?", type=Path, help="Primary .py document; legacy .sbd files also work")
    parser.add_argument("--format", choices=("auto", "python", "dsl"), default="auto",
                        help="Auto-detect .py format, or force native Python or direct macros")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--init", action="store_true", help="Create a starter .py document without overwriting files")
    mode.add_argument("--macro", metavar="NAME", help="Look up a macro or prefix ending in * as JSON without executing a document")
    mode.add_argument("--schema", action="store_true", help="Print the versioned authoring and API catalog as JSON (no source required)")
    mode.add_argument("--diagnose", action="store_true", help="Return source-only diagnostics and metadata as JSON; no execution")
    mode.add_argument("--inspect", action="store_true", help="Report document metadata as JSON without executing Python")
    mode.add_argument("--check-source", action="store_true", help="Check source structure and Python syntax without execution")
    mode.add_argument("--archive", metavar="SITE.zip", help="Export a validated ZIP archive")
    mode.add_argument("--serve", action="store_true", help="Serve directly from memory without writing HTML")
    mode.add_argument("--build", action="store_true", help="Generate static HTML")
    mode.add_argument("--check", action="store_true", help="Validate the document without writing output")
    mode.add_argument("--check-links", action="store_true", help="Validate generated local links and anchors without writing output")
    parser.add_argument("--template", choices=STARTER_TEMPLATES, help="Starter template (with --init)")
    parser.add_argument("--color", help="Brand HEX color (with --init)")
    parser.add_argument("--strict", action="store_true", help="Audit local links before writing static output (with --build)")
    parser.add_argument("--no-reload", action="store_true", help="Preview a single snapshot without live reload")
    parser.add_argument("--output", default="_site", help="Static output directory")
    parser.add_argument("--host", default="127.0.0.1", help="Preview bind address")
    parser.add_argument("--port", type=int, default=8000, help="Preview port")
    args = parser.parse_args()
    if args.macro is not None:
        if args.source is not None or args.strict or args.template or args.color or args.no_reload:
            parser.error("--macro does not accept a source or document options")
        query = args.macro.strip().removeprefix("@").lower()
        catalog = get_schema()
        prefix = query.endswith("*")
        name = query.removesuffix("*")
        matches = [item for item in catalog["macros"]
                   if (item["name"].startswith(name) if prefix else item["name"] == name)]
        if not matches:
            close = get_close_matches(name, [m["name"] for m in catalog["macros"]], n=3)
            hint = " Try " + ", ".join("@" + match for match in close) if close else ""
            parser.error(f"Unknown macro {args.macro!r}.{hint}")
        print(json.dumps({"schema_version": catalog["schema_version"],
                          "package_version": catalog["package_version"], "macros": matches},
                         ensure_ascii=False, indent=2))
        return
    if args.schema:
        if args.source is not None or args.strict or args.template or args.color or args.no_reload:
            parser.error("--schema does not accept a source or document options")
        print(json.dumps(get_schema(), ensure_ascii=False, indent=2))
        return
    if args.source is None:
        parser.error("a source document is required (or use --schema)")
    if args.strict and not args.build:
        parser.error("--strict requires --build")
    if (args.template is not None or args.color is not None) and not args.init:
        parser.error("--template and --color require --init")
    if args.no_reload and (args.init or args.inspect or args.diagnose or args.check_source or args.check or args.check_links or args.build or args.archive or args.serve):
        parser.error("--no-reload is only for preview mode")
    if args.init:
        try:
            path = create_starter(args.source, template=args.template or "website",
                                  color=args.color or "#8B5CF6",
                                  source_format="dsl" if args.format == "auto" else args.format)
        except (OSError, ValueError) as exc:
            parser.exit(1, f"Could not create starter: {exc}\n")
        print(f"Created {path}\nPreview with: scriptobello {args.source}")
        return
    source = args.source.resolve()
    if args.diagnose:
        report = diagnose_document(source, source_format=args.format)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if not report["ok"]:
            sys.exit(1)
        return
    if args.inspect:
        try:
            print(json.dumps(inspect_document(source, source_format=args.format), ensure_ascii=False, indent=2))
        except (OSError, ValueError, SyntaxError) as exc:
            parser.exit(1, f"ScriptoBello: {exc}\n")
        return
    if args.check_source:
        try:
            document = check_source(source, args.format)
        except (OSError, ValueError, SyntaxError) as exc:
            parser.exit(1, f"ScriptoBello: {exc}\n")
        print(f"Checked source for {len(document.pages)} page(s); Python was not executed.")
        return
    if args.serve or args.no_reload:
        try:
            app = create_app(source, execute=True, source_format=args.format)
            serve_app(app, args.host, args.port)
        except (OSError, ValueError, SyntaxError) as exc:
            parser.exit(1, f"ScriptoBello: {exc}\n")
        return
    if not args.archive and not args.build and not args.check and not args.check_links:
        preview(source, source_format=args.format, host=args.host, port=args.port)
        return
    document, program = read_document(source, args.format)
    sys.path.insert(0, str(source.parent))
    old_argv = sys.argv
    try:
        sys.argv = [str(source)]
        if program is not None:
            namespace = {
                "__name__": "__scriptobello__",
                "__file__": str(source),
                "__package__": None,
            }
            execute_document(document, program, namespace, str(source))
        else:
            namespace = runpy.run_path(str(source), run_name="__scriptobello__")
        rest = ["--output", args.output, "--host", args.host, "--port", str(args.port)]
        if args.archive:
            rest.extend(["--archive", args.archive])
        if args.build:
            rest.append("--build")
        if args.strict:
            rest.append("--strict")
        if args.check:
            rest.append("--check")
        if args.check_links:
            rest.append("--check-links")
        _dispatch(source, namespace, rest, document=document)
    finally:
        sys.argv = old_argv
        sys.path.pop(0)


if __name__ == "__main__":
    main()
