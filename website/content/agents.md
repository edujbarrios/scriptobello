ScriptoBello gives people and AI coding agents the same small authoring surface: a single `.py` document, Markdown and named macros. No frontend framework, generated HTML source or external model service is required.

## Discover the supported API

```bash
python -m scriptobello --schema
python -m scriptobello web.py --diagnose
```

The catalog includes a schema version, package version, a complete inventory of recognized macro names, examples of common macros, public function signatures and recommended commands. It is generated from the installed library rather than maintained as a separate list.

In ScriptoBello 0.1.3, examples supported in both source formats also provide a `native_example` field with copy-ready Python comment syntax. The catalog includes legal footer, SEO and data-download examples; use the macro's `formats` field to distinguish direct document syntax from native Python. These snippets demonstrate syntax, not default legal terms or permissions. See the [legal footer guide](/authoring/#footer-and-legal-links) for context.

```python
import scriptobello

catalog = scriptobello.get_schema()
report = scriptobello.diagnose_document("web.py")

if not report["ok"]:
    for issue in report["diagnostics"]:
        print(issue["code"], issue["line"], issue["message"])
```

The diagnostic report includes a source phase, success flag, optional line number, errors and document metadata. The CLI writes JSON on success and source errors and exits nonzero when source validation fails. It never executes Python code in the document or writes HTML; it can read declared local source assets. Source checks are not a security sandbox.

## Create and verify a single document

```bash
python -m scriptobello web.py --init --template report
python -m scriptobello web.py --diagnose
python -m scriptobello web.py --check-links
python -m scriptobello web.py --serve
```

Review generated code before running execution-based checks. CLI link validation and serving execute trusted Python. The programmatic rendering API instead accepts precomputed values, for example `render_pages("web.py", namespace={"sales": records})`. For native Python syntax use comment-based macros; direct macros are parsed by ScriptoBello. See the [authoring guide](/authoring/) and [Python API](/api/) for details.

The official site's machine-readable entry points are [llms.txt](https://scriptobello.vercel.app/llms.txt) and [schema.json](https://scriptobello.vercel.app/schema.json). They are read-only Python responses matching the deployed package version; neither accepts arbitrary code to execute.
