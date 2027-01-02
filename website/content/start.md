## 1. Install ScriptoBello

ScriptoBello requires Python 3.11 or later. Install it from PyPI:

```bash
pip install scriptobello
```

The standard package requires no third-party runtime dependencies.

This guide targets ScriptoBello 0.1.3. If you already have an earlier version, upgrade and verify it:

```bash
python -m pip install --upgrade scriptobello
python -m scriptobello --version
```

To reproduce these examples with the exact release, install `scriptobello==0.1.3`. See the [complete release notes](/releases/).

### Optional: create a virtual environment

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
pip install scriptobello
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

Optional extras: install `scriptobello[plots]` for Matplotlib or `scriptobello[dev]` for development tools.

## 2. Create your first document

Save this as **hello.py**:

```python
import scriptobello

@title My first site
@color #40E0D0
@hero Hello, Python!

Welcome to my website.
```

Your website lives in this single .py file. ScriptoBello interprets direct macros; CPython alone does not.

## 3. Run your website

From the same directory, run:

```bash
python -m scriptobello hello.py
```

Open the local address printed in the terminal. The preview rebuilds in memory as you save changes; no generated HTML files are needed.

[Explore components](/authoring/) · [Deployment guide](/publishing/)

## Start with a template

Prefer a ready-made document? Generate one:

```bash
scriptobello web.py --init --template website --color "#8B5CF6"
scriptobello web.py
```

Choose the `docs` or `report` template for documentation or data. Add `--format python` for a native Python file. Existing files are never overwritten.

**Unreleased development features:** the checkout adds a two-page `portfolio` template (Home and Selected work) and upgrades `report` with a comparison KPI, chart and data table. Try `scriptobello portfolio.py --init --template portfolio` from the development checkout. The stable PyPI version does not yet include these changes.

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

## Start a dashboard (development preview)

Create a working dashboard from the development checkout.

```bash
scriptobello dashboard.py --init --template dashboard
scriptobello dashboard.py
```

Replace the example `weeks` records with at least two weeks in chronological order. The total, latest week comparison, target progress, grouped chart and searchable table all use those records. The CSV button publishes the entire dataset. Remove the `@download-data` line if you do not want a download. Use `--format python` with the initialization command to generate native Python comments.
