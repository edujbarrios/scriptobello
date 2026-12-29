"""Author-supplied dates and portable breadcrumb navigation."""
from datetime import date
from html import escape
import re

from .navigation import safe_url


_MONTHS_EN = ("January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December")
_MONTHS_ES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
              "agosto", "septiembre", "octubre", "noviembre", "diciembre")
DATE_LABELS = {
    "updated": "Last updated",
    "published": "Published",
    "reviewed": "Last reviewed",
    "page-updated": "Page last updated",
}


def iso_date(value: str) -> date:
    """Parse only a real, locale-independent calendar date."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Expected a date in YYYY-MM-DD format")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"Invalid calendar date: {value}") from exc


def date_parts(value: str) -> tuple[date, str]:
    """Parse YYYY-MM-DD, optionally followed by | Custom label."""
    raw, sep, label = value.partition("|")
    if sep and not label.strip():
        raise ValueError("The optional date label must not be empty")
    return iso_date(raw.strip()), label.strip()


def formatted_date(value: date, language: str) -> str:
    """Use deterministic month names, independent of OS locale and timezone."""
    if language.lower().split("-")[0] == "es":
        return f"{value.day} de {_MONTHS_ES[value.month - 1]} de {value.year:04d}"
    return f"{value.day} {_MONTHS_EN[value.month - 1]} {value.year:04d}"


def date_note(kind: str, value: str, nav) -> str:
    day, label = date_parts(value)
    title = escape(label or nav.tr(DATE_LABELS[kind]))
    displayed = escape(formatted_date(day, nav.language))
    return (f'<p class="date-note" data-kind="{kind}"><span class="date-label">{title}:</span> '
            f'<time datetime="{day.isoformat()}">{displayed}</time></p>')


def crumb_parts(value: str) -> tuple[str, str | None]:
    label, sep, url = value.partition("|")
    if not label.strip() or (sep and not url.strip()):
        raise ValueError("@crumb expects Label | URL, or just Label for the current page")
    return label.strip(), safe_url(url) if sep else None


def validate_crumbs(children) -> None:
    if not 2 <= len(children) <= 8 or any(child.kind != "crumb" for child in children):
        raise ValueError("@breadcrumbs requires 2–8 @crumb items")
    urls = [crumb_parts(child.value)[1] for child in children]
    if any(url is None for url in urls[:-1]) or urls[-1] is not None:
        raise ValueError("Every breadcrumb except the final current-page item needs a URL")


def breadcrumbs(children, nav) -> str:
    validate_crumbs(children)
    items = []
    for index, child in enumerate(children):
        label, url = crumb_parts(child.value)
        separator = '<span class="crumb-separator" aria-hidden="true">/</span>' if index else ""
        if url is not None:
            element = f'<a href="{escape(nav.url(url), quote=True)}">{escape(label)}</a>'
        else:
            element = f'<span aria-current="page">{escape(label)}</span>'
        items.append(f'<li>{separator}{element}</li>')
    label = escape(nav.tr("Breadcrumb"), quote=True)
    return f'<nav class="breadcrumbs" aria-label="{label}"><ol role="list">{"".join(items)}</ol></nav>'
