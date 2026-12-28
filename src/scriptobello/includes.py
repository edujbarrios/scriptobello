"""Read small, local Markdown fragments without interpreting publication macros."""
from pathlib import Path

_MAX_MARKDOWN = 1024 * 1024


def markdown_include(value: str, document: Path | None) -> str:
    """Load UTF-8 Markdown contained in the source document directory."""
    if document is None:
        raise ValueError("A Markdown include needs a source document")
    if not value or "\\" in value or ":" in value or Path(value).is_absolute():
        raise ValueError("Markdown includes must be document-relative .md files")
    try:
        root = document.resolve().parent
        target = (root / value).resolve()
    except (OSError, RuntimeError) as exc:
        raise ValueError(f"Cannot resolve Markdown include: {value}") from exc
    if not target.is_relative_to(root):
        raise ValueError("Markdown include must stay within the document directory")
    if target.suffix.lower() != ".md" or not target.is_file():
        raise ValueError("Markdown include must be a regular .md file")
    try:
        with target.open("rb") as file:
            data = file.read(_MAX_MARKDOWN + 1)
    except OSError as exc:
        raise ValueError(f"Cannot read Markdown include: {value}") from exc
    if len(data) > _MAX_MARKDOWN:
        raise ValueError("Markdown include exceeds 1 MiB")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Markdown include must use UTF-8") from exc
