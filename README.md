# ScriptoBello

**Write Python. Publish the web.**

Build websites, documentation and reproducible reports from a single `.py` document. Combine readable publishing macros, Markdown and real Python code, then generate a responsive, portable website with one command.

**Python 3.11+ · Zero required runtime dependencies · Dark-first themes · Static HTML**

[Quickstart](#quickstart) · [Examples](#examples) · [Why ScriptoBello?](#why-scriptobello) · [User guide](docs/guide.md) · [Live documentation](https://scriptobello.vercel.app) · [Download documentation source](https://scriptobello.vercel.app/scriptobello_web.py) · [Changelog](CHANGELOG.md)

> **Release status:** 0.1.0 is the stable initial version under private development. The package has not been published to PyPI. Use the editable installation below. The official development preview is live at [scriptobello.vercel.app](https://scriptobello.vercel.app).

## Why ScriptoBello?

Publishing a Python project shouldn't mean maintaining a second technology stack just to present your work. ScriptoBello brings your narrative, code, documentation and visual design into the same authoring workflow.

- **One document, not a maze of files.** Use direct macros like `@hero`, `@card` and `@page` alongside ordinary text. No HTML templates, CSS configuration or JavaScript framework required.
- **Python stays at the center.** Execute Python blocks, import your packages, turn Python objects into tables, and embed Matplotlib figures. Your existing Python workflow becomes your publishing workflow.
- **Documentation that comes from your code.** Generate API references from real signatures, type annotations, structured Google/NumPy docstring fields, methods and properties, instead of duplicating them in hand-written pages.
- **A beautiful starting point with one color.** Choose a HEX color to generate both light and dark palettes. Dark is the first-visit default; every page includes a persistent theme switch.
- **Ready to read on any screen.** Responsive layouts, page navigation, section anchors, a table of contents, keyboard-friendly local search, language-aware, copyable code and English/Spanish interface controls are built in.
- **Code that reads like code.** Syntax highlighting and language labels for Python, JavaScript, TypeScript, Shell, JSON, HTML/XML, CSS, SQL, YAML, TOML and R, entirely generated in Python. Unknown languages remain safely escaped plain text.
- **Legal navigation without extra templates.** Add copyright text, footer links and pages hidden from the main menu; organize larger documents with local Markdown fragments.
- **Publish without a backend.** Export self-contained HTML pages with no mandatory runtime dependencies or external theme assets. Serve them from a static host, a subdirectory or a local folder.

ScriptoBello is inspired by literate publishing and Python documentation tools such as Quarto and Great Docs, while taking its own approach: **the primary source is a `.py` document, and presentation is part of the Python publishing workflow.**

## Quickstart

Install from a local checkout of this repository:

```bash
pip install -e .
```

Create a ready-to-edit starter instead of beginning with a blank file:

```bash
scriptobello web.py --init --template website --color "#8B5CF6"
# Other templates: docs, report. Add --format python for native Python.
```

Or save the following as `web.py` yourself. This is direct ScriptoBello syntax: no strings or comment prefixes are needed for the prose and macros.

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

Run your website:

```bash
scriptobello web.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Edit your document and the preview refreshes automatically.

**The generated website — dark mode, with the single brand color above:**

![Studio Bello website rendered in dark mode, with a purple hero, call-to-action and three responsive cards](docs/images/website-dark.png)

<details>
<summary>See the same website in light mode and on a mobile screen</summary>

**Light mode:** the complete palette comes from the same HEX color. No additional theme configuration.

![The same Studio Bello site rendered in light mode](docs/images/website-light.png)

**Mobile:** the same source, with cards stacked automatically.

<img src="docs/images/website-mobile.png" alt="Studio Bello in a narrow mobile viewport with cards stacked vertically" width="300">

</details>

[Example source](examples/readme_website.py) · Run the bundled demo with `scriptobello examples/readme_website.py`.

> **About the .py extension:** direct-macro documents are interpreted by ScriptoBello, not by the standard Python parser. Run them with `scriptobello web.py` or `python -m scriptobello web.py`. If you want an entirely valid Python file executable with `python web.py`, use the [native Python mode](docs/guide.md#alternative-native-python-comments).

## Examples

### Documentation that writes itself

Build a multipage project website with an automatic API reference. This example imports the bundled [demo module](examples/demo_api.py); replace it with your own package when documenting a real project.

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

**The generated API reference — signatures, docstrings, parameter tables, page navigation and a table of contents:**

![Generated Demo API reference with a teal hero, API signature, parameter table, search bar and generated contents](docs/images/api-reference.png)

[Example source](examples/readme_docs.py) · [API documentation guide](docs/guide.md#documentation-and-publishing)

Run the bundled demo with `scriptobello examples/readme_docs.py`.

### Reproducible reports

Use actual Python data as the source for both a table and a chart. The figure is rendered and embedded in the exported HTML, so the reader does not need Matplotlib. Install it as an optional authoring dependency (`pip install -e ".[plots]"`, from this checkout).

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

**The generated report — real Python data, a Matplotlib chart and side-by-side content cards:**

![Generated report with amber accents, monthly totals table, bar chart and a callout](docs/images/data-report.png)

[Example source](examples/readme_report.py) · [Scientific graphics guide](docs/guide.md#scientific-graphics)

Run the bundled demo with `scriptobello examples/readme_report.py`.

### A small dashboard, in Spanish

Create dynamic metric cards from calculated Python variables, reveal explanations in a native disclosure, and let readers copy the code. The built-in interface follows `@language es`; the same page still has both automatic color themes.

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

**The generated panel — localized navigation, calculated metrics and a collapsible explanation with copyable code:**

![Generated Studio Analytics dashboard with blue metrics, Spanish controls and an expanded explanation with a copy-code button](docs/images/advanced.png)

[Example source](examples/readme_advanced.py) · Run with `scriptobello examples/readme_advanced.py`.

All screenshots on this page are actual Chromium captures of the included examples, not mockups. They can be regenerated with [the screenshot script](scripts/capture_readme.py) using the optional developer tools: `pip install -e ".[dev]"`, `python -m playwright install chromium`, then `python scripts/capture_readme.py`.

## From source to website

| What you write | What ScriptoBello generates |
| --- | --- |
| `@title`, `@hero`, Markdown | A readable, styled page |
| `@page` | Multipage navigation, portable links and local search |
| `@color #8B5CF6` | Automatic light and dark palettes |
| `@columns`, `@card`, `@gallery`, `@image` | Responsive layouts and media |
| `@button`, `@callout` | Calls to action and highlighted notes |
| `@details` | Expandable sections and FAQs |
| `@metric` | Dynamic metric cards from Python variables |
| `@language es` | Spanish navigation, controls and API labels |
| `@python` … `@end` | Real Python execution in a shared namespace |
| `@table` | A data table from records or compatible dataframes |
| `@plot` | An embedded Matplotlib figure |
| `@autodoc`, `@autodoc-package` | API documentation from imported objects and packages |
| `@copyright`, `@rights`, `@license` | Optional copyright, rights and license text |
| `@terms`, `@privacy`, `@cookies`, `@legal`, `@contact` | Localized legal links |
| `@footer-link` | Repeatable custom footer links |
| `@page Label \| /route/ \| hidden` | Publish an accessible page outside the primary navigation |
| `@include` | Render local Markdown fragments without executing their contents |
| `@base-url` | Deployment URL, canonical links and XML sitemap |
| `@page-description` | Override metadata for a single page |
| `@robots noindex` | Request that crawlers do not index a draft site |

The [complete user guide](docs/guide.md) explains every directive, supported Markdown, native Python mode and configuration.

## Build and publish

```bash
# Preview locally with automatic reload
scriptobello web.py

# Validate without writing the generated pages
scriptobello web.py --check-source  # syntax and structure, no execution
scriptobello web.py --check

# Check generated links and anchors without writing files
scriptobello web.py --check-links

# Export the production-ready static files
scriptobello web.py --build --strict --output public
```

The `public/` directory is the website. Deploy those files to your preferred static web host. Markdown supports aligned pipe tables, read-only task lists and strikethrough, alongside headings, code and other basic formatting. The generated site does not need a running Python process; the local development preview is not a production server.

Strict builds audit local links before publishing any files and execute trusted document code only once. Add a deployment URL with `@base-url https://example.com/docs/` for canonical and social metadata plus a generated XML sitemap. Add `@robots noindex` for draft sites (the sitemap is omitted). The builder protects unrelated and manually edited files and cleans only obsolete, unchanged generated pages. See the [safe rebuilding guide](docs/guide.md#validate-and-rebuild-safely) for details.

## The documentation is a ScriptoBello website

ScriptoBello documents itself with its own tools. [`website/scriptobello_web.py`](website/scriptobello_web.py) is the self-contained entry point for the official documentation website: ten pages of guides, API reference, release notes and legal information. No separate documentation framework is needed.

From the editable checkout:

```bash
scriptobello website/scriptobello_web.py
python website/build.py
```

**The generated official documentation — captured in Chromium:**

![ScriptoBello documentation website with dark theme, navigation, search, guide cards, table of contents and legal footer](docs/images/official-home-dark.png)

The first command opens the documentation locally; the second validates links and exports static pages. The API reference is generated directly from the installed package. The document includes the matching version, the full changelog and all prose; it works without the documentation fragments once generated.

When maintaining the library, edit the guide fragments and changelog, then run `python website/sync_docs.py`. CI checks the generated document against the current library source, version and content, so a change cannot pass the quality gate with an outdated entry point. Learn more in the [documentation project guide](website/README.md).

The [live documentation](https://scriptobello.vercel.app) uses the brand cyan #40E0D0. It is automatically rebuilt from GitHub on each main-branch change. Visitors can download the exact standalone [scriptobello_web.py](https://scriptobello.vercel.app/scriptobello_web.py) source. Your own site can opt in with `@download-source filename.py` and link to it; review the entire source for confidential material before publishing.

The Vercel development preview uses an editable installation of the private checkout and is marked as a draft with noindex metadata. The final site will switch to an exact PyPI pin only after publication and legal review.

## Who is it for?

| You are building… | ScriptoBello helps you… |
| --- | --- |
| A Python package | Publish guides and keep the API reference tied to the source |
| A research project | Combine executable analyses, results and prose |
| A portfolio or project page | Use clean layouts and a consistent brand palette |
| A tutorial or learning resource | Explain Python with highlighted snippets, callouts and navigation |

## Stability and development

The initial stable version is validated on Python 3.11–3.13 across Linux, macOS and Windows. The quality checks cover Python unit tests, Python-based Chromium integration tests, the real Vercel hosting build and clean wheel installation. No Node.js test suite is required. The package has no mandatory runtime dependencies.

ScriptoBello is intentionally focused on static publishing. Python documents must be trusted because they execute code; its Markdown support is a documented subset, inherited API members are not yet generated, and plots are static images. Built-in interface labels support English and Spanish (other languages fall back to English). Common Google/NumPy fields are structured; unfamiliar docstring formats remain escaped text. Interactive plots and expanded Markdown support are future work.

- [Full user guide](docs/guide.md)
- [Examples directory](examples/)
- [Changelog](CHANGELOG.md)
- [Release checklist](RELEASING.md)

Developed by [Eduardo Barrios](https://github.com/edujbarrios). Public release and licensing are pending; no automatic PyPI publication is configured.

---

## Copyright and terms of use


Copyright © 2026 Eduardo Barrios. All rights reserved pending publication of the final license.

- Access to this private repository does not itself grant permission to redistribute, sublicense or commercially distribute the software or its documentation. Any separately granted permissions remain unaffected.
- The software is provided as is, without warranties, to the extent permitted by applicable law. Users are responsible for reviewing and trusting any Python documents they execute.
- Nothing in these terms limits rights that cannot be waived under applicable law.
- The final software license will be published before public distribution and will govern use of the released package.

For permissions or licensing inquiries, contact [Eduardo Barrios](https://github.com/edujbarrios).

**Copyright © 2026 Eduardo Barrios — ScriptoBello.** [Copyright notice](COPYRIGHT.md) · [Terms of use (draft)](website/content/terms.md) · [Privacy and storage (draft)](website/content/privacy.md)
