"""Internal isolated preview renderer: return an in-memory snapshot over stdout."""
from base64 import b64encode
from contextlib import redirect_stdout
import json
import sys

from .server import _bytes, _load_snapshot


def main():
    source, source_format = sys.argv[1:]
    # Keep author prints separate from the machine-readable snapshot. Explicit
    # downloads are base64 encoded to preserve their original bytes.
    with redirect_stdout(sys.stderr):
        snapshot = _load_snapshot(source, execute=True, source_format=source_format, strict=False)
    snapshot["assets"] = {name: b64encode(_bytes(value)).decode("ascii")
                          for name, value in snapshot["assets"].items()}
    sys.stdout.buffer.write(json.dumps(snapshot, ensure_ascii=True).encode("utf-8"))


if __name__ == "__main__":
    main()
