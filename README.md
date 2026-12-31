# ScriptoBello <img src="https://raw.githubusercontent.com/edujbarrios/scriptobello/main/src/scriptobello/assets/logo.png" align="right" width="90" alt="ScriptoBello logo">

**One Python file. One command. A website.**

Python-native web publishing for humans and AI agents. Turn Python data, Markdown and declarative UI components into responsive websites, documentation and visual reports — without maintaining a separate frontend project.

[![PyPI](https://img.shields.io/pypi/v/scriptobello)](https://pypi.org/project/scriptobello/)
[![Python](https://img.shields.io/pypi/pyversions/scriptobello)](https://pypi.org/project/scriptobello/)
[![Vercel](https://img.shields.io/badge/docs-Vercel-black?logo=vercel)](https://scriptobello.vercel.app)
[![Code license](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/edujbarrios/scriptobello)](https://github.com/edujbarrios/scriptobello/stargazers)
[![Issues](https://img.shields.io/github/issues/edujbarrios/scriptobello)](https://github.com/edujbarrios/scriptobello/issues)

[Documentation](https://scriptobello.vercel.app) · [Examples](examples/) · [PyPI](https://pypi.org/project/scriptobello/) · [Changelog](CHANGELOG.md)

## Why ScriptoBello?

- **Stay in Python.** Combine real computations with Markdown and declarative components in a single document.
- **Start small.** Python 3.11+ and no mandatory third-party runtime dependencies. No Node.js build pipeline required.
- **Publish more than prose.** Compose metrics, charts, tables, cards, tabs, FAQs and multi-page documentation with responsive layouts and adaptive themes.
- **Own your output.** Preview locally, serve from memory with WSGI, or export portable HTML and ZIP archives.
- **Build for humans and agents.** A versioned authoring schema, structured diagnostics and source inspection make the format discoverable and easier to validate.
- **Choose your runtime.** Interactive pages provide conveniences such as search; script-free output is available when you need native HTML behavior without browser JavaScript.

Use it for research reports, project documentation, internal dashboards, tutorials, portfolios or agent-generated publications. It is a publishing toolkit, not a replacement for every general-purpose web application framework.

## Quickstart

Install the published package:

```bash
pip install scriptobello
```

Create `report.py` using ScriptoBello's direct document syntax (the `@` directives are interpreted by ScriptoBello, not ordinary Python decorators):

```python
import scriptobello

@title Studio report
@color #40E0D0
@copyright 2026 | Example Studio
@hero A quarter in numbers | Sales and performance at a glance.
@hero-style banner
@width wide

@python
sales = [
    {"Month": "Jan", "Sales": 18, "Target": 20},
    {"Month": "Feb", "Sales": 26, "Target": 25},
    {"Month": "Mar", "Sales": 34, "Target": 30},
]
total = sum(row["Sales"] for row in sales)
best = max(sales, key=lambda row: row["Sales"])["Month"]
attainment = f"{total / sum(row['Target'] for row in sales):.0%}"
@end

@section Quarterly results
Sales grew throughout the quarter.

@columns 3
@metric total | Total sales
@metric best | Best month
@metric attainment | Target attainment
@end

@grid spacious
@chart bar | sales | Month | Sales | Monthly sales
@chart donut | sales | Month | Sales | Sales share
@end

@chart-series line | sales | Month | Sales, Target | Sales vs target
@footer Built with ScriptoBello
```

Run it:

```bash
python -m scriptobello report.py
```

Open the local address printed in your terminal. Edit the source and preview changes with automatic reload.

![Dashboard preview from the previous quickstart, showing metrics and three charts](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/readme-quickstart-desktop.png)

*Existing dashboard preview; the example above adds a third metric for target attainment.*

[Live dashboard](https://scriptobello.vercel.app/data/#one-file-quickstart) · [Expanded dashboard source](examples/dashboard_quickstart.py)

## How it works

```text
Python + Markdown + @directives
              |
      Source parser / document model
              |
      Trusted Python execution (CLI)
              |
      HTML renderer + theme + components
              |
      +-------+--------+
      |                |
  In-memory WSGI    Static HTML / ZIP
```

ScriptoBello is implemented in Python. Its core lives in [src/scriptobello](src/scriptobello/).

| Layer | Responsibility |
| --- | --- |
| [Source](src/scriptobello/source.py) | Reads and validates direct DSL or native Python documents. |
| [Execution](src/scriptobello/execution.py) | Executes trusted document code and makes computed values available to components. |
| [Rendering](src/scriptobello/render.py) | Converts document structure and data into HTML pages. |
| [Theme](src/scriptobello/theme.py) | Generates semantic colors from a brand color. |
| [Preview](src/scriptobello/preview.py) and [server](src/scriptobello/server.py) | Local reload and in-memory WSGI serving. |
| [Output](src/scriptobello/output.py) and [audit](src/scriptobello/audit.py) | Static publishing and local link validation. |
| [Agents](src/scriptobello/agents.py) | Machine-readable schema and diagnostics. |

The CLI executes trusted Python documents. Source-only inspection and diagnostics do not execute document Python. Never run untrusted documents as code.

## Publish your way

```bash
# Preview locally
scriptobello report.py

# Validate and build portable HTML
scriptobello report.py --build --strict --output _site

# Serve directly from Python
scriptobello report.py --serve

# Export a link-audited archive
scriptobello report.py --archive report.zip
```

The official documentation is hosted on Vercel using Python. See the [publishing guide](https://scriptobello.vercel.app/publishing/) for deployment options.

## Explore the toolkit

| For | Start here |
| --- | --- |
| Writers and developers | [Authoring guide](https://scriptobello.vercel.app/authoring/) |
| Data practitioners | [Charts and dashboards](https://scriptobello.vercel.app/data/) |
| AI agents | [Agent resources](https://scriptobello.vercel.app/agents/) |
| Contributors | [Examples](examples/) and [changelog](CHANGELOG.md) |

The main branch also contains upcoming UI improvements, including spotlight heroes, comparison tables, glossaries, responsive highlights and refined mobile navigation. See the Unreleased section of the changelog; these features may not yet be available on PyPI.

## Contribute

ScriptoBello is an open-source beta. Help shape its component library, accessibility, documentation and publishing workflow.

```bash
git clone https://github.com/edujbarrios/scriptobello.git
cd scriptobello
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m scriptobello examples/dashboard_quickstart.py --check
```

On Windows, activate the environment with `.venv\\Scripts\\activate` in Command Prompt.

- Report bugs with a minimal document, expected behavior and your Python version.
- Propose UI components, accessibility improvements or new examples through [issues](https://github.com/edujbarrios/scriptobello/issues).
- Fork the repository, make a focused change, add regression coverage where appropriate and open a [pull request](https://github.com/edujbarrios/scriptobello/pulls).

Not sure where to start? Share a document you built, improve an example, or suggest a component that would make Python publishing easier. If the project helps you, consider starring it on GitHub.

## License

Code: [MIT](LICENSE) · Documentation: [CC BY 4.0](LICENSE-CC-BY-4.0) · [Copyright © 2026 Eduardo Barrios](COPYRIGHT.md)
