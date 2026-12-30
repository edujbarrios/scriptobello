# Official ScriptoBello documentation project

This is the maintained source for the official website. It is written using ScriptoBello itself: `scriptobello_web.py` contains the complete website, generated from `site.template`, the reusable Markdown fragments under `content/`, the changelog and the current library version, and the API page is generated from the installed package with `@autodoc scriptobello`. There is no separate frontend framework.

**Public development preview approved.** The Git-connected Vercel project is live at https://scriptobello.vercel.app and automatically rebuilds on matching published main-branch updates. Unreleased code builds a separate branch preview; production stays on the last verified PyPI deployment. The deployed preview uses the verified, pinned PyPI package, legal draft notices and noindex metadata. The final website launch remains blocked until the legal documents are reviewed and launch is authorized.

## Local development

From the repository root, using the published library:

```bash
pip install scriptobello
python -m scriptobello website/scriptobello_web.py --serve
python -m website.runtime --check --install-published
```

Both commands prepare and check the web application in memory. Omit --serve for an isolated, in-memory live-reload preview. The runtime has branded error pages and optional private conditional caching. An optional static export is available via `python website/build.py` (not used by Vercel). Both the local preview and the approved Vercel development preview retain draft notices on the legal pages.

Edit `site.template` for navigation and global settings and the corresponding Markdown file under `content/` for the text. Then regenerate the checked-in, portable entry point:

```bash
python website/sync_docs.py
python website/sync_docs.py --check
```

Do not edit the generated document manually. The generator embeds all Markdown fragments, the changelog, the matching package version and a deterministic fingerprint of the Python library source. It fails if the package metadata and version constant differ. CI fails when the entry point is stale, including after any runtime source change. Maintain the guide text and changelog as part of each change; synchronization is not a substitute for writing descriptions of new features. The generated document requires only the matching ScriptoBello package and can be copied to another directory; it has no local Markdown dependencies. The copyright, terms and privacy pages are linked from the footer rather than primary navigation.

Run `python website/sync_docs.py --check` and `python -m scriptobello website/scriptobello_web.py --check-links` before committing a change. The repository CI validates this site, including the same Python runtime check, without independently deploying it. The browser job serves the WSGI app directly, tests its legal links, themes, API and mobile layout, and uploads the standalone source and real Chromium screenshots.

## Vercel development preview

The repository-root configuration in [vercel.json](../vercel.json) uses a native Python function at [api/index.py](../api/index.py). Its WSGI entry point uses the exact pinned PyPI package on Vercel, or the bundled checkout for local source tests, and exposes the approved document through `scriptobello.create_app(..., execute=True)`. The build command `python3 -m website.runtime --check --deployment` installs the pinned PyPI wheel for production or validates the checkout on branch previews, and validates the approval gate, source revision and local links without writing generated HTML. The function prepares a fresh snapshot in memory on cold start. Vercel routes requests to the Python function; the static output directory is intentionally empty so the repository is not served as static files. Only declared pages and explicitly opted-in downloads are public. The official theme remains cyan #40E0D0. A small site-only reading-layout override in `website/presentation.py` improves mobile spacing while keeping the installed PyPI wheel unmodified. The published library uses MIT and its official documentation uses CC BY 4.0.

## Final documentation launch — only after PyPI publication

1. Confirm the PyPI release and package ownership, then set the exact published version in `requirements.txt`. Regenerate `scriptobello_web.py` for that version and commit the file. Do not substitute an editable install or a Git ref in production.
2. The source code uses MIT and original official documentation uses CC BY 4.0. Review and finalize the legal documents, verified operator/contact, privacy details and other outstanding launch requirements. Update the copyright page and status text; remove draft markers and the private noindex directive only after actual review. Regenerate the document again.
3. In `release.json`, record the exact independently verified source fingerprint (`published_source_revision`) and approved version and set `pypi_verified`, `legal_reviewed` and `public_site_approved` to true only after the corresponding checks and explicit owner approval.
4. The linked Vercel project uses the repository root and the Other framework preset. The Python function installs the exact approved PyPI version specified in website/requirements.txt and verifies the installed distribution with the release gate. The WSGI runtime continues serving pages in memory. Python 3.12 is the intended runtime. Confirm the final dependency and deployment settings.
5. Review the protected preview (navigation, responsive layout, generated API, links, themes, privacy/hosting settings and footer). Confirm deployment checks and the final approved commit before promoting to production.
6. Only after the public website is confirmed, add its actual URL to the package metadata, README and subsequent release descriptions.

The release gate checks the approved version and rejects a local/editable distribution. The deployed preview also uses that wheel; local source tests use the exact bundled checkout. No database, analytics or tracking scripts are configured. No deployment credentials belong in this repository.

## References

- [Vercel build configuration](https://vercel.com/docs/builds/configure-a-build)
- [Vercel static configuration](https://vercel.com/docs/project-configuration/vercel-json)
- [Vercel build image](https://vercel.com/docs/builds/build-image)
- [Vercel privacy notice](https://vercel.com/legal/privacy-notice)
- [EU General Data Protection Regulation](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
