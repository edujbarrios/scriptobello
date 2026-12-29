<p align="center">
  <img src="src/scriptobello/assets/logo.png" width="100" alt="ScriptoBello logo">
</p>

# ScriptoBello

**One Python file. One command. A website.**

Create websites, technical documentation and reproducible data reports from a single `.py` document. Write Markdown, macros and Python together; ScriptoBello generates responsive, portable HTML with automatic light/dark themes, syntax highlighting and navigation.

[Live documentation](https://scriptobello.vercel.app) · [Chart gallery](https://scriptobello.vercel.app/data/#chart-gallery) · [Changelog](CHANGELOG.md)

> **Development preview:** ScriptoBello has not yet been published to PyPI. Use an editable checkout.

## Quickstart

Install from the repository:

```bash
pip install -e .
```

Write `web.py`:

```python
import scriptobello

@title Studio Bello
@color #8B5CF6
@hero Make your ideas visible

A small studio for curious people building things with Python.

@button Explore our work | https://example.com/

@columns 3
@card Create
Turn an idea into a website with simple, readable markup.
@end

@card Document
Share guides, examples and reference material.
@end

@card Publish
Export self-contained HTML and host it anywhere.
@end
@end

@footer Built with ScriptoBello
```

Run it with live preview (no generated HTML files):

```bash
scriptobello web.py
```

![Website generated from the single Python document](docs/images/website-dark.png)

<details>
<summary>Light and mobile previews</summary>

![Light theme preview](docs/images/website-light.png)

<img src="docs/images/website-mobile.png" alt="Mobile preview" width="300">

</details>

## Python-powered reports and charts

Execute Python, display its output and generate charts from data. No additional plotting dependency is needed for native charts.

```python
import scriptobello

@title Sales report
@color #40E0D0
@hero A report from one file

@exec analysis | Prepare the data
sales = [
    {"Month": "Jan", "Sales": 18},
    {"Month": "Feb", "Sales": 26},
    {"Month": "Mar", "Sales": 34},
    {"Month": "Apr", "Sales": 29},
]
total = sum(row["Sales"] for row in sales)
print(f"Total sales: {total}")
@end

@metric total | Total sales
@chart bar | sales | Month | Sales | Monthly sales
@chart line | sales | Month | Sales | Sales trend
@chart donut | sales | Month | Sales | Sales by month
```

<details>
<summary>Generated report (real browser screenshot)</summary>

<img src="docs/images/charts.png" alt="Report with executed Python, bar, line and donut charts" width="720">

</details>

[See the chart gallery, including area charts and multi-series comparisons](https://scriptobello.vercel.app/data/#chart-gallery).

## Documentation from real code

Generate signatures and docstrings directly from an imported Python library:

```python
import scriptobello
import demo_api

@title Demo API
@color #0D9488

@page Home | /
@hero A small Python library
Bring your project's source code and documentation together.
@button Browse the API | /reference/

@page API reference | /reference/
@hero API reference

Reference generated directly from a Python module.

@autodoc demo_api
```

![Generated Python API reference](docs/images/api-reference.png)

The demo module is included in [examples/](examples/). Your own package can be imported instead.

## What you get

- One primary Python document: Markdown, macros, executable cells, layouts, [file trees and HTTP API documentation](https://scriptobello.vercel.app/authoring/#technical-documentation-components), [code diffs, split panels and property lists](https://scriptobello.vercel.app/authoring/#split-layouts-properties-and-code-diffs).
- Automatic light and dark palettes from one HEX color, [responsive grids, link cards, profiles, timelines and FAQs](https://scriptobello.vercel.app/authoring/#responsive-ui-components), wide layouts and documentation navigation.
- Native charts (including multi-series), captioned tables, metrics, optional Matplotlib figures, and [CSV/JSON downloads](https://scriptobello.vercel.app/data/#download-the-example-data).
- Direct Python serving (WSGI), live preview, non-executing document inspection, link validation and optional static/ZIP export. No mandatory runtime dependencies or Node/npm setup.

## Publish directly from Python

```bash
python -m scriptobello web.py --serve
```

Both live preview and Python serving run entirely in memory. No generated HTML files or output folder needed. For Vercel or a production WSGI server, import ScriptoBello and expose `app = scriptobello.create_app("web.py", execute=True)`.

The [official site](https://scriptobello.vercel.app) uses the Python runtime. [Deployment guide](https://scriptobello.vercel.app/publishing/#deploy-a-python-app-to-vercel). The Python app includes branded error pages and optional private ETag revalidation. Only execute trusted documents.

Static export is still available:

```bash
scriptobello web.py --build --strict --output public
scriptobello web.py --archive site.zip
```

Deploy the generated HTML on any static host. Use `@runtime static` to omit every browser script. Direct macros use the ScriptoBello CLI; [native Python comment mode](docs/guide.md#alternative-native-python-comments) supports ordinary executable Python files. Execute only trusted documents.

[User guide](docs/guide.md) · [Complete macro reference](https://scriptobello.vercel.app/authoring/) · [Python API](https://scriptobello.vercel.app/api/) · [All examples](examples/)

## Built with ScriptoBello

The [official documentation](https://scriptobello.vercel.app) is generated from [one standalone Python document](website/scriptobello_web.py).

![Official documentation](docs/images/official-home-dark.png)

All quality checks use Python. Run `python -m unittest discover -s tests -v` after installing the editable package. [Release checklist](RELEASING.md).

---

**Copyright © 2026 Eduardo Barrios — ScriptoBello.** All rights reserved pending final license. [Copyright](COPYRIGHT.md) · [Terms (draft)](website/content/terms.md) · [Privacy (draft)](website/content/privacy.md)
