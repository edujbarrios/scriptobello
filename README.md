# ScriptoBello

Write Python. Publish the web.

ScriptoBello is an experimental Python-native website and documentation generator. Write content as comments in an executable Python file, mix in real code and render its results on a website.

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

## Quickstart

```python
import scriptobello

# @title: My site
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
```

## Initial syntax

Only top-level Python comment lines become content. Place a Markdown heading marker after the Python comment marker, e.g. `# ## Heading`. Plain comments become paragraphs; blank comments separate paragraphs. Inline bold, code and fenced code blocks are supported. This is a limited Markdown subset, not yet full Markdown.

| Directive | Purpose |
| --- | --- |
| `@title: My site` | Site title |
| `@page: Name \| /path/` | Start a new page |
| `@hero: Title` | Hero heading |
| `@button: Label \| https://example.com` | Link button |
| `@table: records` | Table from a list of dictionaries or a compatible dataframe |
| `@autodoc: module` | Reference for public functions/classes in an imported module |

The first page must use `/`. Module and table names refer to variables in the document namespace; arbitrary expressions are not evaluated.

## Scope

- Self-contained static HTML per page; no runtime dependencies.
- Multipage navigation, basic markup, buttons, tables, introductory autodoc.
- Local HTTP preview with no live reload for now; do not use the development server in production.
- Run only trusted source files: Python code executes normally.
- Planned: complete Markdown, richer docstrings and API reference, themes, plots, search, live reload, production deployment documentation and an open-source release.

## Tests

```bash
python -m unittest discover -s tests -v
```
