# ScriptoBello user guide

[Back to the README](../README.md)

Write Python. Publish the web.

ScriptoBello is a Python-native website and documentation generator. Write direct publication macros and prose, or write content as comments in an executable Python file. Mix in Python code and render its results on a website.

**Status:** public beta, 0.1.3. Source code is MIT; official documentation is CC BY 4.0.

## Development preview

The unreleased checkout adds a `portfolio` starter, a richer `report` starter and more relevant title-first search results. The new `@metric-change current | baseline | Label | Optional baseline label` directive calculates a signed absolute change and a percentage when the baseline is positive from two finite numeric Python values, without relying on browser scripts. See [the standalone example](../examples/metric_change.py). The opt-in `@data-table records | Caption | Columns` directive adds local row filtering, ascending/descending column sorting, a reset button and a live count (English or Spanish); all rows remain readable without scripts. See [the standalone data table example](../examples/data_table.py). These features are not included in the published 0.1.3 wheel.

The development checkout supports [Semauri and web code examples](../examples/language_blocks.py). Use `@semauri | hello.suri` through `@end` to display a snippet. Markdown fences accept `semauri` and `suri`. Local `.suri` snippets are recognized automatically by `@code-file`.

## What's new in 0.1.3

This version adds comparison tables (`@comparison`, `@compare`), glossaries (`@glossary`, `@definition`), highlight lists (`@highlights`, `@highlight`), rich spotlight heroes and compact resource layouts. It also introduces section shortcuts, custom navigation labels, configurable initial disclosure states, per-page SEO metadata, and more accessible responsive reading and data components.

For exact syntax and live examples, see the [official authoring reference](https://scriptobello.vercel.app/authoring/), [data guide](https://scriptobello.vercel.app/data/), [agent schema](https://scriptobello.vercel.app/schema.json) and [full 0.1.3 changelog](../CHANGELOG.md).

## Installation

With Python 3.11 or later, install from PyPI:

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
pip install scriptobello
```

Optional extras: `pip install "scriptobello[plots]"` adds Matplotlib and `pip install "scriptobello[dev]"` adds browser and release tooling. The base install requires no third-party packages.

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

## Quickstart: direct ScriptoBello syntax

Save this as **`web.py`**, the primary ScriptoBello document extension:

```python
import scriptobello

@title My site
@color #8B5CF6
@hero Hello, world!

Welcome to **my Python website**.

@button Example | https://example.com/

@section Results

@python
records = [{"Month": "January", "Sales": 120}]
@end

@table records
```

```bash
scriptobello web.py
scriptobello web.py --build
# Equivalent:
python -m scriptobello web.py --build
```

The primary extension is `.py` for both authoring modes. The ScriptoBello
command automatically distinguishes direct macros from valid native Python
syntax. A direct-macro `.py` document is interpreted by **ScriptoBello**, not
the standard Python interpreter: invoke `scriptobello web.py` or
`python -m scriptobello web.py`, not `python web.py`.

Ordinary Python files with document comments still work with `python web.py`.
Use `--format dsl` to explicitly select direct macros, or `--format python`
for native Python. The alternative `.sbd` extension remains supported for
compatibility with earlier documents. Standard Python linters and formatters
may report syntax errors in direct-macro `.py` documents; select native mode
if strict Python tooling compatibility is needed.
Leading single-line imports and explicit `@python` / `@end` blocks execute in
one shared Python namespace. Data directives use the final namespace after
execution. Other lines are prose or Markdown; direct macros accept a space or a colon.
The source is trusted executable code; never run untrusted documents.

## Themes

Set just one color with `@color #8B5CF6` (or `# @color: #8B5CF6` in a native
Python document). Hexadecimal `#RGB` and `#RRGGBB` are supported; the default
brand color is `#6D5BD0` when omitted.

Both themes derive backgrounds, surfaces, text, code blocks, borders, links
and buttons from that seed. Accent and text colors are adjusted for contrast
in each mode. Every generated page starts dark on a first visit, regardless of
the operating-system theme. The navbar includes a light/dark toggle. The
visitor's explicit choice is stored locally in the browser, per site title
and origin; it persists across pages and visits when browser storage is
available. No server, third-party scripts or separate theme files are required.

Use `@theme light` to set the initial light palette. To generate no browser scripts, add `@runtime static`; details, links, progress and visible tab sections remain available without JavaScript. Interactive mode is the default, with search, copy controls, tabs and a theme switch. A static preview rebuilds on manual refresh.

## Alternative: native Python comments

```python
import scriptobello

# @title: My site
# @color: #8B5CF6
# @hero: Hello, world!
# Welcome to **my Python website**.
# @button: Follow me | https://www.instagram.com/

# ## Results

records = [{"Month": "January", "Sales": 120}]

# @table: records

if __name__ == "__main__":
    scriptobello.run()
```

Save as `web.py` and run:

```bash
python web.py
python web.py --build
```

The first command starts a local development preview at http://127.0.0.1:8000.
The second generates a static site in `_site/`. When invoked directly through
native Python, `scriptobello.run()` previews a single snapshot. For the live
development workflow, invoke the ScriptoBello CLI instead.

## Live development

```bash
scriptobello web.py
scriptobello web.py --no-reload
scriptobello web.py --build
```

By default the CLI preview reloads automatically when the open browser polls
and detects changes in the source document, nearby Python modules or common
local data files. Each rebuild runs the trusted document in a fresh Python
interpreter, so code and imported module changes take effect. The preview transports rendered pages and assets in memory; no HTML files or temporary site directory are generated. A failed
rebuild keeps the last successful site visible and shows a notice; saving
again retries. If the first build fails, the preview shows a recoverable error
page. `--no-reload` and `--serve` serve only a snapshot from memory, and `--build` never includes the
development reload script.

The watcher covers the document directory and its subdirectories and excludes
hidden directories, virtual environments named `venv`, generated output
`_site`, build caches and common dependency folders. Dependencies outside
that directory are not watched. This server is only for local development;
publish static output or use a production server for deployment.

Use `python -m scriptobello web.py --build` or `python -m scriptobello web.py` if you prefer the import-only source format; this executes the document's top-level Python code, without running its `if __name__ == "__main__"` block. Importing the package alone does not start a server.

Try the included multipage demo:

```bash
python examples/site.py
python examples/site.py --build
scriptobello examples/portfolio.py --build
```

## Initial syntax

In native mode, only top-level Python comment lines become content. Place a Markdown heading marker after the Python comment marker, e.g. `# ## Heading`. In native or direct mode, blank lines separate paragraphs. Headings, bold, emphasis, links, lists, blockquotes, horizontal rules, inline code and fenced code blocks are supported. Raw HTML is escaped. This is a limited Markdown subset, not yet full Markdown. Angle-bracket HTTP, HTTPS and mailto autolinks are supported; inline code supports matching runs of one to 32 backticks, including inside Markdown tables.

| Directive | Purpose |
| --- | --- |
| `@title: My site` | Site title |
| `@color: #8B5CF6` | Generate an automatic light/dark palette |
| `@section: Heading` | Section heading |
| `@page: Name \| /path/` | Start a new page |
| `@hero: Title` | Hero heading |
| `@button: Label \| https://example.com` | Link button |
| `@table: records` | Table from a list of dictionaries or a compatible dataframe |
| `@autodoc: module` | Reference for public functions/classes in an imported module, or a specific class/function |
| `@autodoc-package: package` | Recursively discover and document public submodules |
| `@callout: tip \| Helpful text` | Note, tip, information or warning block |
| `@plot: fig \| Description` | Embed a Matplotlib-compatible figure as a PNG |
| `@image: assets/photo.png \| Alt text \| Caption` | Embed a local or remote image |
| `@columns: 2` / `@end` | Responsive two-, three- or four-column group |
| `@card: Title` / `@end` | Content card, optionally within columns |
| `@gallery: 3` / `@end` | Responsive image gallery |
| `@details: Title` / `@end` | Collapsible content with a keyboard-accessible summary |
| `@metric: variable \| Label \| Optional description` | A metric card populated from a Python variable |
| `@description: Description` | Site description meta tag |
| `@language: es` | HTML document language and localized built-in interface |
| `@footer: Text` | Custom footer content |
| `@copyright: 2026 | Your name` | Optional plain-text copyright notice |
| `@footer-link: Terms \| /terms/` | Shared footer link (repeat for additional links) |
| `@page: Terms \| /terms/ \| hidden` | Page outside primary navigation |
| `@include: content/guide.md` | Render a local Markdown fragment |

### Layout and media

```python
import scriptobello

@title A personal website
@color #8B5CF6
@description My work and projects
@language en
@footer Made with ScriptoBello

@hero Hello, world

@columns 2

@card Projects
My recent work.
@button See my projects | https://example.com/
@end

@card About
I build software with Python.
@end

@end

@gallery 2
@image assets/team.png | Our team | The people behind the project
@image assets/work.jpg | Our work
@end
```

Every `@card`, `@columns`, `@gallery` and `@details` block closes with `@end`.
A card can contain ordinary prose, images, tables, buttons and other blocks.
Columns and galleries adapt to narrow screens, and use the single brand color
in both themes. Local PNG, JPEG, GIF, WebP and AVIF images (up to 10 MiB each)
are embedded directly in HTML and must be inside the document's directory.
Explicit HTTP(S) image URLs also work, but those images require a network
connection when viewing. `@image` requires meaningful alternative text.
The language macro sets the HTML language attribute and translates the built-in navigation, search, theme toggle, copy controls, callouts, API reference labels and default footer. English (`en`) and Spanish (`es`, including regional tags such as `es-ES`) are supported; other language tags use English UI labels. Author-written text and explicit page titles or footers are never translated. The description and footer are optional.

For a runnable layout example without external assets:

```bash
scriptobello examples/landing.py
```

Fenced code blocks highlight Python, JavaScript, TypeScript, Shell, JSON, HTML/XML, CSS, SQL, YAML, TOML and R (including common fence aliases such as `py`, `js`, `ts`, `sh` and `yml`). The Python tokenizer handles Python; other languages use lightweight lexical highlighting. Unsupported languages and incomplete Python snippets remain escaped text. Each code block displays its language and preserves the exact snippet text for clipboard copying. Colors are generated from the site seed with readable contrast in both modes. Raw code is never executed by the highlighter.

To publish the document itself, opt in with `@download-source filename.py` and link to `/filename.py` (or use a button). The static export copies the original document bytes and rewrites links even on nested pages. No source is exported by default. Review the entire source for confidential information, credentials and private comments first: the complete document will become publicly downloadable. Use a separate output directory.

The first page must use `/`. Page routes are case-insensitively unique and may not use Windows-reserved path names, so exports work across platforms. Module, table and metric names refer to variables in the document namespace; arbitrary expressions are not evaluated.

### More publication components

- `@logo scriptobello` embeds the bundled logo and favicon; specify a document-relative image or explicit HTTP(S) URL to use your own.
- `@tabs Label` with `@tab Title` children creates keyboard-friendly tabs. Close each child and the parent with `@end`. Content remains visible without JavaScript, and deep links reveal their panels and enclosing details, including when revisiting the same anchor. Fenced code regions support keyboard scrolling.
- `@steps Label` with `@step Title` children creates a numbered list of instructions.
- `@progress value | maximum | Label` uses Python numeric variables or literal numbers, with finite values from zero to a positive maximum.
- `@checklist Title` contains one or more `@check done|pending|blocked | Label | Description (optional)` directives, closed with `@end`. The accessible progress indicator counts completed tasks; the states are author-defined and read-only. Labels and descriptions support inline Markdown.
- `@code-file path.py | python | 2:8` includes selected source lines without executing them. Language and inclusive one-based range are optional. Only regular, document-relative, non-hidden UTF-8 files of supported code/text types up to 256 KiB are permitted. Review snippets for private data.

Try `scriptobello examples/components.py` or visit the [live component gallery](https://scriptobello.vercel.app/authoring/#live-component-gallery).

### Metric cards and expandable sections

```python
import scriptobello

@title Project dashboard
@language en

@python
completed = 18
total = 24
progress = f"{completed / total:.0%}"
@end

@columns 2
@metric completed | Completed tasks
@metric progress | Progress | Share of total work
@end

@details How is progress calculated?
The displayed percentage is computed from the Python variables above.
@end
```

Use `@metric variable | Label | Optional description` for preformatted values. Format numbers or units with Python before rendering; content is escaped, not interpreted as HTML. Metrics can appear by themselves or inside a responsive column layout. `@details` creates a native expandable section (closed initially), usable even without JavaScript. Nest other components inside it and close the block with `@end`.

See [the Spanish dashboard example](../examples/readme_advanced.py) and its [real browser capture](images/advanced.png).

## Documentation and publishing

```python
import my_library

@title My library
@color #0D9488

@page Home | /
@hero My project
@button API reference | /reference/

@page API reference | /reference/
@autodoc my_library
```

The API renderer reads public functions and classes (using `__all__` when
present), signatures, parameter names, kinds, annotations, defaults, return
types and docstrings. It also documents directly declared public instance,
class and static methods and properties. Common Google- and NumPy-style docstring sections (parameters, attributes, returns, yields and exceptions) are rendered as structured description lists when their field syntax is recognized. Unfamiliar layouts and examples remain escaped text instead of losing information. This is not a full parser for every docstring convention. A specific imported class or function
can be selected with `@autodoc my_library.ClassName` or
`@autodoc my_library.function_name`. For recursive discovery, use the explicit package macro:

```python
import my_library

@title Package reference
@autodoc-package my_library
```

Public submodules and subpackages are discovered and documented in one page.
Modules beginning with an underscore are skipped; import failures are shown
as warnings. Discovery imports modules and can execute package initialization
code. Use it only with trusted packages, and prefer selective `@autodoc`
for large packages or packages with side effects. Inherited class members are
not documented yet.

Try `scriptobello examples/package_docs.py --build`.

Pages automatically receive stable section anchors and a table of contents.
A compact client-side search index covers page titles, headings and the first
1,500 characters of text within each section. Interactive pages include the
index, so searching needs no server or third-party service. Apply `@search off`
to a page to omit it from the index. If all pages opt out, search is omitted;
this does not make any page private or change crawler metadata. Known internal
page links are relative and target `index.html`, making the exported site
portable to a subfolder, GitHub Pages or a local directory.

## Scientific graphics

Matplotlib is an optional dependency for authors who want plots.

```python
import matplotlib.pyplot as plt

@title Data report
@color #0D9488

@python
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [2, 4, 8])
@end

@plot fig | Growth over time
```

The PNG is embedded in the generated HTML, with the supplied description
as alternative text and a caption. Exported charts retain their original
Matplotlib style in both web themes. No plot library is required to view them.

Try `pip install matplotlib` and
`scriptobello examples/science.py --build` for the optional chart example.

## Scope

- Self-contained static HTML per page; no runtime dependencies.
- Direct DSL and backwards-compatible Python native mode.
- Multipage navigation, heading anchors, automatic contents, local cross-page search.
- Markdown subset, multilingual syntax highlighting, buttons, callouts, tables and optional Matplotlib charts.
- Responsive cards, columns, galleries, metric cards, expandable sections, portable images and document metadata.
- English/Spanish generated UI, keyboard search (Ctrl/Cmd+K, arrow keys and Enter), code copying, skip-to-content and offline link validation.
- Automatic API references with signatures, docstrings, methods and properties.
- Single-seed palettes, dark-first themes and a persistent light/dark toggle.
- Local HTTP preview with automatic reload, isolated rebuilds and recovery from source errors; not for production.
- Run only trusted source files: Python code executes normally.
- Planned: full CommonMark, more docstring conventions, interactive plots, production deployment documentation and an open-source release.

## Direct Python serving

```bash
python -m scriptobello web.py --serve
```

This local server prepares the trusted document once in memory and writes no HTML files. Use the default CLI preview if you need live reload. For a managed WSGI server or Vercel Python function:

```python
import scriptobello

app = scriptobello.create_app("web.py", execute=True)
```

By default create_app does not execute Python code: supply namespace=values instead. The app validates internal links, serves GET and HEAD for declared pages and explicitly published downloads, and responds with 404 to unknown paths. Restart it to refresh the snapshot. It is not a request-driven Python execution environment. See the [Vercel deployment guide](https://scriptobello.vercel.app/publishing/#deploy-a-python-app-to-vercel). Static export remains optional.

## Programmatic publishing

Use `scriptobello.init_document("web.py")` to create a starter without overwriting existing files, `scriptobello.render_pages("web.py", namespace=values)` to return a mapping of output paths to HTML, or `scriptobello.validate("web.py", namespace=values)` to check internal links without writing anything. An empty validation issue list means the checks passed; invalid source or rendering raises an exception. These functions do not execute Python document code. Provide variables required by the document through the namespace, and use `build` for static output including publication assets.

To match your Python charts to the site, use `scriptobello.generate_palette("#40E0D0", dark=True)`: a dictionary of the renderer's semantic HEX colors. The [live API reference](https://scriptobello.vercel.app/api/) documents every public function.

You can export a validated, reproducible deployment ZIP with `scriptobello.export_zip("web.py", "site.zip", namespace=values)` or `scriptobello web.py --archive site.zip`. Archives never overwrite files and include only generated pages and opted-in publication assets.

## Tests

```bash
python -m unittest discover -s tests -v
```

Browser integration tests are written in Python with Playwright, including theme persistence, search, clipboard, accessibility and live-reload recovery. No Node.js tooling or JavaScript test files are needed.

```bash
python -m pip install ".[dev]"
python -m playwright install chromium webkit
python scripts/check_browser.py
python scripts/check_official_site.py
```

## Validate and rebuild safely

```bash
scriptobello --version
scriptobello web.py --check
scriptobello web.py --check-links
scriptobello web.py --build --output public
```

`--check` executes the trusted Python code and validates the rendered pages
without writing output. `--check-links` also audits generated local page links, fragment identifiers and duplicate HTML IDs, reports every issue and exits nonzero if any are found. It never contacts external sites; links to local resources not generated by ScriptoBello are flagged as unverifiable. Run it before deployment. The static builder records generated-page hashes
in a small output manifest. It removes obsolete pages only when their
contents match the previous generated version and refuses to overwrite
unrelated or manually edited generated pages. Choose a clean output
directory if you have edited generated files or need to migrate an older
output. Original source documents and unrelated files are not cleaned.

## Pre-publication check

Run the complete unit and integration test suite, then verify the wheel:

```bash
python -m unittest discover -s tests -v
python scripts/check_release.py
```

For offline testing with existing setuptools/wheel tooling, add
`--no-build-isolation` to the release check. The script builds a wheel, creates
a clean virtual environment, installs the wheel without dependencies, checks
the installed version and CLI entry point, and renders the portfolio example.
It does not publish to PyPI.

The release workflow verifies the distributions before publishing to PyPI.

The verification pipeline builds and tests the project on Python 3.11–3.13,
Linux, Windows and macOS, runs Chromium integration checks and validates the
source distribution and wheel. It never publishes packages automatically.

Optional real-browser integration check:

```bash
pip install playwright
python -m playwright install chromium
python scripts/check_browser.py
```

This checks theme switching and persistence, responsive layout, search and
live reload in Chromium. It is an optional development dependency, not a
runtime requirement.

## Legal footer

These optional site-wide directives work in direct documents and native Python comments (prefix each directive with `# ` in native mode). Each may appear once, outside layout blocks. They preserve the existing `@footer` text.

```python
@copyright 2026 | Example Studio
@rights All rights reserved
@license MIT
@terms /terms/
@privacy /privacy/
@cookies /cookies/
@legal /legal/
@contact contact@example.com
```

The license is a plain-text label, not a license grant. Legal links accept safe URLs; define the corresponding internal pages with `@page` or use external URLs. Contact accepts an email address or URL. Labels follow the English or Spanish interface. No legal documents or cookie consent mechanisms are generated automatically. Use `--check-links` to validate internal destinations.

## Footer, legal pages and modular content

Set `@copyright 2026 | Your name` and one or more `@footer-link Label | /route/` directives at the top level. They are displayed in every page's footer. The copyright year and owner are plain text; footer labels and URLs are escaped. Add `| hidden` to an explicit page route to omit that page from main navigation. Hidden pages are still published, searchable by default and accessible by links, not private. Use `@search off` to omit a page from internal search. Define your own reviewed legal text; ScriptoBello does not assign legal terms or ownership automatically.

Use `@include content/guide.md` to reuse UTF-8 Markdown fragments. Includes are limited to 1 MiB and must remain inside the document's directory. Their contents are Markdown only and cannot execute Python or macros. Links use the site page's route, not the fragment file's directory. Use an outer fence with four or more backticks to show fenced code in an example without activating its macros.

## Official documentation

The project's full standalone documentation source is [scriptobello_web.py](../website/scriptobello_web.py). Run `scriptobello website/scriptobello_web.py` from the checkout. The [maintenance guide](../website/README.md) explains synchronization, version validation and the gated Vercel deployment.

## Starter documents and strict builds

Create a single .py file with `scriptobello web.py --init --template website`. Choose `docs` or `report` for other starter layouts (the development checkout also offers `portfolio`), `--color "#8B5CF6"` for the initial palette, or `--format python` to generate a native Python document. Existing files are never overwritten.

Use `scriptobello web.py --check-source` to parse document structure, compile Python without executing it, and check local Markdown includes. It does not import user modules or validate Python values, runtime behavior, rendered links, or plots. Use `--check` and `--check-links` with trusted documents for execution-based checks. Use `--build --strict` to render and audit local links exactly once before writing any generated files. The Python API also accepts `build(source, strict=True)`.

## Publication metadata

Use `@base-url https://example.com/docs/` with the site's actual public deployment address to generate canonical URLs, Open Graph title/description metadata, and sitemap.xml. The URL must be an absolute HTTP(S) URL with an optional simple path prefix; credentials, queries and fragments are not accepted. The sitemap includes all generated pages, including pages hidden from navigation. Link to it using `/sitemap.xml` for a portable rewritten link. If no base URL is provided, no sitemap is generated. Add `@page-description Text` after a page directive to override the site's description for that page. Add `@robots noindex` for a draft site; this emits a noindex/nofollow meta tag and omits the sitemap. Noindex is a crawler request, not access control.

### SEO and social previews

Optional site-wide macros enable or customize Open Graph previews even without a base URL:

```python
@seo-title Example project
@seo-description Documentation and examples
@seo-image https://example.com/preview.png
```

The title changes only the social preview, not the browser title. The SEO description overrides both the normal and social descriptions on every page; omit it to keep individual page descriptions. The image must be an absolute HTTP(S) URL without credentials or whitespace. The library never fetches it. Canonical URLs, sitemap and robots settings continue to work independently.


## Additional Markdown formatting

Write a table with leading/trailing pipes and a separator row:

```markdown
| Feature | Status | Count |
| --- | :---: | ---: |
| Preview | Ready | 3 |
| Docs | Draft | 10 |
```

A colon at each end centers cells; a trailing colon right-aligns them. Escape a pipe as \| or put it in inline code. All cells are escaped and use the inline Markdown subset. Rows must have the same number of columns. Use `- [x] Done` and `- [ ] Pending` for read-only checklists (localized status labels), and `~~old text~~` for strikethrough. These are static display elements, not interactive forms.

## Executable reports and richer Markdown

In direct mode, `@exec name | Optional title` opens a complete top-level Python cell; close it with `@end`. Its code and bounded, escaped stdout appear together. Cells run once in document order in the same namespace as ordinary Python blocks. Errors abort the build. Use only trusted source; the execution is not sandboxed. The non-executing programmatic API shows cell source and a "Not executed" notice. Use `@result variable | Optional label` for a literal result and `@markdown variable` for generated Markdown (no macros or Python inside that text are executed). Both work in native Python documents.

Fenced examples and `@code python | example.py` blocks are inert. Add a filename to a fence with the same pipe syntax. Nested lists, GitHub-style blockquote alerts, `@admonition`, `@lead`, `@badge`, `@quote`, `@definition`, optional hero subtitles and secondary buttons are supported. See [the live gallery](https://scriptobello.vercel.app/authoring/) and [the executable report](../examples/executed_report.py).

## Dependency-free charts and documentation navigation

Use `@chart bar | records | Month | Sales | Monthly sales` to generate a native SVG chart, with a data table and adaptive theme colors. Other chart types are line (record order), scatter (numeric x and y), area (zero baseline), horizontal (horizontal bars), and donut (nonnegative values, positive total, up to five categories). All non-donut single-series types support up to 60 records; all data must be finite. Axes use rounded, distinct ticks.

Donut charts fit their available width, including narrow dashboards. Small multi-series line charts with short category labels can also scale without horizontal scrolling; larger datasets retain keyboard-scrollable chart viewports. Line chart legends reflect each series' stroke pattern. Charts placed inside a responsive grid align their data disclosures.

Compare shared-unit numeric columns using `@chart-series line | records | Month | Actual, Target | Trend` or `@chart-series bar | records | Month | Actual, Target | Comparison`. Specify two to five distinct values. Grouped and stacked bars support up to 20 categories; multi-series lines support up to 60. Legends and the expandable exact data table identify each series. Add `@chart-series stacked` for absolute composition (positive and negative values stack on either side of zero) or `@chart-series stacked-percent` for share of total. The latter requires nonnegative values and a positive sum for each category, uses a 0–100% axis, and preserves original values in the data table.

For a captioned, reordered table use `@table records | Monthly report | Month, Target, Actual`; omit the last field for all columns. For more advanced visualizations, continue using the optional Matplotlib integration through `@plot`. See [the chart gallery](https://scriptobello.vercel.app/data/#chart-gallery).

Use `@navigation sidebar` for documentation-style navigation or retain the default top menu. Set `@nav-group Guides` after each page in a consecutive sidebar group, and use `@pagination on` to generate previous/next links between visible pages. Disable a page's contents panel with `@toc off` after its page directive; headings and search remain available. Wrap related buttons or downloads in `@actions` and `@end`.

### Downloadable Python data

```python
@download-data sales.csv | records | Spreadsheet
@download-data sales.json | records | JSON data
```

These macros write explicitly opted-in data into the root of the static site and ZIP bundles, with portable relative download links. Pandas- or Polars-compatible dataframes are converted to records automatically. CSV accepts nonempty lists or tuples of dictionaries with matching string columns and scalar values; formula-like strings are neutralized for spreadsheet safety. JSON accepts JSON-serializable values with finite numbers. Both formats are UTF-8, capped at 1 MiB per file, and checked before any output is written. Only published data should be exported. See the [live chart downloads](https://scriptobello.vercel.app/data/#download-the-example-data).


## Technical documentation components

Use `@file-tree paths | Package structure` with a Python list of relative path strings; trailing slashes identify directories. It does not read the filesystem. Use `@endpoint GET | /v1/projects/{id} | Retrieve a project` followed by Markdown or nested components and `@end` for inert HTTP documentation. The heading has an automatically generated section anchor. Add `@shortcut Ctrl+K | Search` for keyboard controls. See the [live example](https://scriptobello.vercel.app/authoring/#technical-documentation-components).

Use `@text-align justify` to justify paragraphs and ordinary Markdown list items on desktop and mobile. The last line remains start-aligned, with automatic language-aware hyphenation where supported. The default is `@text-align start`; override either setting on individual pages with `@page-text-align start|justify`. Headings, cards, tables, checklists, code blocks and navigation retain their original alignment. `@back-to-top on` adds a native link to the beginning of each page's main content (off by default), including script-free sites.

Use `@width wide` after a page directive to expand the main content area for dashboards and tables. The default `@width normal` preserves previous layouts. All these components work with `@runtime static`.


## Side-by-side guides and code comparisons

Use `@split equal` (default), `@split left` or `@split right` for exactly two `@pane` blocks. The named side gets 60% of the available width after the gap; panels stack on narrow viewports. Each pane can contain Markdown, code or other components. Titles are optional.

`@properties Title` contains one or more `@property Name | Value` directives with inline Markdown. Close the list with `@end`. The output is a semantic definition list.

```python
@python
before = "timeout = 10\n"
after = "timeout = 30\nretries = 3\n"
@end
@diff before | after | Configuration update
```

`@diff` uses in-memory Python strings (not files), three lines of context, visible +/− markers and counts, and notes for missing final newlines. It limits each input to 500 lines and 128,000 characters and normalizes CRLF/CR to LF. For programmatic rendering, pass the values in the namespace rather than executing the source. These components work in both runtimes.

See [the full example](../examples/technical_guide.py) and [live gallery](https://scriptobello.vercel.app/authoring/#split-layouts-properties-and-code-diffs).

## Responsive UI compositions

Use `@grid compact`, `@grid balanced` (default), or `@grid spacious` with direct child components to let cards wrap according to the available content width, not just the viewport.

Use `@link-card Title | URL | Optional description` for a fully clickable navigational card. Use `@profile Name | Optional role | Optional image` and `@end` for a profile with a nested body; images use the ordinary image safety rules and initials are the default. Use `@timeline Title` with nested `@event Date | Title` blocks for ordered milestones. Use `@faq Title` with nested `@question Question | open` (the `open` field is optional), answer content and `@end` for native disclosures. Every container must be closed.

See the [live UI gallery](https://scriptobello.vercel.app/authoring/#responsive-ui-components) or run `scriptobello examples/ui_components.py --check-links`. These components work in both runtimes without requiring browser scripts.


Use `scriptobello web.py --inspect` or `scriptobello.inspect_document("web.py")` to inspect JSON-serializable structural metadata without executing the document. The report includes pages, planned publication assets and counts of parsed block kinds, not evaluated variable values or generated HTML.


## Page heading presentation

```python
@page Guide | /
@hero-style minimal
@heading-links on
@hero Getting started | Everything you need to publish.
@heading 2 | Installation | Install ScriptoBello from PyPI.
@subsection First document | Save a single Python file.
@heading 4 | Troubleshooting
```

Use `@hero-style panel|minimal|banner` for standard, understated or centered headers. It applies to every hero on the current page; panel is the default. `@heading` accepts levels 2–4 with a title and optional inline Markdown description; `@subsection` is a shortcut for level 3. `@heading-links on|off` adds accessible fragment links beside level 2–4 headings when enabled, including headings written in Markdown. Both page settings belong after the relevant `@page` (or before the content of an implicit single page). Heading IDs, search excerpts and the table of contents remain portable, and the links do not require JavaScript.


## Content dates and breadcrumb trails

Use explicit dates anywhere in the current page, especially after section headings:

```python
@section Installation
@published 2026-12-01
@updated 2026-12-29
@reviewed 2026-12-20 | Technical review
```

The macros validate a strict YYYY-MM-DD calendar date and accept an optional plain-text label. They render accessible time elements with deterministic English or Spanish formatting. Use a separate date for each section rather than a build timestamp.

```python
@page Guide | /guide/
@page-updated 2026-12-29
@breadcrumbs
@crumb Home | /
@crumb Guide
@end
@hero Documentation
```

Set `@page-updated` after the corresponding page directive or before an implicit one-page document's content. Its date appears inside the first top-level hero or near the start of the page if no hero exists. It is also reported as updated by document inspection and, when a sitemap is enabled, as that page's lastmod. Section dates remain independent; they are not used to infer page lastmod or HTTP cache headers.

The optional breadcrumb block has at least two and at most eight children, all but the last with a safe URL. The final item has no URL and identifies the current page. Use at most one top-level trail per page. Dates and breadcrumbs work with native Python comments, WSGI, static mode and offline export. See the [live date example](https://scriptobello.vercel.app/authoring/#publication-dates-and-breadcrumbs).

 
## Stable fragments and footnotes

```python
@heading-id 2 | install | Installation guide
A footnote[^source] explains a detail.
@footnote source | Read the [publishing guide](/publishing/).
@anchor manual-location
@toc-depth 3
```

Explicit anchors use 1–64 lowercase letters, digits, hyphens or underscores, starting with a lowercase letter. `@heading-id 2|3|4 | ID | Title | Optional description` creates an ordinary heading with a chosen permanent URL. `@anchor ID` marks a location without a heading. IDs are page-scoped, must not be reserved runtime IDs, and are reserved before automatic IDs are assigned. Document inspection lists explicit anchors without executing Python.

`@footnote ID | Text` is a top-level page definition, with an alphanumeric ID allowing hyphens and underscores. Use `[^ID]` references in body paragraphs, lists, Markdown tables and blockquotes, including included and generated Markdown. Footnote text supports inline Markdown, and numbered notes and per-reference backlinks are generated at the end of the page. References use first-occurrence order; code, headings and nested inline styles remain literal. Rendering rejects missing, duplicate or unused definitions; definition syntax and duplicates are checked during source validation as well. A note belongs only to its own page.

`@toc-depth 2|3|4` is a page setting; it limits the visible heading levels in the table of contents without changing heading IDs or the search index. The default is four. These features work in the interactive and script-free runtime. See the [live reference example](https://scriptobello.vercel.app/authoring/#references-and-permanent-links) or run `scriptobello examples/references.py --check-links`.


## Authoring for humans and AI agents

Discover recognized macro names and public signatures with the versioned JSON catalog: `python -m scriptobello --schema` or `scriptobello.get_schema()`. Validate source alone with `python -m scriptobello web.py --diagnose` or `scriptobello.diagnose_document("web.py")`. The report contains a success flag, source-stage diagnostics with line numbers when available, and parsed metadata. It does not execute Python or write files. CLI render/link checks and serving execute trusted documents. The [agent guide](https://scriptobello.vercel.app/agents/) provides the recommended workflow.
