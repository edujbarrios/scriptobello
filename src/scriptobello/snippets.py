"""Publish explicitly selected, inert local code snippets."""
from pathlib import Path
import re

_MAX_SNIPPET = 256 * 1024
_LANGUAGES = {
    ".suri": "semauri", ".htm": "html", ".mjs": "javascript", ".mts": "typescript",
    ".py": "python", ".js": "javascript", ".jsx": "jsx", ".ts": "typescript",
    ".tsx": "tsx", ".sh": "bash", ".bash": "bash", ".json": "json",
    ".html": "html", ".xml": "xml", ".svg": "xml", ".css": "css",
    ".sql": "sql", ".yaml": "yaml", ".yml": "yaml", ".toml": "toml",
    ".r": "r", ".txt": "text", ".md": "text",
}


def code_file(value: str, document: Path | None) -> tuple[str, str, str]:
    """Return UTF-8 text, fence language and a display path/range. Never execute."""
    parts = [part.strip() for part in value.split("|")]
    if not 1 <= len(parts) <= 3 or not parts[0] or document is None:
        raise ValueError("Code file syntax: @code-file relative/path.py | Optional language | Optional first:last")
    relative = Path(parts[0])
    if (relative.is_absolute() or "\\" in parts[0] or ":" in parts[0]
            or any(part in {"..", "."} or part.startswith(".") for part in relative.parts)):
        raise ValueError("Code files must be document-relative, non-hidden files")
    root = document.resolve().parent
    try:
        target = (root / relative).resolve()
    except (OSError, RuntimeError) as exc:
        raise ValueError("Cannot resolve code file") from exc
    if not target.is_relative_to(root) or any(part.startswith(".") for part in target.relative_to(root).parts):
        raise ValueError("Code file must stay within the document directory")
    if target.suffix.lower() not in _LANGUAGES or not target.is_file():
        raise ValueError("Code file must be a regular supported text/code file")
    lang = parts[1] if len(parts) >= 2 and parts[1] else _LANGUAGES[target.suffix.lower()]
    if not re.fullmatch(r"[a-zA-Z0-9_+-]+", lang):
        raise ValueError("Invalid code-file language")
    try:
        with target.open("rb") as file:
            data = file.read(_MAX_SNIPPET + 1)
        if len(data) > _MAX_SNIPPET:
            raise ValueError("Code file exceeds 256 KiB")
        text = data.decode("utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise ValueError("Code file must be readable UTF-8") from exc
    if "\x00" in text:
        raise ValueError("Code file contains binary data")
    # HTML normalizes CRLF, so use the same newline normalization here.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    label = relative.as_posix()
    if len(parts) == 3:
        match = re.fullmatch(r"([1-9][0-9]{0,8}):([1-9][0-9]{0,8})", parts[2])
        lines = text.splitlines(keepends=True)
        if not match:
            raise ValueError("Code file range must be first:last, one-based and inclusive")
        first, last = map(int, match.groups())
        if first > last or last > len(lines):
            raise ValueError("Code file range is outside the file")
        text = "".join(lines[first-1:last])
        label += f":{first}–{last}"
    return text, lang, label
