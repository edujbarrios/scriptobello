# ScriptoBello <img src="https://raw.githubusercontent.com/edujbarrios/scriptobello/main/src/scriptobello/assets/logo.png" align="right" width="110" alt="ScriptoBello logo">

**One Python file. One command. A website.**

For humans and AI agents.

Create websites, documentation and data reports by combining Python, Markdown and simple publishing macros in a single `.py` file. No HTML templates, frontend framework or mandatory third-party runtime dependencies.

[Documentation](https://scriptobello.vercel.app) · [For AI agents](https://scriptobello.vercel.app/agents/) · [Live example](https://scriptobello.vercel.app/data/#one-file-quickstart) · [Changelog](https://github.com/edujbarrios/scriptobello/blob/main/CHANGELOG.md)

> Early public beta. Requires Python 3.11+. [PyPI package](https://pypi.org/project/scriptobello/).

## Quickstart

Install from PyPI:

```bash
pip install scriptobello
```

Save the following as `web.py`:

```python
import scriptobello

@title Studio report
@color #40E0D0
@hero A quarter in numbers | A report for humans and AI agents.
@hero-style banner
@heading-links on
@toc-depth 2

@python
sales = [
    {"Month": "Jan", "Sales": 18},
    {"Month": "Feb", "Sales": 26},
    {"Month": "Mar", "Sales": 34},
]
total = sum(row["Sales"] for row in sales)
best = max(row["Sales"] for row in sales)
@end

@section Overview
A simple report using **Markdown** and real Python data.

@columns 2
@metric total | Total sales
@metric best | Best month | March
@end

@section Monthly activity
@chart bar | sales | Month | Sales | Quarterly sales

@footer Built with ScriptoBello
```

Run it:

```bash
python -m scriptobello web.py
```

Open the local address printed in the terminal. ScriptoBello runs your Python, renders the page, and automatically refreshes when you save the file. No generated HTML files are needed.

![Real browser preview of the example: a themed website with two sections, computed metrics and a bar chart](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/quickstart-dark.png)

[Light theme](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/quickstart-light.png) · [Mobile preview](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/quickstart-mobile.png) · [Runnable example](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_quickstart.py)

## What can you build?

- **Websites:** responsive layouts, cards, buttons, images, flexible page headers, sections and automatic navigation.
- **Documentation:** Markdown, syntax-highlighted code, built-in search, section dates, footnotes, permanent section links, breadcrumbs and API references from Python docstrings.
- **Data reports:** execute Python, display metrics and tables, create native charts (including stacked and percentage charts) and export data.
- **Themes:** choose one HEX color; get automatic palettes, dark mode by default and a light-mode toggle.

See the [component gallery](https://scriptobello.vercel.app/authoring/) and [chart gallery](https://scriptobello.vercel.app/data/#chart-gallery).

## For humans and AI agents

Discover the available macros and inspect a document without executing it:

```bash
python -m scriptobello --schema
python -m scriptobello web.py --diagnose
```

The JSON catalog exposes supported macro names, examples and public Python signatures. Source diagnostics return structured errors and metadata. Review generated documents before running execution-based checks.

[Agent guide](https://scriptobello.vercel.app/agents/) · [llms.txt](https://scriptobello.vercel.app/llms.txt) · [JSON schema](https://scriptobello.vercel.app/schema.json)

## Publish

Serve directly from Python:

```bash
python -m scriptobello web.py --serve
```

Use `scriptobello.create_app("web.py", execute=True)` with a production WSGI host, or optionally export static HTML with `--build`. The [official website](https://scriptobello.vercel.app) runs on ScriptoBello itself, deployed on Vercel.

Direct macros are ScriptoBello syntax inside a `.py` document; run them with the ScriptoBello command. [Native Python mode](https://github.com/edujbarrios/scriptobello/blob/main/docs/guide.md#alternative-native-python-comments) is also supported. Only run trusted documents.

[Deployment guide](https://scriptobello.vercel.app/publishing/) · [Python API](https://scriptobello.vercel.app/api/) · [All examples](https://github.com/edujbarrios/scriptobello/tree/main/examples)

## Contributing

Contributions are welcome! ScriptoBello is an early-stage, continually expanding project. Current development focuses on functionality, UI and accessibility, performance, and fixes for bugs identified by the creator and community. Expect frequent new versions and patches as the library evolves.

Share ideas, report reproducible bugs or submit improvements via [GitHub Issues](https://github.com/edujbarrios/scriptobello/issues) and [pull requests](https://github.com/edujbarrios/scriptobello/pulls). Please do not include sensitive data in reports.

## Licenses

- **Source code:** [MIT](https://github.com/edujbarrios/scriptobello/blob/main/LICENSE).
- **Official documentation:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Copyright © 2026 Eduardo Barrios — ScriptoBello. See [copyright and license scope](https://github.com/edujbarrios/scriptobello/blob/main/COPYRIGHT.md), [terms of use (draft)](https://scriptobello.vercel.app/terms/) and [privacy notice (draft)](https://scriptobello.vercel.app/privacy/).
