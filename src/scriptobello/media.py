"""Portable, escaped image components for a single-file site."""
import base64
from html import escape
from importlib.resources import files
from pathlib import Path
from urllib.parse import urlsplit

from .markup import inline
from .navigation import Navigation, safe_url

_MAX_IMAGE = 10 * 1024 * 1024
_FORMATS = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".gif": "image/gif", ".webp": "image/webp", ".avif": "image/avif"}


def _has_signature(data: bytes, mime: str) -> bool:
    if mime == "image/png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if mime == "image/jpeg":
        return data.startswith(b"\xff\xd8\xff")
    if mime == "image/gif":
        return data.startswith((b"GIF87a", b"GIF89a"))
    if mime == "image/webp":
        return data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if mime == "image/avif":
        return data[4:8] == b"ftyp" and data[8:12] in {b"avif", b"avis"}
    return False


def image_source(value: str, document: Path | None) -> str:
    value = value.strip()
    parsed = urlsplit(value)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return safe_url(value)
    if parsed.scheme or value.startswith(("/", "\\")) or "\\" in value:
        raise ValueError("Images must use an HTTPS/HTTP URL or a document-relative path")
    if document is None:
        raise ValueError("A local image needs a source document")
    root = document.resolve().parent
    target = (root / value).resolve()
    if not target.is_relative_to(root):
        raise ValueError("Local image must stay within the document directory")
    mime = _FORMATS.get(target.suffix.lower())
    if not mime:
        raise ValueError("Local images must be PNG, JPEG, GIF, WebP or AVIF")
    if not target.is_file():
        raise ValueError(f"Image is not a regular file: {value}")
    try:
        # Read at most the size limit plus one byte, even if a file changes.
        with target.open("rb") as file:
            data = file.read(_MAX_IMAGE + 1)
    except OSError as exc:
        raise ValueError(f"Cannot read image: {value}") from exc
    if len(data) > _MAX_IMAGE:
        raise ValueError("Local image exceeds 10 MiB")
    if not _has_signature(data, mime):
        raise ValueError("Image contents do not match the file extension")
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")


def image(value: str, document: Path | None, nav: Navigation) -> str:
    parts = [part.strip() for part in value.split("|", 2)]
    if len(parts) < 2 or not parts[0] or not parts[1]:
        raise ValueError("Image syntax: @image path-or-url | Alternative text | Optional caption")
    url = image_source(parts[0], document)
    caption = f"<figcaption>{inline(parts[2], nav)}</figcaption>" if len(parts) == 3 and parts[2] else ""
    return (f'<figure class="image"><img src="{escape(url, quote=True)}" '
            f'alt="{escape(parts[1], quote=True)}" loading="lazy" decoding="async">{caption}</figure>')



def logo_source(value: str, document: Path | None) -> str:
    """Embed a local brand image or the bundled ScriptoBello mark."""
    if value == "scriptobello":
        data = files("scriptobello").joinpath("assets", "logo.png").read_bytes()
        if not _has_signature(data, "image/png"):
            raise ValueError("Bundled ScriptoBello logo is invalid")
        return "data:image/png;base64," + base64.b64encode(data).decode("ascii")
    return image_source(value, document)
