# Release checklist

ScriptoBello is private and is not published to PyPI. The current development version is 0.1.0, a candidate for the initial stable release.
The repository advertises beta status until the final review; publication is a
separate, manual decision. Verify the current commit's compatibility, browser,
and packaging quality checks rather than relying on earlier results.

## Local verification

1. Install in editable mode: `pip install -e .`. For the complete development toolkit, use `pip install -e ".[dev]"` and install Chromium with Playwright.
2. Run `python -m unittest discover -s tests -v`.
3. Run `scriptobello examples/portfolio.py --check-links` and `scriptobello examples/readme_advanced.py --check-links`; repeat the audit for any site intended for publication. Build the examples and run the Python Playwright browser checks documented in the user guide. Validate the approved Python Vercel application with `python -m website.runtime --check`.
4. Run `python scripts/check_release.py` to build and install a wheel in a
   fresh virtual environment. No upload is performed.
5. Check native Python and direct macro documents, both color themes,
   layout on phone and desktop, keyboard navigation, search and live reload in
   real browsers. Confirm the result on supported Python versions and operating
   systems, not only the development machine.
6. Review public APIs, docstrings, diagnostics, package metadata and changelog.
   Document known limitations explicitly. Change the development-status classifier to Production/Stable only once the final release candidate is approved.

## Maintain the official documentation with every change

- Update the Markdown guide fragments in `website/content/` and `CHANGELOG.md` alongside runtime changes. Keep code examples and the user guide accurate.
- Keep the version in `pyproject.toml` and `scriptobello.__version__` identical. Run `python website/sync_docs.py` and commit the regenerated `website/scriptobello_web.py`. CI checks the entry point for freshness, matching its version and runtime source fingerprint.
- Run `python website/build.py` to validate and build the ten documentation pages. Run the browser and wheel tests (including the standalone document).
- The site is authored entirely with ScriptoBello, and the API page comes from the installed library.

## Before publishing 0.1.0

- Regenerate and review the quickstart screenshot using `python scripts/capture_quickstart.py` (Playwright/Chromium). For additional sample screenshots, use
  `python scripts/capture_readme.py` (requires Playwright, Chromium and
  Matplotlib). Run `python scripts/check_official_site.py` to refresh the official documentation screenshot too. The private GitHub README uses relative image paths; once the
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

## Development preview and final documentation

Follow [the Vercel project guide](website/README.md). Select the approved software license, review draft terms and privacy details and confirm operator/contact information; review the final website content. After verifying the release on PyPI, pin that exact version in `website/requirements.txt`, regenerate the documentation, and record approval in `website/release.json`. The approved development preview at scriptobello.vercel.app runs directly from the bundled repository before publication. Configure the Vercel Python function to install the exact pinned PyPI release only after approval and verify its installed distribution against the final gate. Remove the noindex directive and draft markers, validate the final preview and authorize the release. Never put deployment credentials in source control. The hosting configuration never publishes packages to PyPI.
