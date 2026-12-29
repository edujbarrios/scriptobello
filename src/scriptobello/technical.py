"""Static technical documentation components: file trees, routes and shortcuts."""
from collections.abc import Sequence
from dataclasses import dataclass, field
from html import escape
import re

from .markup import inline


@dataclass
class _Node:
    folder: bool
    children: dict[str, "_Node"] = field(default_factory=dict)


def file_tree(paths, caption, nav):
    """Render a declared tree; paths are display strings, never read from disk."""
    if not isinstance(paths, Sequence) or isinstance(paths, (str, bytes)) or not 1 <= len(paths) <= 150:
        raise ValueError("File tree expects 1–150 relative path strings")
    root = {}
    seen = set()
    for path in paths:
        if (not isinstance(path, str) or not path or len(path) > 240
                or path.startswith(("/", "\\")) or "\\" in path or re.match(r"^[A-Za-z]:", path)
                or any(ord(char) < 32 or ord(char) == 127 for char in path)):
            raise ValueError("File tree paths must be relative POSIX-style paths")
        parts = path.removesuffix("/").split("/")
        if len(parts) > 8 or any(part in {"", ".", ".."} for part in parts):
            raise ValueError("File tree paths must have 1–8 non-traversing path segments")
        if path in seen:
            raise ValueError(f"Duplicate file tree path: {path!r}")
        seen.add(path)
        level = root
        for index, part in enumerate(parts):
            folder = index < len(parts) - 1 or path.endswith("/")
            if part in level and level[part].folder != folder:
                raise ValueError(f"File tree path is both a file and directory: {part!r}")
            node = level.setdefault(part, _Node(folder))
            level = node.children

    def render(nodes):
        items = []
        for name, node in sorted(nodes.items(), key=lambda item: (not item[1].folder, item[0].casefold(), item[0])):
            kind = "folder" if node.folder else "file"
            marker = "▸" if node.folder else "·"
            label = escape(nav.tr("Folder" if node.folder else "File"))
            subtree = render(node.children) if node.children else ""
            items.append(f'<li data-kind="{kind}"><span class="tree-label"><span class="tree-marker" aria-hidden="true">{marker}</span><span class="sr-only">{label}: </span><span>{escape(name)}{"/" if node.folder else ""}</span></span>{subtree}</li>')
        return '<ul class="tree-branch">' + "".join(items) + "</ul>"

    title = f'<figcaption>{escape(caption)}</figcaption>' if caption else ""
    return f'<figure class="file-tree">{title}{render(root)}</figure>'


def endpoint(value, body, nav):
    """Create an inert HTTP reference entry with a stable section anchor."""
    parts = [part.strip() for part in value.split("|", 2)]
    if len(parts) < 2 or not all(parts[:2]):
        raise ValueError("Endpoint syntax: @endpoint METHOD | /path | Summary (optional)")
    method, route = parts[:2]
    method = method.upper()
    if method not in {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}:
        raise ValueError("Endpoint method must be GET, POST, PUT, PATCH, DELETE, HEAD or OPTIONS")
    if (not route.startswith("/") or route.startswith("//") or len(route) > 250 or "\\" in route
            or any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in route)):
        raise ValueError("Endpoint path must begin with / and contain no spaces or control characters")
    heading = nav.heading(3, f"{method} {route}",
                          f'<span class="http-method" data-method="{method}">{method}</span> <code>{escape(route)}</code>')
    summary = f'<p class="endpoint-summary">{inline(parts[2], nav)}</p>' if len(parts) == 3 and parts[2] else ""
    return f'<section class="endpoint">{heading}{summary}{body()}</section>'


def shortcut(value, nav):
    """Present key combinations using semantic kbd elements."""
    keys, sep, label = value.partition("|")
    parts = [part.strip() for part in keys.split("+")]
    if not sep or not label.strip() or not 1 <= len(parts) <= 5 or any(not part or len(part) > 24 for part in parts):
        raise ValueError("Shortcut syntax: @shortcut Ctrl+K | Description")
    code = '<span class="shortcut-keys">' + '<span class="shortcut-plus" aria-hidden="true">+</span>'.join(
        f'<kbd>{escape(part)}</kbd>' for part in parts) + "</span>"
    return f'<div class="shortcut">{code}<span>{inline(label.strip(), nav)}</span></div>'
