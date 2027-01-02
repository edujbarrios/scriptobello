"""Standard-library, language-aware highlighting with HTML-safe fallback."""
import builtins
from html import escape
from io import StringIO
import keyword
import re
import token
import tokenize


def python_code(source: str) -> str:
    """Highlight meaningful Python tokens without changing source whitespace."""
    offsets = [0]
    for line in StringIO(source):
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


# Each language has its own token rules. Every token and gap is escaped;
# this is lexical highlighting, not a parser or a code execution engine.

_ALIASES = {
    "suri": "semauri", "htm": "html",
    "py": "python", "js": "javascript", "jsx": "javascript",
    "ts": "typescript", "tsx": "typescript", "sh": "bash", "shell": "bash",
    "zsh": "bash", "jsonc": "json", "xml": "html", "svg": "html",
    "yml": "yaml", "txt": "text", "plain": "text", "plaintext": "text",
}
_LABELS = {
    "semauri": "Semauri",
    "python": "Python", "javascript": "JavaScript", "jsx": "JSX",
    "typescript": "TypeScript", "tsx": "TSX", "bash": "Shell", "json": "JSON",
    "jsonc": "JSONC", "html": "HTML", "xml": "XML", "svg": "SVG",
    "css": "CSS", "sql": "SQL", "yaml": "YAML", "toml": "TOML", "r": "R",
    "text": "Text",
}


def language_label(language: str) -> str:
    """Return a display label without changing the user-supplied fence."""
    lang = language.strip().lower()
    return _LABELS.get(lang, _LABELS.get(_ALIASES.get(lang, lang), language.strip() or "Text"))


_NUMBER = r"(?<![\w.])(?:0[xX][\da-fA-F]+|0[bB][01]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)(?!\w)"
_DOUBLE = r'"(?:\\.|[^"\\\n])*"'
_SINGLE = r"'(?:\\.|[^'\\\n])*'"
_WORD = r"[A-Za-z_$][\w$]*"
_JS_KEYWORDS = """as async await break case catch class const continue debugger default delete
do else export extends false finally for from function get if import in instanceof let new null
of return set static super switch this throw true try typeof undefined var void while with yield"""
_TS_KEYWORDS = _JS_KEYWORDS + """ abstract any asserts boolean declare enum implements infer interface
is keyof module namespace never number object override private protected public readonly
satisfies string symbol type unknown"""
_SHELL_KEYWORDS = "if then else elif fi for while until do done case esac in function select export local readonly return"
_SQL_KEYWORDS = """select from where join inner left right full outer cross on as group by having
order asc desc limit offset insert into values update set delete create table alter drop distinct
union all null is not and or in like between exists case when then else end with recursive
over partition count sum avg min max true false primary key foreign references constraint
int integer text varchar date timestamp boolean numeric decimal default"""
_R_KEYWORDS = "if else repeat while function for in next break TRUE FALSE NULL Inf NaN NA NA_integer_ NA_real_"
_JS_RULES = [
    ("comment", r"//[^\n]*|/\*[\s\S]*?\*/"),
    ("string", _DOUBLE + "|" + _SINGLE + "|" + chr(96) + r"(?:\\.|[^" + chr(96) + r"\\])*" + chr(96)),
    ("number", _NUMBER),
    ("word", _WORD),
]
_SEMAURI_KEYWORDS = """create make let be set if when unless otherwise else elif end for every each in
within list length reverse sum average minimum maximum any all median sorted distinct first last take drop
from uppercase lowercase contains at is greater less than equal and or not plus minus times divided modulo
by true false of to a an the called named add title it print assert then do joined with different return
function define import as while break continue web"""
_RULES = {
    "semauri": ([
        ("comment", r"#[^\n]*|//[^\n]*|/\*[\s\S]*?\*/"),
        ("string", r'[rR](?P<hashes>#+)(?P<quote>["\x27])[\s\S]*?(?P=quote)(?P=hashes)'),
        ("string", r'"""[\s\S]*?"""|\x27{3}[\s\S]*?\x27{3}'),
        ("string", r"[rR]?(?:" + _DOUBLE + "|" + _SINGLE + ")"),
        ("number", r"(?<!\w)(?:0[xX][\da-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?[\d_]+)?)(?!\w)"),
        ("word", _WORD),
    ], _SEMAURI_KEYWORDS, True),
    "javascript": (_JS_RULES, _JS_KEYWORDS, False),
    "typescript": (_JS_RULES, _TS_KEYWORDS, False),
    "bash": ([
        ("comment", r"(?<!\S)#[^\n]*"),
        ("string", _DOUBLE + "|" + _SINGLE),
        ("variable", r"\$\{[^}\n]*\}|\$[A-Za-z_][\w]*|\$[0-9?#!@*]"),
        ("property", r"(?<!\S)--?[A-Za-z][\w-]*"),
        ("number", _NUMBER), ("word", _WORD),
    ], _SHELL_KEYWORDS, False),
    "json": ([
        ("comment", r"//[^\n]*|/\*[\s\S]*?\*/"),
        ("property", _DOUBLE + r"(?=\s*:)"),
        ("string", _DOUBLE), ("number", _NUMBER), ("word", _WORD),
    ], "true false null", False),
    "html": ([
        ("comment", r"<!--[\s\S]*?-->"),
        ("tag", r"</?[A-Za-z][\w:.-]*(?:\s+(?:[^<>\x22\x27]|" + _DOUBLE + "|" + _SINGLE + r")*)?/?>|<![A-Za-z][^<>]*>|<\?[^<>]*\?>"),
        ("variable", r"&(?:\w+|#\d+|#x[\da-fA-F]+);"),
    ], "", False),
    "css": ([
        ("comment", r"/\*[\s\S]*?\*/"), ("string", _DOUBLE + "|" + _SINGLE),
        ("property", r"(?<![\w-])(?:--)?[A-Za-z][\w-]*(?=\s*:)"),
        ("keyword", r"@[A-Za-z][\w-]*|!important\b"),
        ("number", r"#[\da-fA-F]{3,8}\b|" + _NUMBER),
        ("tag", r"[.#][A-Za-z_-][\w-]*"),
    ], "", False),
    "sql": ([
        ("comment", r"--[^\n]*|/\*[\s\S]*?\*/"),
        ("string", r"'(?:''|[^'\n])*'|" + _DOUBLE),
        ("number", _NUMBER), ("word", _WORD),
    ], _SQL_KEYWORDS, True),
    "yaml": ([
        ("comment", r"(?<!\S)#[^\n]*"),
        ("property", r"(?:[\w.-]+|" + _DOUBLE + "|" + _SINGLE + r")(?=\s*:(?:\s|$))"),
        ("string", _DOUBLE + "|" + _SINGLE),
        ("variable", r"[&*][\w.-]+"), ("number", _NUMBER), ("word", _WORD),
    ], "true false null yes no on off", True),
    "toml": ([
        ("comment", r"#[^\n]*"), ("tag", r"(?m:^\s*\[\[?[A-Za-z0-9_.-]+\]\]?(?=\s*(?:#|$)))"),
        ("property", r"(?:[\w.-]+|" + _DOUBLE + "|" + _SINGLE + r")(?=\s*=)"),
        ("string", _DOUBLE + "|" + _SINGLE), ("number", _NUMBER), ("word", _WORD),
    ], "true false", False),
    "r": ([
        ("comment", r"#[^\n]*"), ("string", _DOUBLE + "|" + _SINGLE),
        ("number", _NUMBER), ("word", _WORD),
    ], _R_KEYWORDS, False),
}


def _compile_rules(rules):
    # Unique group names allow multiple token rules with the same style.
    return re.compile("|".join(f"(?P<t{i}>{pattern})" for i, (_, pattern) in enumerate(rules)))


_LEXERS = {
    name: (_compile_rules(rules), tuple(style for style, _ in rules),
           frozenset(words.split()), insensitive)
    for name, (rules, words, insensitive) in _RULES.items()
}


def highlight_code(source: str, language: str) -> str:
    """Highlight supported code languages; unsupported languages stay plain and safe."""
    lang = language.strip().lower()
    lang = _ALIASES.get(lang, lang)
    if lang == "python":
        return python_code(source)
    if lang not in _LEXERS:
        return escape(source)
    pattern, styles, keywords, insensitive = _LEXERS[lang]
    output = []
    end = 0
    for match in pattern.finditer(source):
        output.append(escape(source[end:match.start()]))
        value = match.group()
        style = styles[int(match.lastgroup[1:])]
        if style == "word":
            style = "keyword" if (value.lower() if insensitive else value) in keywords else None
        escaped = escape(value)
        output.append(f'<span class="syntax-{style}">{escaped}</span>' if style else escaped)
        end = match.end()
    output.append(escape(source[end:]))
    return "".join(output)
