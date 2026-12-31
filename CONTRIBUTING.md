# Contributing to ScriptoBello

ScriptoBello welcomes developers, writers, researchers, educators and anyone who publishes with Python. You can start by trying an example and reporting what could be clearer.

## Choose a contribution

- **Documentation or examples:** improve an explanation, add a small runnable example, or fix a broken link.
- **Components and accessibility:** improve an existing layout, keyboard navigation, contrast or narrow-screen behavior.
- **Library:** suggest a macro, improve validation or fix a reproducible issue.
- **Testing:** add cases for an edge case, regression or platform-specific problem.

For a bug, include the installed version, Python version, operating system, a minimal document, expected behavior and actual output. Never include secrets or private data. For larger changes, discuss the idea in an issue before investing in an implementation.

## Set up the project

Fork the repository, clone your fork and create a topic branch. With Python 3.11 or newer, from the repository root:

```bash
python -m venv .venv
```

Activate the environment for your platform, then run:

```bash
python -m pip install -e ".[dev]"
python -m unittest discover -s tests -v
python -m playwright install chromium webkit
```

Use the [architecture overview](README.md#how-it-is-built) to find the relevant module. `python -m scriptobello --schema` lists the current macros and Python APIs. Only execute trusted source.

## Before opening a pull request

- Keep the change focused, with tests for new behavior.
- For UI changes, check narrow and wide layouts, light and dark themes, keyboard navigation and overflow.
- Update the authoring reference and changelog for user-facing changes. Edit `website/site.template` and `website/content/`, then regenerate the document.
- Keep the README quickstart identical to `examples/readme_quickstart.py` and compatible with the published PyPI version. Recreate its screenshot with `python scripts/capture_quickstart.py` against that version if the example changes.

```bash
python website/sync_docs.py
python website/sync_docs.py --check
python -m scriptobello website/scriptobello_web.py --check-links
python -m website.runtime --check
python scripts/check_official_site.py
```

Open a pull request explaining the problem, your changes and how you tested them. Screenshots are especially helpful for visual changes. Be respectful and constructive when reviewing or discussing work.

Contributing does not require publishing a package. Releases and the production website are maintained separately from development previews. See the [license notices](README.md#learn-more) for code and documentation terms.
