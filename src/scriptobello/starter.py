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
@hero-style banner
@hero Results | A compact report from one Python dataset.
@width wide

@python
records = [{{"Month": "January", "Value": 120}},
           {{"Month": "February", "Value": 185}}]
total = sum(row["Value"] for row in records)
current = records[-1]["Value"]
previous = records[-2]["Value"]
@end

@section Overview
@columns 2
@metric total | Total
@metric-change current | previous | Latest month | Previous month
@end

@section Results
@chart bar | records | Month | Value | Monthly results
@data-table records | Source data

@footer Made with ScriptoBello
""",
    "portfolio": """@title My portfolio
@color {color}
@page Home | /
@toc off
@hero-style spotlight
@hero-kicker Portfolio
@hero-action Explore my work | /work/
@hero Your name | A short introduction to what you create.

@section About me

Describe your interests, skills and the kind of work you do.

@page Selected work | /work/
@hero Selected work | A few projects and what you learned.
@hero-size compact

@grid spacious
@card Project one
Explain the problem, your approach and the outcome.
@end
@card Project two
Describe the idea, your contribution and the lessons learned.
@end
@end

@button Back to home | /
@footer Made with ScriptoBello
""",
    "dashboard": """@title Delivery dashboard
@color {color}
@width wide
@toc off
@hero-size compact
@hero Delivery dashboard | Weekly shipments against plan for a fictional store.

@python
weeks = [
    {{"Week": "W1", "Shipped": 84, "Plan": 90}},
    {{"Week": "W2", "Shipped": 96, "Plan": 95}},
    {{"Week": "W3", "Shipped": 100, "Plan": 105}},
    {{"Week": "W4", "Shipped": 120, "Plan": 110}},
]
total = sum(row["Shipped"] for row in weeks)
goal = sum(row["Plan"] for row in weeks)
latest = weeks[-1]["Shipped"]
previous = weeks[-2]["Shipped"]
@end

@columns 2
@metric total | Shipments | All weeks
@metric-change latest | previous | Latest week | Previous week
@end
@metric-goal total | goal | Shipment target

@section Weekly performance
@chart-series bar | weeks | Week | Shipped, Plan | Shipments against plan
@data-table weeks | Weekly shipments | Week, Shipped, Plan
@download-data shipments.csv | weeks | Download all weeks as CSV
""",
}

STARTER_TEMPLATES = tuple(_TEMPLATES)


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
