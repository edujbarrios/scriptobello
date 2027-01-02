# Working with ScriptoBello

ScriptoBello is Python-native web publishing for humans and AI agents.

- Python 3.11+; install from PyPI with `pip install scriptobello`. For changes to the checkout, build and test the local source with `python -m pip install ".[dev]"`.
- Discover macro names, common syntax and API signatures: `python -m scriptobello --schema`.
- Inspect a document without execution: `python -m scriptobello web.py --diagnose`.
- Only execute trusted documents. CLI link audits and serving run document Python; diagnose does not execute it.
- Use direct macros in a `.py` document with the ScriptoBello command, or native Python comment mode.
- Keep the official website current with each library or UI change. Document new macros with examples, update the changelog and test the affected layouts in the same pull request.
- Edit `website/site.template` and `website/content/`, not the generated `website/scriptobello_web.py`. Run `python website/sync_docs.py`.
- Run `python -m unittest discover -s tests -v`, `python -m scriptobello website/scriptobello_web.py --check-links` and `python -m website.runtime --check`.
- Keep README's short Python quickstart identical to `examples/hello.py`. Keep the complete Project Atlas report in `examples/dashboard_quickstart.py`; recreate report screenshots with `python scripts/capture_quickstart.py`.
- Browser integration tests must use Python Playwright. Keep generated build outputs, caches and CI screenshots out of Git.
- Do not publish PyPI packages, change license, remove release safeguards or make the repository public without explicit maintainer approval.

- Use pull requests for changes. Do not trigger package publication merely by merging. Unreleased changes are previewed from the checkout, while Vercel production remains pinned to the verified PyPI source revision.
