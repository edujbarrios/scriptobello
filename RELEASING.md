# Release checklist

ScriptoBello is private and is not published to PyPI. The current version is 0.1.0, the stable initial version within the documented
feature scope. The release candidate passed the compatibility, browser and
packaging quality checks; publication is a separate, manual decision.

## Local verification

1. Install in editable mode: `pip install -e .`. For the complete development toolkit, use `pip install -e ".[dev]"` and install Chromium with Playwright.
2. Run `python -m unittest discover -s tests -v`.
3. Run `scriptobello examples/portfolio.py --check-links` and `scriptobello examples/readme_advanced.py --check-links`; repeat the audit for any site intended for publication. Build the examples and run the Node runtime smoke tests documented in README.
4. Run `python scripts/check_release.py` to build and install a wheel in a
   fresh virtual environment. No upload is performed.
5. Check native Python and direct macro documents, both color themes,
   layout on phone and desktop, keyboard navigation, search and live reload in
   real browsers. Confirm the result on supported Python versions and operating
   systems, not only the development machine.
6. Review public APIs, docstrings, diagnostics, package metadata and changelog.
   Document known limitations explicitly.

## Before publishing 0.1.0

- Regenerate and review the README screenshots using
  `python scripts/capture_readme.py` (requires Playwright, Chromium and
  Matplotlib). The private GitHub README uses relative image paths; once the
  repository is public, verify the PyPI description with public absolute
  image and documentation URLs before uploading.
- Decide and add an open-source license with the repository owner's approval.
- Confirm that the desired PyPI project name is available and that the owner
  controls the publication account.
- Audit the repository for credentials, personal data and private content.
- Confirm that the final version's compatibility and browser verification passes.
- Verify that the final version in project metadata and the library version constant is 0.1.0.
- Build both source distribution and wheel and validate their metadata, for
  example with `python -m build` and `python -m twine check dist/*` after
  installing these optional release tools.
- Review the artifacts and release notes; publish only after explicit approval.
  This repository has no automatic publishing workflow.

Known scope limits: direct-macro documents are interpreted by ScriptoBello
rather than the standard Python parser; the Markdown engine supports a
documented subset; automatic package discovery imports trusted modules;
Matplotlib is optional; the preview server is for local development.
