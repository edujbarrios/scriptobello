"""Run a trusted Python document without a run() call."""
import argparse
from pathlib import Path
import runpy
import sys

from . import _dispatch


def main():
    parser = argparse.ArgumentParser(description="Run a ScriptoBello document")
    parser.add_argument("source", type=Path)
    args, rest = parser.parse_known_args()
    source = args.source.resolve()
    # Match the import search path of an ordinary Python script.
    sys.path.insert(0, str(source.parent))
    old_argv = sys.argv
    try:
        sys.argv = [str(source)]
        namespace = runpy.run_path(str(source), run_name="__scriptobello__")
    finally:
        sys.argv = old_argv
        sys.path.pop(0)
    _dispatch(source, namespace, rest)


if __name__ == "__main__":
    main()
