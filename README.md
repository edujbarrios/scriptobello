# ScriptoBello

Write Python. Publish the web.

ScriptoBello is an experimental Python-native website and documentation generator. Write direct publication macros and prose, or write content as comments in an executable Python file. Mix in Python code and render its results on a website.

**Status:** private, pre-alpha development. The public release and open-source license will be decided later. Not published on PyPI.

## Development installation

With Python 3.11 or later, from a checkout of this repository:

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
pip install -e .
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

## Quickstart: direct ScriptoBello syntax

Save this as `web.sbd` (or `web.py` when you prefer that extension):

```text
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
scriptobello web.sbd
scriptobello web.sbd --build
# Equivalent:
python -m scriptobello web.sbd --build
```

A direct document is not valid Python syntax; use the ScriptoBello command
rather than `python web.sbd` or `python web.py`. The command recognises `.sbd`
and automatically detects direct directives in Python files that fail Python
syntax validation. `--format dsl` forces the direct format.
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

The first command starts a local development preview at http://127.0.0.1:8000. The second generates a static site in `_site/`.

Use `python -m scriptobello web.py --build` or `python -m scriptobello web.py` if you prefer the import-only source format; this executes the document's top-level Python code, without running its `if __name__ == "__main__"` block. Importing the package alone does not start a server.

Try the included multipage demo:

```bash
python examples/site.py
python examples/site.py --build
scriptobello examples/portfolio.sbd --build
```

## Initial syntax

In native mode, only top-level Python comment lines become content. Place a Markdown heading marker after the Python comment marker, e.g. `# ## Heading`. In native or direct mode, blank lines separate paragraphs. Inline bold, code and fenced code blocks are supported. This is a limited Markdown subset, not yet full Markdown.

| Directive | Purpose |
| --- | --- |
| `@title: My site` | Site title |
| `@color: #8B5CF6` | Generate an automatic light/dark palette |
| `@section: Heading` | Section heading |
| `@page: Name \| /path/` | Start a new page |
| `@hero: Title` | Hero heading |
| `@button: Label \| https://example.com` | Link button |
| `@table: records` | Table from a list of dictionaries or a compatible dataframe |
| `@autodoc: module` | Reference for public functions/classes in an imported module |

The first page must use `/`. Module and table names refer to variables in the document namespace; arbitrary expressions are not evaluated.

## Scope

- Self-contained static HTML per page; no runtime dependencies.
- Direct DSL and backwards-compatible Python native mode.
- Multipage navigation, basic markup, buttons, tables, introductory autodoc.
- Single-seed palettes, dark-first themes and a persistent light/dark toggle.
- Local HTTP preview with no live reload for now; do not use the development server in production.
- Run only trusted source files: Python code executes normally.
- Planned: complete Markdown, richer docstrings and API reference, plots, search, live reload, production deployment documentation and an open-source release.

## Tests

```bash
python -m unittest discover -s tests -v
```

Optional JavaScript runtime smoke test (requires Node.js):

```bash
scriptobello examples/portfolio.sbd --build
node tests/test_theme_runtime.cjs _site
```

This tests the generated toggle scripts with a simulated DOM and storage.
