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

Build a complete project report website with a hero, computed KPIs, charts, Markdown analysis, a deliverables table and conclusions. The fictional Project Atlas dataset is included so the example is self-contained.

Create `report.py` using ScriptoBello's direct document syntax (the `@` directives are interpreted by ScriptoBello, not ordinary Python decorators):

```python
import scriptobello

@title Project Atlas
@color #40E0D0
@hero Project Atlas | Final report · Website redesign · Completed
@hero-style banner
@width wide

@python
milestones = [
    {"Phase": "Discovery", "Planned": 10, "Actual": 10},
    {"Phase": "Design", "Planned": 20, "Actual": 18},
    {"Phase": "Build", "Planned": 30, "Actual": 28},
    {"Phase": "Launch", "Planned": 10, "Actual": 9},
]
planned = sum(row["Planned"] for row in milestones)
actual = sum(row["Actual"] for row in milestones)
completed = f"{len(milestones)}/{len(milestones)}"
duration = f"{actual} days"
saving = f"{1 - actual / planned:.0%}"
@end

@section Executive summary
**Project Atlas** is a fictional example of a completed website
redesign. The objective was to simplify navigation, improve the
mobile experience and deliver a maintainable publishing workflow.

@columns 3
@metric completed | Milestones delivered
@metric duration | Total phase duration
@metric saving | Time saved vs plan
@end

@section Delivery results
@grid spacious
@chart-series grouped-bar | milestones | Phase | Planned, Actual | Planned vs actual days
@chart donut | milestones | Phase | Actual | Effort by phase
@end

@section Analysis and conclusions
The project completed all four milestones in **65 phase-days**,
compared with 70 planned. This represents a saving of five days
(approximately 7%).

### What worked well

- Discovery established a clear scope before implementation.
- Design and development finished ahead of their estimates.
- Launch was completed in nine days instead of ten.

### Lessons learned

The build phase accounted for the largest share of total effort.
Future projects should reserve sufficient time for integration
and accessibility testing.

> The delivery figures describe schedule performance, not user
> satisfaction or business impact. Those require separate evidence.

@section Deliverables and next steps

| Deliverable | Status |
| --- | --- |
| Responsive website | Completed |
| Design system | Completed |
| Publishing documentation | Completed |

**Next step:** collect post-launch feedback and measure usability
before planning the next iteration.

@footer Project Atlas · Final project report
```

Run it:

```bash
python -m scriptobello report.py
```

Open the local address printed in your terminal. Edit the source and preview changes with automatic reload.

[Exact quickstart source](examples/dashboard_quickstart.py)

The report is a navigable web page, not just a chart dashboard. `@python` computes the metrics, `@section` organizes the page, and ordinary Markdown renders headings, paragraphs, lists, quotations and tables. The same source can be served locally or exported as HTML.

A refreshed browser screenshot is pending; the old dashboard capture has been removed from this section to avoid showing unrelated results.

## How it works

![ScriptoBello architecture: authoring inputs, processing pipeline and WSGI or static publication outputs](docs/images/architecture.svg)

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
