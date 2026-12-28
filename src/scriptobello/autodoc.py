"""Create navigable API references from imported Python objects."""
from html import escape
import inspect
import importlib
import pkgutil
import re
import textwrap
from types import ModuleType

from .markup import markdown
from .navigation import Navigation

_SECTIONS = {"args": "Parameters", "arguments": "Parameters", "parameters": "Parameters",
             "keyword args": "Keyword parameters", "keyword arguments": "Keyword parameters",
             "returns": "Returns", "yields": "Yields", "raises": "Raises",
             "examples": "Examples", "example": "Examples", "notes": "Notes",
             "attributes": "Attributes", "see also": "See also", "warnings": "Warnings"}

_FIELD_SECTIONS = {"Parameters", "Keyword parameters", "Attributes", "Raises", "Returns", "Yields"}


def _doc_fields(lines, style, heading, nav):
    """Render common Google/NumPy fields; preserve unfamiliar forms verbatim."""
    value = textwrap.dedent("\n".join(lines)).strip("\n")
    if not value.strip():
        return ""
    fields = []
    for line in value.splitlines():
        if not line.strip() or line[:1].isspace():
            if fields:
                fields[-1][2].append(line)
            elif line.strip():
                return None
            continue
        if style == "numpy":
            # NumPy: 'name : type' followed by an indented description.
            if ":" in line:
                name, kind = (part.strip() for part in line.split(":", 1))
                if not name or not kind:
                    return None
            elif heading in {"Raises", "Returns", "Yields"} and re.fullmatch(r"[\w.\[\], |]+", line):
                name, kind = line.strip(), ""
            else:
                return None
            description = ""
        else:
            # Google: 'name (type): description', or 'name: description'.
            match = re.fullmatch(r"([*\w.]+(?:\s*,\s*[*\w.]+)*)(?:\s*\(([^)]+)\))?\s*:\s*(.*)", line)
            if not match:
                return None
            name, kind, description = match[1], match[2] or "", match[3]
        fields.append((name, kind, [description] if description else []))
    if not fields:
        return None
    result = []
    for name, kind, description in fields:
        # The first line of a Google field is often flush while follow-up
        # lines are indented. Dedent the continuation independently.
        if style == "google" and description and description[0] and not description[0][0].isspace():
            body = description[0] + ("\n" + textwrap.dedent("\n".join(description[1:])) if len(description) > 1 else "")
        else:
            body = textwrap.dedent("\n".join(description))
        type_html = f'<span class="api-field-type">{escape(kind)}</span>' if kind else ""
        result.append(f'<dt><code>{escape(name)}</code>{type_html}</dt><dd>{markdown(body.strip(), nav) if body.strip() else "—"}</dd>')
    return '<dl class="api-fields">' + "".join(result) + "</dl>"


def _docstring(obj, nav: Navigation) -> str:
    doc = inspect.getdoc(obj)
    if not doc:
        return f'<p class="api-empty">{escape(nav.tr("No docstring provided."))}</p>'
    lines = doc.splitlines()
    chunks = [("", "", [])]
    i = 0
    while i < len(lines):
        line = lines[i]
        key = line.strip().rstrip(":").lower()
        next_is_underline = i + 1 < len(lines) and bool(re.fullmatch(r"-{3,}", lines[i + 1].strip()))
        if line == line.lstrip() and key in _SECTIONS and (line.rstrip().endswith(":") or next_is_underline):
            chunks.append((_SECTIONS[key], "numpy" if next_is_underline else "google", []))
            if next_is_underline:
                i += 1
        else:
            chunks[-1][2].append(line)
        i += 1
    result = []
    for heading, style, content in chunks:
        value = "\n".join(content).strip()
        if heading:
            result.append(f'<div class="api-section"><h5>{escape(nav.tr(heading))}</h5>')
        if value:
            fields = _doc_fields(content, style, heading, nav) if heading in _FIELD_SECTIONS else None
            if fields is not None:
                result.append(fields)
            elif heading in _FIELD_SECTIONS | {"Examples"}:
                result.append(f'<pre class="docstring">{escape(value)}</pre>')
            else:
                result.append(markdown(value, nav))
        if heading:
            result.append("</div>")
    return "".join(result)


def _signature(obj, *, skip_first=False):
    try:
        signature = inspect.signature(obj)
        if skip_first and signature.parameters:
            signature = signature.replace(parameters=list(signature.parameters.values())[1:])
        return signature
    except (ValueError, TypeError):
        return None


def _annotation(value):
    if value is inspect.Signature.empty:
        return "—"
    return inspect.formatannotation(value)


def _parameters(signature, nav):
    if signature is None:
        return ""
    rows = []
    for p in signature.parameters.values():
        prefix = "*" if p.kind is p.VAR_POSITIONAL else "**" if p.kind is p.VAR_KEYWORD else ""
        default = "—" if p.default is p.empty else repr(p.default)
        rows.append(f"<tr><td><code>{escape(prefix + p.name)}</code></td>"
                    f"<td>{escape(_annotation(p.annotation))}</td><td>{escape(default)}</td>"
                    f"<td>{escape(nav.tr(p.kind.name.lower().replace('_', ' ')))}</td></tr>")
    result = ""
    if rows:
        titles = "".join(f'<th scope="col">{escape(nav.tr(title))}</th>' for title in ("Name", "Type", "Default", "Kind"))
        result = (f'<div class="api-section"><h5>{escape(nav.tr("Signature parameters"))}</h5><table><thead>'
                  f'<tr>{titles}</tr></thead><tbody>'
                  + "".join(rows) + "</tbody></table></div>")
    if signature.return_annotation is not signature.empty:
        result += f'<p class="api-return">{escape(nav.tr("Return type"))}: <code>{escape(_annotation(signature.return_annotation))}</code></p>'
    return result


def _entry(name, obj, nav, *, level=3, kind=None, skip_first=False):
    kind = kind or ("Class" if inspect.isclass(obj) else "Function")
    signature = None if kind == "Property" else _signature(obj, skip_first=skip_first)
    heading = nav.heading(level, name, f"<code>{escape(name)}</code>")
    declaration = escape(name + (str(signature) if signature is not None else ""))
    return (f'<section class="api-entry">{heading}<p class="api-kind">{escape(nav.tr(kind))}</p>'
            f'<pre class="api-signature"><code>{declaration}</code></pre>'
            + _docstring(obj, nav) + _parameters(signature, nav) + "</section>")


def _class(name, cls, nav, level):
    result = [_entry(name, cls, nav, level=level)]
    for member, attribute in sorted(vars(cls).items()):
        if member.startswith("_"):
            continue
        qualified = f"{name}.{member}"
        if isinstance(attribute, staticmethod):
            result.append(_entry(qualified, attribute.__func__, nav, level=level + 1, kind="Static method"))
        elif isinstance(attribute, classmethod):
            result.append(_entry(qualified, attribute.__func__, nav, level=level + 1, kind="Class method", skip_first=True))
        elif isinstance(attribute, property):
            result.append(_entry(qualified, attribute, nav, level=level + 1, kind="Property"))
        elif inspect.isfunction(attribute):
            result.append(_entry(qualified, attribute, nav, level=level + 1, kind="Method", skip_first=True))
    return "".join(result)


def autodoc(obj, nav: Navigation) -> str:
    """Document a module, class or callable without invoking it."""
    if inspect.isclass(obj):
        return _class(obj.__name__, obj, nav, 2)
    if inspect.isfunction(obj) or inspect.isbuiltin(obj):
        return _entry(obj.__name__, obj, nav, level=2)
    if not isinstance(obj, ModuleType):
        raise ValueError("@autodoc expects an imported module, class or function")
    exports = vars(obj).get("__all__")
    if exports is None:
        exports = [name for name, value in vars(obj).items()
                   if not name.startswith("_") and getattr(value, "__module__", None) == obj.__name__]
    result = [nav.heading(2, obj.__name__), _docstring(obj, nav)]
    for name in sorted(set(exports)):
        member = vars(obj).get(name)
        if inspect.isclass(member):
            result.append(_class(name, member, nav, 3))
        elif inspect.isfunction(member) or inspect.isbuiltin(member):
            result.append(_entry(name, member, nav))
    return "".join(result)


def autodoc_package(package, nav: Navigation) -> str:
    """Discover and document public submodules of a trusted imported package.

    Discovery is explicit because importing a module can execute its code.
    Import errors become visible warnings rather than hiding an entire package.
    """
    if not isinstance(package, ModuleType) or not hasattr(package, "__path__"):
        raise ValueError("@autodoc-package expects an imported package")
    result = []
    visited = set()

    def walk(module):
        if module.__name__ in visited:
            return
        visited.add(module.__name__)
        result.append(autodoc(module, nav))
        if not hasattr(module, "__path__"):
            return
        children = sorted(pkgutil.iter_modules(module.__path__, module.__name__ + "."),
                          key=lambda child: child.name)
        for child in children:
            if child.name.rsplit(".", 1)[-1].startswith("_") or child.name in visited:
                continue
            try:
                imported = importlib.import_module(child.name)
            except Exception as exc:
                visited.add(child.name)
                result.append(nav.heading(3, child.name))
                message = nav.tr("Could not import {module} ({error}).").format(module=child.name, error=type(exc).__name__)
                result.append(f'<aside class="callout"><strong>{escape(nav.tr("Module unavailable"))}</strong>'
                              f'<p>{escape(message)} {escape(nav.tr("Check the package and its optional dependencies."))}</p></aside>')
                continue
            walk(imported)

    walk(package)
    return "".join(result)
