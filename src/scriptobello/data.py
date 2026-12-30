"""Explicit, portable exports of Python data (no filesystem reads)."""
import csv
from collections.abc import Mapping
import json
import math

MAX_EXPORT_BYTES = 1024 * 1024


class _BoundedUTF8:
    """Collect encoded chunks, rejecting oversize files before accumulating them."""

    def __init__(self):
        self.buffer = bytearray()

    def write(self, text):
        chunk = text.encode("utf-8")
        if len(self.buffer) + len(chunk) > MAX_EXPORT_BYTES:
            raise ValueError("Data export exceeds 1 MiB")
        self.buffer.extend(chunk)

    def getvalue(self):
        return bytes(self.buffer)


def _csv_value(value):
    if value is None:
        return ""
    if type(value) not in {str, int, float, bool}:
        raise ValueError("CSV cells must be strings, numbers, booleans or None")
    if type(value) is float and not math.isfinite(value):
        raise ValueError("CSV cells must contain finite numbers")
    # Spreadsheet applications can interpret text as executable formulas.
    if isinstance(value, str):
        for char in value:
            if char in "\t\r\n=+-@":
                return "'" + value
            if char != "\ufeff" and not char.isspace():
                break
    return value


def _csv(data):
    if not isinstance(data, (list, tuple)) or not data or not all(type(row) is dict for row in data):
        raise ValueError("CSV requires a nonempty list or tuple of dictionaries")
    columns = list(data[0])
    if not columns or not all(type(key) is str and key for key in columns):
        raise ValueError("CSV column names must be nonempty strings")
    expected = set(columns)
    if any(set(row) != expected for row in data):
        raise ValueError("CSV records must have matching columns")
    buffer = _BoundedUTF8()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow([_csv_value(key) for key in columns])
    for row in data:
        writer.writerow([_csv_value(row[key]) for key in columns])
    return buffer.getvalue()


def _json(data):
    # Bound the encoded result as we go instead of keeping a huge string and
    # then allocating a second copy. No partially written output is produced.
    buffer = _BoundedUTF8()
    for chunk in json.JSONEncoder(ensure_ascii=False, allow_nan=False, indent=2).iterencode(data):
        buffer.write(chunk)
    buffer.write("\n")
    return buffer.getvalue()


def data_files(document, namespace):
    """Serialize only variables explicitly declared for public downloads."""
    files = {}
    for filename, (variable, line) in document.data_exports.items():
        try:
            if variable not in namespace:
                raise ValueError(f"Unknown Python name: {variable!r}")
            data = namespace[variable]
            if callable(getattr(data, "to_dicts", None)):
                data = data.to_dicts()  # Polars-style records
            elif callable(getattr(data, "to_dict", None)) and not isinstance(data, Mapping):
                data = data.to_dict(orient="records")  # Pandas-style records
            encoded = _csv(data) if filename.endswith(".csv") else _json(data)
            files[filename] = encoded
        except (ValueError, TypeError, RecursionError, OverflowError) as exc:
            raise ValueError(f"Line {line}: cannot export {filename}: {exc}") from exc
    return files
