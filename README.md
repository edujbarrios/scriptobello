# ScriptoBello <img src="https://raw.githubusercontent.com/edujbarrios/scriptobello/main/src/scriptobello/assets/logo.png" align="right" width="110" alt="ScriptoBello logo">

**One Python file. One command. A website.**

For humans and AI agents. Build websites, documentation and data reports with Python, Markdown and publishing macros — no HTML templates, frontend framework or mandatory runtime dependencies.

[Documentation](https://scriptobello.vercel.app) · [For AI agents](https://scriptobello.vercel.app/agents/) · [Live example](https://scriptobello.vercel.app/data/#one-file-quickstart) · [Changelog](https://github.com/edujbarrios/scriptobello/blob/main/CHANGELOG.md)

Python 3.11+ · [PyPI package](https://pypi.org/project/scriptobello/) · Early public beta.

## Quickstart

**1. Install**

```bash
pip install scriptobello
```

**2. Create `web.py`**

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

**3. Run**

```bash
python -m scriptobello web.py
```

Open the local address printed in the terminal. Save changes to reload the site in memory. No generated HTML files are needed.

![Real browser preview of the example: a themed website with two sections, computed metrics and a bar chart](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/quickstart-dark.png)

[Light theme](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/quickstart-light.png) · [Mobile preview](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/quickstart-mobile.png) · [Runnable example](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_quickstart.py)

## What you can build

- **Websites** — responsive layouts, navigation, cards and automatic dark/light themes.
- **Documentation** — Markdown, highlighted code, search, section dates, footnotes and API references.
- **Data reports** — run Python, display metrics and tables, create charts and export data.

[Component gallery](https://scriptobello.vercel.app/authoring/) · [Chart gallery](https://scriptobello.vercel.app/data/#chart-gallery) · [Examples](https://github.com/edujbarrios/scriptobello/tree/main/examples)

## Publish and automate

```bash
python -m scriptobello web.py --serve
python -m scriptobello --schema
python -m scriptobello web.py --diagnose
```

Serve in memory, discover macros or inspect source without executing it. Optional static export and native Python comment mode are also supported. Direct macros run with ScriptoBello, not CPython. Only execute trusted documents.

[Deployment guide](https://scriptobello.vercel.app/publishing/) · [Python API](https://scriptobello.vercel.app/api/) · [AI agent guide](https://scriptobello.vercel.app/agents/)

## Contributing

Contributions are welcome! This early-stage project is actively evolving through improvements to functionality, UI, accessibility, performance and bug fixes. Expect frequent updates. Share ideas and reproducible bugs in [GitHub Issues](https://github.com/edujbarrios/scriptobello/issues), or contribute through [pull requests](https://github.com/edujbarrios/scriptobello/pulls).

## Licenses

- **Source code:** [MIT](https://github.com/edujbarrios/scriptobello/blob/main/LICENSE).
- **Official documentation:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Copyright © 2026 Eduardo Barrios — ScriptoBello. See [copyright and license scope](https://github.com/edujbarrios/scriptobello/blob/main/COPYRIGHT.md), [terms of use (draft)](https://scriptobello.vercel.app/terms/) and [privacy notice (draft)](https://scriptobello.vercel.app/privacy/).
