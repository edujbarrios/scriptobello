# ScriptoBello <img src="https://raw.githubusercontent.com/edujbarrios/scriptobello/main/src/scriptobello/assets/logo.png" align="right" width="90" alt="ScriptoBello logo">

**From Python to the web. One source, one command.**

[![PyPI](https://img.shields.io/pypi/v/scriptobello?logo=pypi&logoColor=white)](https://pypi.org/project/scriptobello/)
[![Python](https://img.shields.io/pypi/pyversions/scriptobello?logo=python&logoColor=white)](https://pypi.org/project/scriptobello/)
[![Quality checks](https://github.com/edujbarrios/scriptobello/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/edujbarrios/scriptobello/actions/workflows/ci.yml)
[![Vercel documentation](https://img.shields.io/badge/docs-Vercel-black?logo=vercel)](https://scriptobello.vercel.app)
[![Code license: MIT](https://img.shields.io/badge/code-MIT-blue)](https://github.com/edujbarrios/scriptobello/blob/main/LICENSE)

For humans and AI agents. ScriptoBello is an open-source, Python-native publishing library that combines Markdown, declarative components and real Python calculations. Turn a script into a responsive website, package documentation or a reproducible data report without maintaining a separate frontend.

[Documentation](https://scriptobello.vercel.app) · [Examples](https://github.com/edujbarrios/scriptobello/tree/main/examples) · [PyPI](https://pypi.org/project/scriptobello/) · [Contribute](https://github.com/edujbarrios/scriptobello/blob/main/CONTRIBUTING.md)

## Why ScriptoBello?

- **Keep content and computation together.** Write explanations next to the code that produces metrics, charts and data tables.
- **Publish Python projects faster.** Generate API documentation from signatures and docstrings, or build multi-page sites with navigation and search.
- **Stay lightweight.** The core uses the Python standard library, with optional Matplotlib integration. No frontend build chain required.
- **Own your output.** Preview locally, run a Python WSGI application, or export portable HTML. Built-in components adapt to small screens and light/dark themes.
- **Work with AI agents.** A machine-readable schema and source-only diagnostics help tools discover supported macros and validate documents.

## See it in action with an example

The same dataset drives sales metrics, charts and a downloadable CSV. This example works with the published PyPI package, not just the development branch.

**1. Install** (Python 3.11+)

```bash
pip install scriptobello
```

**2. Create `report.py`**

```python
import scriptobello

@title Studio analytics
@color #40E0D0
@hero Quarterly sales dashboard | Live calculations from one Python dataset.
@hero-style banner
@width wide
@copyright 2026 | Example Studio

@python
sales = [
    {"Month": "Jan", "Sales": 18, "Target": 20},
    {"Month": "Feb", "Sales": 26, "Target": 25},
    {"Month": "Mar", "Sales": 34, "Target": 30},
]
total = sum(row["Sales"] for row in sales)
goal = sum(row["Target"] for row in sales)
attainment = f"{total / goal:.0%}"
best = max(sales, key=lambda row: row["Sales"])["Month"]
@end

@section Performance overview
@columns 3
@metric total | Total sales | Units this quarter
@metric attainment | Target achieved | Sales / target
@metric best | Best month | Highest sales
@end

@grid spacious
@chart bar | sales | Month | Sales | Monthly sales
@chart donut | sales | Month | Sales | Sales share
@end
@chart-series line | sales | Month | Sales, Target | Sales vs target
@download-data sales.csv | sales | Download sales
@footer Built with ScriptoBello
```

![Rendered ScriptoBello dashboard with total sales, target attainment, best month, three charts and a CSV download](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/readme-quickstart-desktop.png)

**3. Run it yourself**

```bash
python -m scriptobello report.py
```

Open the local address printed in the terminal. The preview reloads as you save changes. Use `python -m scriptobello report.py --build --output site` to export the HTML and assets.

[Runnable example source](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_quickstart.py) · [Expanded dashboard](https://scriptobello.vercel.app/data/#one-file-quickstart) · [Dashboard source](https://github.com/edujbarrios/scriptobello/blob/main/examples/dashboard_quickstart.py)

## How it is built

```text
Python document + Markdown + macros
             |
       Parser / validation
             |
    Python namespace and data
             |
       HTML + CSS + SVG
             |
   Live preview / WSGI / export
```

| Layer | Responsibility |
| --- | --- |
| [Source and markup](https://github.com/edujbarrios/scriptobello/blob/main/src/scriptobello/source.py) | Parse document structure, page metadata, macros and source locations. |
| [Execution](https://github.com/edujbarrios/scriptobello/blob/main/src/scriptobello/execution.py) | Evaluate explicitly requested Python code and collect results in a shared namespace. |
| [Rendering](https://github.com/edujbarrios/scriptobello/blob/main/src/scriptobello/render.py) | Generate themed HTML, component layout, navigation and accessible charts. |
| [Preview and server](https://github.com/edujbarrios/scriptobello/blob/main/src/scriptobello/server.py) | Serve rendered documents with a Python WSGI app; the preview watches source changes. |
| [Static output](https://github.com/edujbarrios/scriptobello/blob/main/src/scriptobello/output.py) | Write portable HTML and assets to a directory. |

Direct macros are ScriptoBello syntax, not ordinary CPython syntax. For executable Python files, use the [native comment format](https://scriptobello.vercel.app/authoring/). Only execute documents and import packages you trust; a preview is not a security sandbox.

The official documentation itself is built with ScriptoBello and served on Vercel. Production uses the verified published library; development previews can contain unreleased features.

## Join the community

Contributions are welcome, whether you are fixing a typo, designing a component, adding a reproducible example or improving accessibility, performance and tests. You do not need to be an expert in web development to help.

- **Try it:** [browse the examples](https://github.com/edujbarrios/scriptobello/tree/main/examples) or build your own document.
- **Share feedback:** [report a bug or suggest a feature](https://github.com/edujbarrios/scriptobello/issues).
- **Contribute:** read the [contribution guide](https://github.com/edujbarrios/scriptobello/blob/main/CONTRIBUTING.md), then open a focused pull request.
- **Support the project:** star the repository if ScriptoBello is useful to you.

## Learn more

[Authoring](https://scriptobello.vercel.app/authoring/) · [API](https://scriptobello.vercel.app/api/) · [Deployment](https://scriptobello.vercel.app/publishing/) · [AI agents](https://scriptobello.vercel.app/agents/) · [Changelog](https://github.com/edujbarrios/scriptobello/blob/main/CHANGELOG.md)

ScriptoBello is in public beta. Unreleased improvements are tracked in the changelog.

Code: [MIT](https://github.com/edujbarrios/scriptobello/blob/main/LICENSE) · Documentation: [CC BY 4.0](https://github.com/edujbarrios/scriptobello/blob/main/LICENSE-CC-BY-4.0) · [Copyright © 2026 Eduardo Barrios](https://github.com/edujbarrios/scriptobello/blob/main/COPYRIGHT.md)
