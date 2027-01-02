# ScriptoBello <img src="https://raw.githubusercontent.com/edujbarrios/scriptobello/main/src/scriptobello/assets/logo.png" align="right" width="92" alt="ScriptoBello logo">

## Your Python work deserves a website.

**Turn a single Python file into a polished website, documentation site or data report — without building a separate frontend.**

ScriptoBello is Python-native web publishing for humans and AI agents. Write your explanation in Markdown, compute real values in Python, and use readable directives to display charts, metrics, tables and interactive documentation.

[![PyPI](https://img.shields.io/pypi/v/scriptobello?color=159e91)](https://pypi.org/project/scriptobello/)
[![Python](https://img.shields.io/pypi/pyversions/scriptobello)](https://pypi.org/project/scriptobello/)
[![Quality checks](https://github.com/edujbarrios/scriptobello/actions/workflows/ci.yml/badge.svg)](https://github.com/edujbarrios/scriptobello/actions/workflows/ci.yml)
[![MIT code](https://img.shields.io/badge/code-MIT-blue)](LICENSE)

**[Explore the live documentation](https://scriptobello.vercel.app)** · [Quickstart](#quickstart) · [Examples](https://github.com/edujbarrios/scriptobello/tree/main/examples) · [Release notes](CHANGELOG.md)

```bash
pip install scriptobello
```

**Python 3.11+ · No mandatory third-party runtime dependencies · Light and dark themes · Portable HTML**

## From your ideas to a real website

Imagine sharing a research result, a project update or a package tutorial as a well-designed page instead of a folder full of scripts and screenshots. ScriptoBello combines the story, the code and the data in one maintainable source.

<p align="center">
  <a href="https://scriptobello.vercel.app/data/"><img src="https://raw.githubusercontent.com/edujbarrios/scriptobello/v0.1.3/docs/images/project-atlas.png" width="640" alt="Actual ScriptoBello output: Project Atlas report with three computed KPIs, two charts, analysis and a deliverables table"></a>
</p>

<p align="center"><em>Project Atlas — a real browser capture from a self-contained fictional project report.</em><br><a href="examples/dashboard_quickstart.py">View the complete runnable source</a> · <a href="https://scriptobello.vercel.app/data/">Explore the live data and chart gallery</a></p>

## Quickstart

Create `report.py`:

```python
import scriptobello

@title My first report
@color #40E0D0
@hero Hello, Python! | A report made from one file.

@python
sales = [{"Month": "Jan", "Sales": 18}, {"Month": "Feb", "Sales": 26}]
total = sum(row["Sales"] for row in sales)
@end

## Results
@metric total | Total sales
@chart bar | sales | Month | Sales | Monthly sales
```

Run it:

```bash
python -m scriptobello report.py
```

Open the local address printed in the terminal. The KPI and chart are generated from your Python data. Edit the file and the preview reloads automatically.

That is the whole workflow: **install → write → preview → publish.** The `@` directives are interpreted by ScriptoBello, not CPython decorators. If you prefer a normal executable Python file, [native Python comment mode](https://scriptobello.vercel.app/start/#two-authoring-modes) is also supported.

Want a starter instead of typing the example? Use `scriptobello web.py --init --template website` and then `scriptobello web.py`. The current PyPI release also includes `docs` and `report` templates.

## What will you build?

| Use case | What you get | Try it |
| --- | --- | --- |
| **Documentation** | Multi-page navigation, searchable content, generated API reference and code examples. | [Authoring guide](https://scriptobello.vercel.app/authoring/) · [API](https://scriptobello.vercel.app/api/) |
| **Data reports** | Computed KPIs, dependency-free SVG charts, accessible data tables and CSV/JSON downloads. | [Chart gallery](https://scriptobello.vercel.app/data/) · [Project Atlas](examples/dashboard_quickstart.py) |
| **Websites & portfolios** | Branded heroes, flexible layouts, cards, galleries, FAQs and themes that adapt to mobile. | [Website example](examples/readme_website.py) · [Portfolio](examples/portfolio.py) |
| **AI-generated publications** | A machine-readable macro catalog, structured diagnostics and a source-only validation workflow. | [Agent guide](https://scriptobello.vercel.app/agents/) · [Schema JSON](https://scriptobello.vercel.app/schema.json) |

## Why choose ScriptoBello?

- **One source of truth.** Keep explanations, calculations and presentation together rather than manually copying values into slides or HTML.
- **An interface that is ready to use.** Responsive cards, metrics, charts, native disclosures, navigation and automatic theme colors are built in.
- **Your choice of output.** Preview in memory, serve through WSGI, export static HTML or share a portable ZIP — no separate Node.js build pipeline required.
- **Progressive enhancement.** Search and conveniences are available in interactive mode; choose script-free output for native HTML behavior.
- **Portable, inspectable and agent-friendly.** The public Python API, versioned schema and source diagnostics help humans and AI agents create consistent documents.

It is a toolkit for publishing read-only content and Python-backed snapshots, not a framework for arbitrary transactional web applications.

## Publish your way

```bash
# Preview locally and reload on save
scriptobello report.py

# Validate and export portable HTML
scriptobello report.py --build --strict --output _site

# Serve directly from Python
scriptobello report.py --serve

# Export a link-audited ZIP archive
scriptobello report.py --archive report.zip
```

The [official documentation](https://scriptobello.vercel.app) is itself a ScriptoBello document hosted with Python. Learn more in the [publishing guide](https://scriptobello.vercel.app/publishing/).

## How it works

<details>
<summary>Explore the Python architecture</summary>

![Architecture: document inputs, Python processing and WSGI or static publication outputs](docs/images/architecture.svg)

The library reads and validates the source, executes trusted document code in the CLI, renders a portable snapshot and optionally audits local links before publishing. The core is in [src/scriptobello](src/scriptobello/).

</details>

Only execute Python documents you trust. Source diagnostics and inspection do not execute document Python; rendering through the CLI does.

## Stable release and ongoing development

Install the published release from [PyPI](https://pypi.org/project/scriptobello/). The live documentation matches that release. The main branch may contain newer features, marked **Unreleased** in the [changelog](CHANGELOG.md); those changes are not necessarily available through pip yet. Try the development-only [explorable data table](examples/data_table.py) or [comparative KPI](examples/metric_change.py) from a source checkout.

## Contribute

ScriptoBello is an open-source beta, and real-world examples help shape its future. If you build something with it, share your experience or suggest a component.

- [Report an issue](https://github.com/edujbarrios/scriptobello/issues).
- [Browse the source and examples](https://github.com/edujbarrios/scriptobello).
- [Read the contributor guide](AGENTS.md) before opening a pull request.

If ScriptoBello makes sharing your Python work easier, consider [starring the repository](https://github.com/edujbarrios/scriptobello/stargazers).

## License

Code: [MIT](LICENSE) · Documentation: [CC BY 4.0](LICENSE-CC-BY-4.0) · [Copyright © 2026 Eduardo Barrios](COPYRIGHT.md)
