<p align="center">
  <img src="src/scriptobello/assets/logo.png" width="116" alt="ScriptoBello logo">
</p>

# ScriptoBello

**Write Python. Publish the web.**

Create beautiful websites, package documentation and reproducible reports from a single `.py` document. Write readable macros, Markdown and real Python code, then generate responsive HTML with one command.

**Python 3.11+ · No mandatory runtime dependencies · Dark-first · Static HTML**

[Quickstart](#quickstart) · [Examples](#examples) · [Components](#components) · [Build and publish](#build-and-publish) · [Live docs](https://scriptobello.vercel.app) · [Changelog](CHANGELOG.md)

> **Development preview:** The package is still private and has not been published to PyPI. Use the editable installation below. [View the live documentation](https://scriptobello.vercel.app).

## Quickstart

**1. Install** from the local checkout:

```bash
pip install -e .
```

**2. Write** a file called `web.py`:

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

**3. Run** the website:

```bash
scriptobello web.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Editing the document automatically reloads the preview.

![Website generated from the Python example](docs/images/website-dark.png)

<details>
<summary>Light mode and mobile preview</summary>

![The same website in light mode](docs/images/website-light.png)

<img src="docs/images/website-mobile.png" alt="Mobile website preview" width="300">

</details>

Prefer a starter? Run `scriptobello web.py --init --template website --color "#40E0D0"`. Templates: website, docs and report.

> Direct macros and prose use ScriptoBello's own document syntax. Run a direct `.py` document with the CLI or `python -m scriptobello web.py`. For standard Python files executable with `python web.py`, use [native Python mode](docs/guide.md#alternative-native-python-comments).

## Why ScriptoBello?

- **One source of truth:** code, narrative and layout in a Python document.
- **Documentation from real code:** API signatures, type hints, docstrings, methods and properties.
- **Design from one color:** responsive layout, generated dark/light palettes, local search and code highlighting.
- **Python data:** turn variables, records and optional Matplotlib charts into reports.
- **Simple publishing:** portable static HTML, no server or JavaScript framework required for visitors.

Inspired by literate publishing and tools like Quarto and Great Docs, with a Python-first authoring approach.

## Examples

### Package documentation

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

![Generated API reference from an imported module](docs/images/api-reference.png)

[Run the example](examples/readme_docs.py) · [API guide](https://scriptobello.vercel.app/data/)

### Data report

Install optional chart support with `pip install -e ".[plots]"`.

```python
import matplotlib.pyplot as plt

@title Monthly report
@color #D97706
@hero A quarter of growth

A reproducible report generated from Python data.

@python
months = ["January", "February", "March"]
sales = [120, 185, 240]
records = [{"Month": m, "Sales": s} for m, s in zip(months, sales)]

fig, ax = plt.subplots(figsize=(4.5, 2.5), layout="constrained")
bars = ax.bar(months, sales, color="#D97706")
ax.bar_label(bars, padding=3)
ax.set_ylim(0, 280)
ax.set_ylabel("Sales")
ax.spines[["top", "right"]].set_visible(False)
@end

@columns 2
@card Monthly totals
@table records
@end

@card Sales trend
@plot fig | Sales increased across the quarter.
@end
@end

@callout note | The table and chart share the same Python data.
```

![Generated report with a real Python data table and chart](docs/images/data-report.png)

[Example source](examples/readme_report.py) · [Scientific graphics](docs/guide.md#scientific-graphics)

### Dashboard and Spanish interface

````python
import scriptobello

@title Studio Analytics
@language es
@color #3B82F6
@hero Indicadores del proyecto

Un pequeño panel generado a partir de datos de Python.

@python
completed = 18
total = 24
progress = f"{completed / total:.0%}"
@end

@columns 3
@metric completed | Completadas
@metric total | Tareas totales
@metric progress | Progreso | Del proyecto
@end

@section Metodología
@details ¿Cómo se calcula el progreso?

```python
progress = f"{completed / total:.0%}"
```

El porcentaje se actualiza al cambiar los datos.
@end

@callout tip | Puedes copiar el código directamente.
````

![Generated dashboard with Spanish controls and metrics](docs/images/advanced.png)

[Example source](examples/readme_advanced.py)

### Tabs, step-by-step guides and progress

````python
import scriptobello

@title ScriptoBello components
@logo scriptobello
@color #40E0D0
@hero Your first release

@python
completed = 3
total = 4
@end

@progress completed | total | Release readiness

@section Installation

@tabs Installation commands
@tab Development
```bash
pip install -e .
```
@end
@tab Validate
```bash
scriptobello web.py --check-links
```
@end
@end

@section Publish your project

@steps Publishing steps
@step Write
Create a Python document with your content.
@end
@step Preview
Check your site in the browser.
@end
@step Publish
Export HTML with the strict build command.
@end
@end
````

![Generated component gallery with progress, accessible tabs and ordered steps](docs/images/components.png)

[Example source](examples/components.py) · [Try the live gallery](https://scriptobello.vercel.app/authoring/#live-component-gallery). The 75% shown is example data, not ScriptoBello's actual release status.

### Executable Python reports

Show real Python calculations and their captured output with `@exec`. This example also renders a calculated value, generated Markdown and structured alerts, without requiring browser scripts.

```python
import scriptobello

@title Executable report
@color #40E0D0
@runtime static
@hero A report that runs | From Python calculations to readable documentation
@lead Run your analysis at build time and share the output as ordinary HTML.
@badge success | Reproducible example

@section Calculate the result

@exec analysis | Calculate the average
from statistics import mean

scores = [82, 91, 94, 97]
average = mean(scores)
print(f"Mean score: {average:.1f}")
@end

@result average | Average score

@python
summary = f"**Summary:** {len(scores)} observations were included."
@end
@markdown summary

@admonition tip | Why is this reproducible?
The code runs exactly once in document order. The resulting page works without Python or JavaScript in the browser.

- Inputs
  - Four example scores
- Output
  1. Mean score
  2. A published report
@end

> [!NOTE]
> The numbers are illustrative, not real project measurements.

@definition Build-time | Python runs when the site is generated.

@section Inspect a second cell
@exec followup | Reuse the earlier calculation
print(f"Maximum: {max(scores)}")
@end
```

[Example source](examples/executed_report.py) · [Try the live execution example](https://scriptobello.vercel.app/data/#live-execution-example).

## Components

| Write | Get |
| --- | --- |
| `@title`, `@hero`, Markdown | A styled page |
| `@page` | Navigation, local search and nested pages |
| `@color #40E0D0`, `@logo` | Site identity, light/dark themes and favicon |
| `@theme dark`, `@runtime static` | Choose the initial theme or generate script-free HTML |
| `@columns`, `@card`, `@gallery`, `@image` | Responsive layouts |
| `@tabs`, `@tab`, `@steps`, `@step`, `@details` | Tabbed content, ordered guides and expandable sections |
| `@metric`, `@progress`, `@table`, `@plot` | Python data visualizations |
| `@autodoc`, `@autodoc-package` | Generated API documentation |
| `@code`, `@code-file`, `@include` | Inert code and Markdown fragments |
| `@exec`, `@result`, `@markdown` | Build-time Python output and generated Markdown |
| `@lead`, `@admonition`, `@badge`, `@quote`, `@definition` | Rich semantic content |
| `@download-source` | Opt-in source document downloads |
| `@copyright`, `@terms`, `@privacy` | Legal footer links |
| `@base-url`, `@page-description`, `@robots` | Publication metadata and search indexing controls |

Try `scriptobello examples/components.py` for the [new component gallery](https://scriptobello.vercel.app/authoring/#live-component-gallery). See the [complete guide](docs/guide.md) for all directives and supported languages.

## Build and publish

```bash
scriptobello web.py --check-source
scriptobello web.py --check-links
scriptobello web.py --build --strict --output public
```

Deploy the `public/` directory on any static host. Strict builds audit links before writing; unrelated or edited output files are protected. Execute only trusted Python documents; `@exec` captures stdout at build time and never executes in the visitor’s browser. Source downloads and code-file inclusions are explicit opt-ins: review the published content for private information.

**No browser scripts?** Add `@runtime static` to your document (or `# @runtime static` in native Python). Use `@theme light` to opt into a light initial theme; dark remains the default. Native details, progress, navigation and all tab content still work. Search, copy and theme controls are interactive-mode features. See [the static example](examples/static_site.py).

For a portable, validated deployment bundle:

```bash
scriptobello web.py --archive site.zip
```

## Documentation built with ScriptoBello

[scriptobello.vercel.app](https://scriptobello.vercel.app) is generated from [one standalone document](website/scriptobello_web.py). The development preview uses the editable repository; the final website will use a pinned PyPI release.

![Official ScriptoBello documentation website](docs/images/official-home-dark.png)

[Download the standalone Python document](https://scriptobello.vercel.app/scriptobello_web.py) · [Maintenance guide](website/README.md)

## Python API

| Function | Purpose |
| --- | --- |
| `init_document()` | Generate a starter file |
| `render_pages()` | Render HTML into memory |
| `validate()` | Check source and internal links |
| `build()`, `serve()`, `run()` | Export or preview |
| `export_zip()` | Create a deterministic, link-validated deployment archive |
| `generate_palette()` | Reuse the theme colors in Python charts |

[Full API reference](https://scriptobello.vercel.app/api/). Programmatic rendering does not execute source blocks; pass precomputed values using the namespace argument.

## Development

```bash
python -m pip install -e ".[dev]"
python -m unittest discover -s tests -v
python -m playwright install chromium
python scripts/check_browser.py
python website/sync_docs.py
```

All tests and browser checks are written in Python, using Playwright’s Python API without injected JavaScript test snippets or a Node/npm setup. Interactive sites include small browser scripts generated by Python; static mode emits none. Chromium screenshots are real generated websites, not mockups; regenerate them with `python scripts/check_official_site.py` and `python scripts/capture_readme.py`. CI checks Python 3.11–3.13 across Linux, macOS and Windows, verifies docs and distributions without uploading anything.

[User guide](docs/guide.md) · [Release checklist](RELEASING.md) · [Examples](examples/)

---

**Copyright © 2026 Eduardo Barrios — ScriptoBello.** All rights reserved pending final license. [Copyright notice](COPYRIGHT.md) · [Terms of use (draft)](website/content/terms.md) · [Privacy and storage (draft)](website/content/privacy.md)

Developed by [Eduardo Barrios](https://github.com/edujbarrios). No automatic PyPI publication is configured.
