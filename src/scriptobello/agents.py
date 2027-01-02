"""Discover the authoring surface and validate source without running document code."""
from pathlib import Path
import inspect
import re

from .source import _CODE_SHORTCUTS, _DIRECTIVES
from .starter import STARTER_TEMPLATES

# An introductory, tested subset with copy-ready syntax. The parser supplies
# the complete inventory, so newly added macros are never silently omitted.
_QUICK_SYNTAX = {
    "title": "@title My site",
    "color": "@color #40E0D0",
    "copyright": "@copyright 2026 | Your name",
    "rights": "@rights All rights reserved",
    "license": "@license MIT",
    "terms": "@terms /terms/",
    "privacy": "@privacy /privacy/",
    "cookies": "@cookies /cookies/",
    "legal": "@legal /legal/",
    "contact": "@contact hello@example.com",
    "footer-link": "@footer-link Source | https://example.com/project",
    "base-url": "@base-url https://example.com/docs/",
    "robots": "@robots noindex",
    "seo-title": "@seo-title Documentation",
    "seo-description": "@seo-description Learn how to use this project",
    "download-data": "@download-data sales.csv | sales | Download sales",
    "hero": "@hero Title | Subtitle",
    "hero-style": "@hero-style spotlight",
    "hero-size": "@hero-size compact",
    "hero-align": "@hero-align center",
    "hero-kicker": "@hero-kicker Python-native documentation",
    "hero-image": "@hero-image cover.png | Screenshot of the project",
    "hero-command": "@hero-command pip install scriptobello",
    "hero-action": "@hero-action Get started | /guide/ | primary",
    "section-style": "@section-style accent",
    "section-index": "@section-index inline",
    "width": "@width reading",
    "page-density": "@page-density compact",
    "banner": "@banner Ready to start? | accent\nRead the guide.\n@button Open guide | /guide/\n@end",
    "comparison": "@comparison Publishing modes | Feature | Static HTML | Python server\n@compare Python at request time | No | Yes\n@end",
    "compare": "@compare Python at request time | No | Yes",
    "glossary": "@glossary Key terms\n@definition Macro | A declarative authoring directive\n@end",
    "definition": "@definition Macro | A declarative authoring directive",
    "highlights": "@highlights Project summary\n@highlight Format | Portable HTML\n@end",
    "highlight": "@highlight Format | Portable HTML",
    "link-list": "@link-list Resources\n@link-item Guide | /guide/ | Installation instructions\n@end",
    "link-item": "@link-item Guide | /guide/ | Installation instructions",
    "page-browser-title": "@page-browser-title Installation | My project",
    "page-robots": "@page-robots noindex",
    "accordion": "@accordion Configuration\n@panel Basics | open\nStart here.\n@end\n@panel Advanced\nMore options.\n@end\n@end",
    "panel": "@panel Advanced\nMore options.\n@end",
    "page-seo-title": "@page-seo-title Installation guide",
    "page-seo-description": "@page-seo-description Install and configure the library",
    "page-seo-image": "@page-seo-image https://example.com/guide.png",
    "page": "@page Guide | /guide/",
    "section": "@section Overview",
    "subsection": "@subsection Details",
    "heading-id": "@heading-id 2 | setup | Installation",
    "anchor": "@anchor download",
    "heading-links": "@heading-links on",
    "text-align": "@text-align justify",
    "page-text-align": "@page-text-align start",
    "back-to-top": "@back-to-top on",
    "nav-label": "@nav-label API",
    "toc-state": "@toc-state closed",
    "details-open": "@details-open Installation notes\nRead these before starting.\n@end",
    "toc-depth": "@toc-depth 3",
    "updated": "@updated 2026-12-29",
    "button": "@button Get started | /guide/",
    "footnote": "@footnote source | Note text",
    "python": "@python\nvalues = [1, 2, 3]\n@end",
    "code": "@code python\nprint('example')\n@end",
    "metric": "@metric total | Total sales",
    "data-table": "@data-table records | Sales overview | Month, Sales",
    "metric-goal": "@metric-goal current | target | Monthly visits",
    "metric-change": "@metric-change current | previous | Sales | Previous month",
    "checklist": "@checklist Release checklist\n@check done | Write docs\n@check pending | Review links\n@end",
    "check": "@check blocked | Deploy | Waiting for approval",
    "table": "@table records | Sales overview | Month, Sales",
    "progress": "@progress 3 | 5 | Tasks completed",
    "chart-series": "@chart-series line | sales | Month | Actual, Target | Monthly results",
    "chart": "@chart bar | sales | Month | Sales | Monthly sales",
    "runtime": "@runtime static",
    "theme": "@theme dark",
    "end": "@end",
}


_DIRECT_ONLY = _CODE_SHORTCUTS | {"python", "exec", "code"}
for _language in _CODE_SHORTCUTS:
    if _language in {"semauri", "suri"}:
        _sample = 'let name be "Ada".\nprint name.'
    elif _language == "html":
        _sample = "<p>Hello</p>"
    elif _language == "css":
        _sample = "p { color: teal; }"
    elif _language in {"ts", "tsx", "typescript"}:
        _sample = "const count: number = 3;"
    else:
        _sample = "const count = 3;"
    _QUICK_SYNTAX[_language] = f"@{_language}\n{_sample}\n@end"


def get_schema() -> dict:
    """Return a versioned, JSON-serializable discovery catalog for humans and AI agents.

    Returns:
        Package and catalog versions, accepted source formats, the complete
        macro-name inventory, examples for common macros, public Python API
        signatures, CLI workflows and the document execution boundary.

    Notes:
        No document is read or executed. Macro examples describe a subset of
        the grammar; native-compatible examples also include comment syntax.
        The source checker remains the authoritative validator.
    """
    import scriptobello

    return {
        "schema_version": 1,
        "package": "scriptobello",
        "package_version": scriptobello.__version__,
        "source_formats": ["dsl", "python"],
        "primary_extension": ".py",
        "starter_templates": list(STARTER_TEMPLATES),
        "documentation": "https://scriptobello.vercel.app/agents/",
        "macros": [
            {"name": name, "directive": "@" + name,
             **({"example": _QUICK_SYNTAX[name]} if name in _QUICK_SYNTAX else {}),
             **({"native_example": "\n".join("# " + line for line in _QUICK_SYNTAX[name].splitlines())}
                if name in _QUICK_SYNTAX and name not in _DIRECT_ONLY else {}),
             "formats": ["dsl"] if name in _DIRECT_ONLY else ["dsl", "python"]}
            for name in sorted(_DIRECTIVES | {"python"})
        ],
        "api": [
            {"name": name, "signature": str(inspect.signature(getattr(scriptobello, name))),
             "summary": (inspect.getdoc(getattr(scriptobello, name)) or "").split("\n", 1)[0]}
            for name in sorted(scriptobello.__all__)
        ],
        "commands": {
            "lookup": "python -m scriptobello --macro metric",
            "discover": "python -m scriptobello --schema",
            "initialize": "python -m scriptobello web.py --init --template report",
            "diagnose": "python -m scriptobello web.py --diagnose",
            "inspect": "python -m scriptobello web.py --inspect",
            "validate_trusted": "python -m scriptobello web.py --check-links",
            "serve_trusted": "python -m scriptobello web.py --serve",
        },
        "execution": {
            "schema": False, "diagnose": False, "inspect": False,
            "check_source": False, "check_links_cli": True, "serve_cli": True,
            "warning": "Only execute trusted documents. Source checks are not a sandbox and may read declared local files.",
        },
    }


def diagnose_document(source: str | Path, *, source_format: str = "auto") -> dict:
    """Check document source and return a machine-readable success or failure.

    Args:
        source: Local Python or ScriptoBello document.
        source_format: Auto-detect, python or dsl.

    Returns:
        A JSON-serializable report with ok, phase, diagnostics, and metadata
        when valid. Each diagnostic has a code, message and optional line.

    Notes:
        Does not execute Python or write files. Render-time data values,
        generated links and runtime errors require separate validation.
    """
    from . import inspect_document

    report = {"schema_version": 1, "ok": False, "phase": "source",
              "executed": False, "diagnostics": [], "document": None}
    try:
        report["document"] = inspect_document(source, source_format=source_format)
    except (OSError, ValueError, SyntaxError) as exc:
        message = str(exc)
        match = re.search(r":(\d+):\s", message)
        line = exc.lineno if isinstance(exc, SyntaxError) else int(match[1]) if match else None
        report["diagnostics"].append({
            "code": "python_syntax" if isinstance(exc, SyntaxError) else
                    "source_io" if isinstance(exc, OSError) else "invalid_source",
            "message": message,
            "line": line,
        })
    else:
        report["ok"] = True
    return report
