"""Parse document comments without interpreting strings as source directives."""
from dataclasses import dataclass, field
from pathlib import Path
import re
import tokenize


@dataclass
class Block:
    kind: str
    value: str
    line: int


@dataclass
class Page:
    title: str
    path: str
    blocks: list[Block] = field(default_factory=list)


@dataclass
class Document:
    title: str
    pages: list[Page]


_DIRECTIVES = {"title", "site", "page", "button", "table", "autodoc", "hero"}


def _route(value: str) -> str:
    value = value.strip().strip("/")
    if value and not all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", x)
                         for x in value.split("/")):
        raise ValueError(f"Invalid page route: {value!r}")
    return "/" + value + "/" if value else "/"


def parse(path: Path) -> Document:
    title = path.stem.replace("_", " ").title()
    pages: list[Page] = []
    current = Page("Home", "/")
    explicit_page = False
    pending: list[str] = []
    start_line = 0

    def flush():
        if pending:
            value = "\n".join(pending).strip("\n")
            if value.strip():
                current.blocks.append(Block("markdown", value, start_line))
            pending.clear()

    with tokenize.open(path) as source:
        tokens = tokenize.generate_tokens(source.readline)
        last_line = 0
        for token in tokens:
            if token.type != tokenize.COMMENT or token.start[1] != 0:
                continue
            line = token.start[0]
            text = token.string[1:].removeprefix(" ")
            if (line == 1 and text.startswith("!")) or (
                line <= 2 and re.match(r".*coding[:=]\s*[-\w.]+", text)
            ):
                continue
            if line > last_line + 1 and pending:
                pending.append("")
            last_line = line
            if text.startswith("@"):
                flush()
                name, sep, value = text[1:].partition(":")
                name, value = name.strip(), value.strip()
                if name not in _DIRECTIVES or not sep or not value:
                    raise ValueError(f"{path}:{line}: invalid directive {text!r}")
                if name in {"title", "site"}:
                    title = value
                elif name == "page":
                    label, _, route = value.partition("|")
                    label = label.strip()
                    if not label:
                        raise ValueError(f"{path}:{line}: missing page title")
                    if current.blocks or explicit_page:
                        pages.append(current)
                    default = "/" if not pages else re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
                    current = Page(label, _route(route or default))
                    explicit_page = True
                else:
                    current.blocks.append(Block(name, value, line))
            else:
                if not pending:
                    start_line = line
                pending.append(text)
    flush()
    pages.append(current)
    if len({page.path for page in pages}) != len(pages):
        raise ValueError("Duplicate page route")
    if pages[0].path != "/":
        raise ValueError("The first page must use the root route /")
    return Document(title, pages)
