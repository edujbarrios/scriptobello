# Release checklist

ScriptoBello is private and is not published to PyPI. The current version is
a release candidate, not a declaration of final stability.

## Local verification

1. Install in editable mode: `pip install -e .`.
2. Run `python -m unittest discover -s tests -v`.
3. Build the examples and run the Node runtime smoke tests documented in README.
4. Run `python scripts/check_release.py` to build and install a wheel in a
   fresh virtual environment. No upload is performed.
5. Check native Python and direct macro documents, both color themes,
   layout on phone and desktop, keyboard navigation, search and live reload in
   real browsers. Confirm the result on supported Python versions and operating
   systems, not only the development machine.
6. Review public APIs, docstrings, diagnostics, package metadata and changelog.
   Document known limitations explicitly.

## Before releasing 0.1.0

- Decide and add an open-source license with the repository owner's approval.
- Confirm that the desired PyPI project name is available and that the owner
  controls the publication account.
- Audit the repository for credentials, personal data and private content.
- Complete the compatibility and browser verification above.
- Set the final version in the project metadata and library version constant.
- Build both source distribution and wheel and validate their metadata, for
  example with `python -m build` and `python -m twine check dist/*` after
  installing these optional release tools.
- Review the artifacts and release notes; publish only after explicit approval.
  This repository has no automatic publishing workflow.

Known scope limits: direct-macro documents are interpreted by ScriptoBello
rather than the standard Python parser; the Markdown engine supports a
documented subset; automatic package discovery imports trusted modules;
Matplotlib is optional; the preview server is for local development.
