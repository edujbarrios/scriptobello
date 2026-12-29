# ScriptoBello <img src="https://raw.githubusercontent.com/edujbarrios/scriptobello/main/src/scriptobello/assets/logo.png" align="right" width="110" alt="ScriptoBello logo">

**One Python file. One command. A website.**

For humans and AI agents. Turn a single `.py` file into a website, documentation site or data report. Write Markdown for content, Python for logic, simple macros for layout. No HTML templates, frontend frameworks or mandatory third-party runtime dependencies.

[Documentation](https://scriptobello.vercel.app) · [For AI agents](https://scriptobello.vercel.app/agents/) · [Live example](https://scriptobello.vercel.app/data/#one-file-quickstart) · [Changelog](https://github.com/edujbarrios/scriptobello/blob/main/CHANGELOG.md)

Python 3.11+ · [Available on PyPI](https://pypi.org/project/scriptobello/) · Early public beta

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

Open the address printed in your terminal. The local site reloads as you save changes, serving pages directly from Python without writing HTML files.

![Browser preview of the report with computed metrics, a bar chart, plus a dark theme](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/quickstart-dark.png)

[Light theme](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/quickstart-light.png) · [Mobile preview](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/quickstart-mobile.png) · [Runnable example](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_quickstart.py)

## What you can build

- **Websites:** responsive layouts, navigation, cards, automatic light/dark themes.
- **Documentation:** Markdown, syntax highlighting, search, section dates, footnotes, API references.
- **Data reports:** execute Python, display metrics, render charts, publish tables or downloadable data.

[Component gallery](https://scriptobello.vercel.app/authoring/) · [Chart gallery](https://scriptobello.vercel.app/data/#chart-gallery) · [Examples](https://github.com/edujbarrios/scriptobello/tree/main/examples)

## Deployment & automation

```bash
python -m scriptobello web.py --serve
python -m scriptobello --schema
python -m scriptobello web.py --diagnose
```

Serve a site from memory, discover the macro catalog or diagnose source without running document code. Choose static export when needed. Use direct macros with the ScriptoBello CLI, or native Python comments for valid CPython scripts. Run only trusted documents.

[Deployment guide](https://scriptobello.vercel.app/publishing/) · [Python API](https://scriptobello.vercel.app/api/) · [AI agent guide](https://scriptobello.vercel.app/agents/)

## Contributing

Contributions are welcome! Expect frequent improvements to features, UI, accessibility and performance, alongside bug fixes. Suggest features or report reproducible bugs in [GitHub Issues](https://github.com/edujbarrios/scriptobello/issues). Submit code or documentation changes through [pull requests](https://github.com/edujbarrios/scriptobello/pulls).

## Licenses

- **Source code:** [MIT](https://github.com/edujbarrios/scriptobello/blob/main/LICENSE).
- **Official documentation:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Copyright © 2026 Eduardo Barrios — ScriptoBello. See [copyright & license scope](https://github.com/edujbarrios/scriptobello/blob/main/COPYRIGHT.md), [terms of use (draft)](https://scriptobello.vercel.app/terms/) and [privacy notice (draft)](https://scriptobello.vercel.app/privacy/).
