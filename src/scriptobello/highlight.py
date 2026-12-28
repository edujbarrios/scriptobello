"""Small standard-library Python highlighter with HTML-safe fallback."""
import builtins
from html import escape
from io import StringIO
import keyword
import token
import tokenize


def python_code(source: str) -> str:
    """Highlight meaningful Python tokens without changing source whitespace."""
    offsets = [0]
    for line in source.splitlines(keepends=True):
        offsets.append(offsets[-1] + len(line))

    def index(position):
        row, col = position
        return min(len(source), offsets[min(row - 1, len(offsets) - 1)] + col)

    output = []
    end = 0
    try:
        for item in tokenize.generate_tokens(StringIO(source).readline):
            kind = token.tok_name.get(item.type, "")
            style = None
            if kind in {"STRING", "FSTRING_START", "FSTRING_MIDDLE", "FSTRING_END"}:
                style = "string"
            elif kind == "COMMENT":
                style = "comment"
            elif kind == "NUMBER":
                style = "number"
            elif kind == "NAME":
                if keyword.iskeyword(item.string):
                    style = "keyword"
                elif hasattr(builtins, item.string):
                    style = "builtin"
            if style is None:
                continue
            start, stop = index(item.start), index(item.end)
            if start < end or stop <= start:
                continue
            output.append(escape(source[end:start]))
            output.append(f'<span class="syntax-{style}">{escape(source[start:stop])}</span>')
            end = stop
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return escape(source)
    output.append(escape(source[end:]))
    return "".join(output)
