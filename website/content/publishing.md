## CLI reference

```bash
scriptobello --version
scriptobello --help
scriptobello web.py
python -m scriptobello web.py --serve
scriptobello web.py --no-reload
scriptobello web.py --format dsl
scriptobello web.py --host 127.0.0.1 --port 8080
scriptobello web.py --check-source
scriptobello web.py --check
scriptobello web.py --check-links
scriptobello web.py --build --strict --output public
scriptobello web.py --archive site.zip
```

The CLI starts a local development preview by default. It watches source and nearby supported local files, runs a fresh interpreter on rebuild, and keeps the last successful application in memory if a rebuild fails. No temporary HTML output is generated, even in live-reload mode. Edit the source and save again to recover. In script-free mode, refresh the browser manually to rebuild. Use `--host` and `--port` to configure the development server and `--no-reload` to disable live rebuilding.

The preview and built-in WSGI server are for local development. Execute only trusted documents. For production, deploy the WSGI application below to a managed server.

## Validate and rebuild safely

Unknown macros report the source line and suggest a similar macro when available. The `--check-source` option checks document structure, compiles Python syntax without running it and validates local Markdown includes. It does not import user modules or validate runtime values and links. The `--check` option executes and renders the document without writing generated pages. `--check-links` additionally audits generated local pages and fragment anchors, and exits nonzero when issues exist; it does not fetch external websites.

A strict static build renders once, checks links and only writes output after that audit succeeds. The static builder records generated-page hashes in an output manifest. It refuses to overwrite unrelated or manually edited output and removes obsolete files only if unchanged from the previous build. Rebuilding leaves byte-identical pages, downloads and the manifest untouched, preserving their modification times. Choose a new output directory if necessary.

## Serve directly from Python

```bash
python -m scriptobello web.py --serve
```

This runs the document once and serves pages and explicitly opted-in downloads from memory. It does not create an HTML output folder. Restart to pick up source or data changes. The default live-reload preview also serves from memory, and static export is optional.

For production, expose a WSGI app from Python:

```python
import scriptobello

app = scriptobello.create_app("web.py", execute=True)
```

Use a trusted document with execute=True, or supply precomputed values with namespace=values (the default never executes document code). The app prepares a snapshot per process, validates links by default, serves GET and HEAD, and returns branded, responsive 404 and 405 pages for unknown paths and unsupported methods. Error pages use the document’s color, default theme and language, and link back to its homepage. It never uses an HTTP request to select or execute source files. A WSGI host, such as Vercel's Python Functions runtime, serves the app; the browser receives HTML responses, not Python code.

## Optional browser caching

By default, the Python app sends Cache-Control: no-store. For public, read-only snapshots, opt into private browser revalidation:

```python
import scriptobello

app = scriptobello.create_app("web.py", execute=True, cache=True)
```

With cache=True, each successful page or download includes an ETag based on its content. A matching If-None-Match request receives a 304 response with no body; changed content receives a new ETag and a normal response. Caches must revalidate every request, and shared caches are never enabled. Leave this option disabled for sensitive data. This does not refresh Python values: restart the app to create a new snapshot.

[Try the branded 404 page](https://scriptobello.vercel.app/this-page-does-not-exist/).

## Deploy a Python app to Vercel

For a project with an installed ScriptoBello package, put the document in web.py and create api/index.py:

```python
from pathlib import Path
import scriptobello

app = scriptobello.create_app(
    Path(__file__).resolve().parents[1] / "web.py",
    execute=True,
)
```

Use the Other framework preset with a catch-all rewrite to the Python function. Set the static output directory to an empty public directory (keep a .gitkeep file in Git), not the repository root.

```json
{
  "framework": null,
  "functions": {
    "api/index.py": {"includeFiles": "web.py"}
  },
  "rewrites": [
    {"source": "/", "destination": "/api/index"},
    {"source": "/(.*)", "destination": "/api/index"}
  ],
  "outputDirectory": "public"
}
```

Declare the exact installed ScriptoBello version from PyPI in requirements.txt. Vercel imports the WSGI callable; do not launch a persistent development server from a serverless function. Read the [Python runtime documentation](https://vercel.com/docs/functions/runtimes/python/api-directory).

The [official development preview](https://scriptobello.vercel.app) uses the exact pinned PyPI package and the same WSGI API, with an approval gate and freshness check. Unreleased pull-request previews use the matching source checkout; production does not change until a new package has been explicitly published and verified. [Download the standalone source](/scriptobello_web.py). The site has no generated HTML deployment directory; only the explicitly published source and data are downloadable.

## Static deployment

```bash
scriptobello web.py --check-links
scriptobello web.py --build --strict --output public
```

Deploy the generated directory to any static web host. Links to generated directory routes and explicit `/route/index.html` filenames are rewritten relatively, including their query strings and fragments, so exported sites also work below a subdirectory or from local files. Each page contains its styles and embedded local assets; interactive mode also includes browser scripts and a search index. Add `@runtime static` to omit every script. A Python server is not required in production. External images and links still depend on their providers.

Use `--archive site.zip` to create a portable ZIP of rendered pages and opt-in assets. Links are always validated before export; existing archives are never overwritten. Identical rendered inputs produce identical archive bytes. From Python, use `scriptobello.export_zip(source, output, namespace=values)` to export without executing document code.

The static alternative on Vercel can still use the Other framework preset with a build command and generated output folder. See the [official Vercel build guide](https://vercel.com/docs/builds/configure-a-build).

## Inspect a document

Use `scriptobello web.py --inspect` to print JSON metadata, including page routes, navigation visibility, width, component counts and planned output assets. Python code is never executed for this operation. From Python, call `scriptobello.inspect_document("web.py")`. This is a structural inspection; use `--check-links` to execute and audit a trusted document's generated output.

## Project limitations and support

ScriptoBello serves read-only document snapshots in Python and can also export static sites. The package, tests, browser checks and build tools use Python; no separate Node/npm installation is required. Its Markdown subset is deliberately limited and plots are static images. Built-in interface labels currently support English and Spanish. The generated API reference documents supported public objects and directly declared class members.

See the [GitHub guide](https://github.com/edujbarrios/scriptobello/blob/main/docs/guide.md), [changelog](https://github.com/edujbarrios/scriptobello/blob/main/CHANGELOG.md). Report bugs through the [project issues](https://github.com/edujbarrios/scriptobello/issues); do not include sensitive information.

## Frequently asked questions

**Can I share the documentation as one file?** Yes. Copy scriptobello_web.py and install the matching version of the library, then run the file through the CLI. This includes the guides, examples, release history and legal information; API documentation is generated when the app or export is prepared.

**Why not execute the direct document using python web.py?** Direct macros and prose are ScriptoBello syntax, not Python grammar. Use the CLI or Python module command. For a standard Python executable, use native comment mode.

**Does my visitor need Python?** No. Python runs on the publishing server or during a static export; visitors receive ordinary web responses.

**Can I keep a legal page out of navigation and search?** Yes, use the hidden page option, add `@search off` after its page directive and link it from the footer. This does not restrict access or change search-engine metadata.

**Will my website automatically follow the latest library version?** A generated site is a snapshot. Rebuild with the desired library version, and test before deploying. For the official documentation, regenerate its source with the synchronization script every time the library or guides change.

## Search-engine metadata and sitemap

Use the actual public URL with `@base-url https://example.com/docs/` and give each page a specific description with `@page-description`. This emits escaped canonical and Open Graph metadata plus sitemap.xml for all generated pages. Links to the sitemap are rewritten like page links. The normal static build preserves an author-owned sitemap and removes an obsolete generated sitemap only if unchanged. Use `@robots noindex` for the development preview; crawler instructions do not protect private content.


### Social previews

```python
@seo-title Example project
@seo-description Documentation and examples
@seo-image https://example.com/preview.png
```

These optional site-wide macros enable Open Graph previews without requiring a base URL, or customize the existing metadata when one is present. The SEO title leaves the browser title unchanged. The SEO description overrides all page descriptions; omit it to retain page-specific summaries. ScriptoBello 0.1.3 supports `@page-seo-title`, `@page-seo-description`, and `@page-seo-image` after the page directive to override site-wide social settings for that page only. The browser title remains unchanged; the image must be an absolute HTTP(S) URL. Images must use absolute HTTP(S) URLs without credentials or whitespace. No image is fetched by ScriptoBello. In ScriptoBello 0.1.3, `@page-browser-title Text` changes the HTML title without changing navigation labels; an explicit social title still takes precedence for Open Graph. Use `@page-robots noindex` to omit a single page from the sitemap and send noindex/nofollow in HTML and HTTP headers (including conditional requests). Site-wide noindex always takes precedence. These controls are not access control.


### Explicit modification dates in a sitemap

Use `@page-updated 2026-12-29` for a page whose content was modified on that date. When a sitemap is enabled, only pages with this explicit setting receive a lastmod element. The date is not generated at build time or derived from individual `@updated` section annotations. This is separate from the server's cache revalidation and robots settings.

In the development checkout, local link audits suggest similar generated routes and anchors for likely typos. Anchor suggestions are scoped to the destination page. Review each suggestion and edit the source. Broken links still fail strict builds.
