## Installation

ScriptoBello requires Python 3.11 or later. The standard installation has no mandatory third-party runtime dependencies. The release-status notice on the [home page](/) explains current availability.

For development in a project checkout:

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
pip install -e .
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

After the public package has been published, install it from PyPI:

```bash
pip install scriptobello
```

Optional extras: `scriptobello[plots]` adds Matplotlib, and `scriptobello[dev]` adds the browser, packaging and release tools. In a checkout, use `pip install -e ".[plots]"` or `pip install -e ".[dev]"`.

## Start with a template

```bash
scriptobello web.py --init --template website --color "#8B5CF6"
scriptobello web.py
```

Choose docs for a package documentation starter or report for a data-driven example. Add --format python for a valid native Python file. The command creates a single .py file and refuses to overwrite anything already there.

## Your first website

Save this as **web.py**:

```python
import scriptobello

@title Hello, web
@color #8B5CF6
@hero My first website

Write normal text with **bold** and links.
@button Explore | https://example.com/
```

Run it with ScriptoBello, not the ordinary Python interpreter:

```bash
scriptobello web.py
# equivalent
python -m scriptobello web.py
```

Open the local address displayed in the terminal. The preview rebuilds in memory as you save changes; it does not create HTML files. Use `python -m scriptobello web.py --serve` to serve directly in memory without an output directory, `--build --output public` for optional static HTML, and `--check-links` to validate local links before publishing.

## Two authoring modes

Direct mode is ScriptoBello's publication syntax with prose and macros. The primary extension is .py. Leading single-line imports and explicit Python blocks execute in a shared namespace, but the complete document is interpreted by ScriptoBello. Standard Python linters and formatters may reject direct documents.

Native mode uses ordinary Python with top-level comment directives, so it remains valid Python:

```python
import scriptobello

# @title: My site
# @hero: A native Python document
# Hello from Python.

if __name__ == "__main__":
    scriptobello.run()
```

Run the native example with `python web.py`. It serves a single snapshot; use the ScriptoBello CLI for automatic reload. Use `--format dsl` or `--format python` to override format detection. The legacy .sbd extension remains supported.

Normal Python code executes in trusted documents. Do not execute documents or imported packages you do not trust.

## Next steps

- [Authoring reference](/authoring/)
- [Python data and documentation](/data/)
- [Publication and validation](/publishing/)
