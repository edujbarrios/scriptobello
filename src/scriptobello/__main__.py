"""Run a trusted Python or ScriptoBello DSL document."""
import argparse
from pathlib import Path
import runpy
import sys

from . import __version__, _dispatch
from .source import read_document
from .preview import preview


def main():
    parser = argparse.ArgumentParser(description="Publish a .py ScriptoBello document (direct macros or native Python)")
    parser.add_argument("--version", action="version", version=f"ScriptoBello {__version__}")
    parser.add_argument("source", type=Path, help="Primary .py document; legacy .sbd files also work")
    parser.add_argument("--format", choices=("auto", "python", "dsl"), default="auto",
                        help="Auto-detect .py format, or force native Python or direct macros")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--build", action="store_true", help="Generate static HTML")
    mode.add_argument("--check", action="store_true", help="Validate the document without writing output")
    mode.add_argument("--check-links", action="store_true", help="Validate generated local links and anchors without writing output")
    parser.add_argument("--no-reload", action="store_true", help="Preview a single snapshot without live reload")
    parser.add_argument("--output", default="_site", help="Static output directory")
    parser.add_argument("--host", default="127.0.0.1", help="Preview bind address")
    parser.add_argument("--port", type=int, default=8000, help="Preview port")
    args = parser.parse_args()
    source = args.source.resolve()
    if not args.build and not args.check and not args.check_links and not args.no_reload:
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
            exec(compile(program, str(source), "exec"), namespace)
        else:
            namespace = runpy.run_path(str(source), run_name="__scriptobello__")
        rest = ["--output", args.output, "--host", args.host, "--port", str(args.port)]
        if args.build:
            rest.append("--build")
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
