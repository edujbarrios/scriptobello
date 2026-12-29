<p align="center">
  <img src="src/scriptobello/assets/logo.png" width="88" alt="ScriptoBello logo">
</p>

# ScriptoBello

**One Python file. One command. A website.**

Create websites, documentation and data reports by combining Python, Markdown and simple publishing macros in a single `.py` file. No HTML templates, frontend framework or mandatory third-party runtime dependencies.

[Documentation](https://scriptobello.vercel.app) · [Live example](https://scriptobello.vercel.app/data/#one-file-quickstart) · [Changelog](CHANGELOG.md)

> Development preview: not yet on PyPI. Requires Python 3.11+.

## Quickstart

Install from a local checkout:

```bash
pip install -e .
```

Save the following as `web.py`:

```python
import scriptobello

@title Studio report
@color #40E0D0
@hero A quarter in numbers | A tiny website powered by Python.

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

![Real browser preview of the example: a themed website with two sections, computed metrics and a bar chart](docs/images/quickstart-dark.png)

[Light theme](docs/images/quickstart-light.png) · [Mobile preview](docs/images/quickstart-mobile.png) · [Runnable example](examples/readme_quickstart.py)

## What can you build?

- **Websites:** responsive layouts, cards, buttons, images, flexible page headers, sections and automatic navigation.
- **Documentation:** Markdown, syntax-highlighted code, built-in search, section dates, footnotes, permanent section links, breadcrumbs and API references from Python docstrings.
- **Data reports:** execute Python, display metrics and tables, create native charts (including stacked and percentage charts) and export data.
- **Themes:** choose one HEX color; get automatic palettes, dark mode by default and a light-mode toggle.

See the [component gallery](https://scriptobello.vercel.app/authoring/) and [chart gallery](https://scriptobello.vercel.app/data/#chart-gallery).

## Publish

Serve directly from Python:

```bash
python -m scriptobello web.py --serve
```

Use `scriptobello.create_app("web.py", execute=True)` with a production WSGI host, or optionally export static HTML with `--build`. The [official website](https://scriptobello.vercel.app) runs on ScriptoBello itself, deployed on Vercel.

Direct macros are ScriptoBello syntax inside a `.py` document; run them with the ScriptoBello command. [Native Python mode](docs/guide.md#alternative-native-python-comments) is also supported. Only run trusted documents.

[Deployment guide](https://scriptobello.vercel.app/publishing/) · [Python API](https://scriptobello.vercel.app/api/) · [All examples](examples/) · [Release checklist](RELEASING.md)

---

Copyright © 2026 Eduardo Barrios — ScriptoBello. All rights reserved pending final license. [Copyright](COPYRIGHT.md) · [Terms (draft)](website/content/terms.md) · [Privacy (draft)](website/content/privacy.md)
