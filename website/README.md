# Official ScriptoBello documentation project

This is the maintained source for the future official website. It is written using ScriptoBello itself: `scriptobello_web.py` contains the complete website, generated from `site.template`, the reusable Markdown fragments under `content/`, the changelog and the current library version, and the API page is generated from the installed package with `@autodoc scriptobello`. There is no separate frontend framework.

**Private preparation only.** No Vercel project or deployment has been created. The future public build is explicitly blocked until the package and legal documents are reviewed and launch is authorized.

## Local development

From the repository root, using the editable library:

```bash
pip install -e .
python -m scriptobello website/scriptobello_web.py
python website/build.py
```

The last command checks local links and exports to `website/public/` (ignored by Git). The local preview clearly labels the draft content; it is not intended for public production hosting.

Edit `site.template` for navigation and global settings and the corresponding Markdown file under `content/` for the text. Then regenerate the checked-in, portable entry point:

```bash
python website/sync_docs.py
python website/sync_docs.py --check
```

Do not edit the generated document manually. The generator embeds all Markdown fragments, the changelog, the matching package version and a deterministic fingerprint of the Python library source. It fails if the package metadata and version constant differ. CI fails when the entry point is stale, including after any runtime source change. Maintain the guide text and changelog as part of each change; synchronization is not a substitute for writing descriptions of new features. The generated document requires only the matching ScriptoBello package and can be copied to another directory; it has no local Markdown dependencies. The copyright, terms and privacy pages are linked from the footer rather than primary navigation.

Run `python website/sync_docs.py --check` and `python -m scriptobello website/scriptobello_web.py --check-links` before committing a change. The repository CI validates this site without deploying it. The browser job also builds the site, tests its legal links, themes, API and mobile layout, and uploads a private preview artifact containing the generated HTML, the standalone source and five real Chromium screenshots.

## Launch procedure — only after PyPI publication

1. Confirm the PyPI release and package ownership, then set the exact published version in `requirements.txt`. Regenerate `scriptobello_web.py` for that version and commit the file. Do not substitute an editable install or a Git ref in production.
2. Choose and publish the project's software license. Review and finalize the legal documents, verified operator/contact, privacy details and other outstanding launch requirements. Update the copyright page and status text; remove draft markers only after actual review. Regenerate the document again.
3. In `release.json`, record the exact approved version and set `pypi_verified`, `legal_reviewed` and `public_site_approved` to true only after the corresponding checks and explicit owner approval.
4. Create a Vercel project (proposed name: **scriptobello-docs**) from the approved repository and set its Root Directory to `website`. Use the Other framework preset. The checked-in `vercel.json` pins the build to the released PyPI package, validates the gate before installation and generates static HTML in `public`. Python 3.12 is the intended build runtime. Verify the actual runtime and project settings during the first protected preview.
5. Review the protected preview (navigation, responsive layout, generated API, links, themes, privacy/hosting settings and footer). Confirm deployment checks and the final approved commit before promoting to production.
6. Only after the public website is confirmed, add its actual URL to the package metadata, README and subsequent release descriptions.

The install command explicitly uses the public PyPI index in an isolated virtual environment. The build rechecks the approved version, rejects a local/editable installation for production, runs ScriptoBello's link audit and builds static HTML. No Vercel functions, database, analytics or tracking scripts are configured. No deployment credentials belong in this repository.

## References

- [Vercel build configuration](https://vercel.com/docs/builds/configure-a-build)
- [Vercel static configuration](https://vercel.com/docs/project-configuration/vercel-json)
- [Vercel build image](https://vercel.com/docs/builds/build-image)
- [Vercel privacy notice](https://vercel.com/legal/privacy-notice)
- [EU General Data Protection Regulation](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
