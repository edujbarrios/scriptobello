## CLI reference

```bash
scriptobello --version
scriptobello --help
scriptobello web.py
scriptobello web.py --no-reload
scriptobello web.py --format dsl
scriptobello web.py --host 127.0.0.1 --port 8080
scriptobello web.py --check
scriptobello web.py --check-links
scriptobello web.py --build --output public
```

The CLI starts a local development preview by default. It watches source and nearby supported local files, runs a fresh interpreter on rebuild, and keeps the last successful output if a rebuild fails. Edit the source and save again to recover. Use `--host` and `--port` to configure the development server and `--no-reload` to disable live rebuilding.

The preview server is for local development, not public production hosting. Execute only trusted documents.

## Validate and rebuild safely

The `--check` option executes and renders the document without writing generated pages. `--check-links` additionally audits generated local pages and fragment anchors, and exits nonzero when issues exist; it does not fetch external websites.

The static builder records generated-page hashes in an output manifest. It refuses to overwrite unrelated or manually edited output and removes obsolete files only if unchanged from the previous build. Choose a new output directory if necessary.

## Static deployment

```bash
scriptobello web.py --check-links
scriptobello web.py --build --output public
```

Deploy the generated directory to any static web host. Each page contains the styles, scripts, search index and embedded local assets required for viewing; a Python server is not required in production. External images and links still depend on their providers.

For Vercel, use the Other framework preset, point the build command at your ScriptoBello source, and set the output directory to your generated folder. See the [official Vercel build guide](https://vercel.com/docs/builds/configure-a-build).

The maintained official documentation project is in [website/](https://github.com/edujbarrios/scriptobello/tree/main/website). Its production configuration installs an explicitly pinned package from PyPI and builds with the same ScriptoBello CLI. It remains gated until the package's first public release and legal review are approved.

## Project limitations and support

ScriptoBello is for static publishing. Its Markdown subset is deliberately limited and plots are static images. Built-in interface labels currently support English and Spanish. The generated API reference documents supported public objects and directly declared class members.

See the [GitHub guide](https://github.com/edujbarrios/scriptobello/blob/main/docs/guide.md), [changelog](https://github.com/edujbarrios/scriptobello/blob/main/CHANGELOG.md) and [release checklist](https://github.com/edujbarrios/scriptobello/blob/main/RELEASING.md). Report bugs through the [project issues](https://github.com/edujbarrios/scriptobello/issues) when the repository is public; do not include sensitive information.

## Frequently asked questions

**Can I share the documentation as one file?** Yes. Copy scriptobello_web.py and install the matching version of the library, then run the file through the CLI. This includes the guides, examples, release history and legal information; API documentation is generated at build time.

**Why not execute the direct document using python web.py?** Direct macros and prose are ScriptoBello syntax, not Python grammar. Use the CLI or Python module command. For a standard Python executable, use native comment mode.

**Does my visitor need Python?** No. Only the build and development preview need Python. Static exports run as HTML in the browser.

**Can I keep a legal page out of navigation?** Yes, use the hidden page option and link to it from the footer. This does not restrict access.

**Will my website automatically follow the latest library version?** A generated site is a snapshot. Rebuild with the desired library version, and test before deploying. For the official documentation, regenerate its source with the synchronization script every time the library or guides change.
