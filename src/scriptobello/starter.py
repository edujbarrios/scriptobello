"""Create small, dependency-free starter documents without overwriting files."""
from pathlib import Path

from .theme import normalize_hex

_TEMPLATES = {
    "website": """@title My website
@color {color}
@page Home | /
@hero Hello, web!

Write your story here using Markdown and Python.

@button About this site | /about/

@page About | /about/
@hero About
This website is written with ScriptoBello.

@footer Made with ScriptoBello
""",
    "docs": """@title My project documentation
@color {color}
@page Home | /
@hero Project documentation

Introduce your library, its installation and its main features.

@button API reference | /reference/

@page API reference | /reference/
@hero API reference
Replace the leading import and this directive with your own package.

@autodoc scriptobello
""",
    "report": """@title My report
@color {color}
@hero Results

@python
records = [{{"Month": "January", "Value": 120}},
           {{"Month": "February", "Value": 185}}]
total = sum(row["Value"] for row in records)
@end

@metric total | Total
@table records
""",
}


def create_starter(path: Path, *, template: str = "website", color: str = "#8B5CF6",
                   source_format: str = "dsl") -> Path:
    """Create one starter file, failing if the target already exists."""
    if path.suffix.lower() != ".py":
        raise ValueError("Starter documents must use the .py extension")
    if template not in _TEMPLATES:
        raise ValueError("Unknown starter template")
    body = _TEMPLATES[template].format(color=normalize_hex(color))
    if source_format == "python":
        lines = []
        python = False
        for line in body.splitlines():
            if line == "@python":
                python = True
            elif python and line == "@end":
                python = False
            elif python:
                lines.append(line)
            else:
                lines.append("# " + line if line else "#")
        body = "\n".join(lines) + '\n\nif __name__ == "__main__":\n    scriptobello.run()\n'
    elif source_format != "dsl":
        raise ValueError("Starter format must be dsl or python")
    with path.open("x", encoding="utf-8", newline="\n") as file:
        file.write("import scriptobello\n\n" + body)
    return path.resolve()
