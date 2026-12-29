"""Page-scoped footnotes with deterministic numbering and accessible backlinks."""
from dataclasses import dataclass, field
from html import escape
import re


NOTE_KEY = r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}"
NOTE_TOKEN = rf"\[\^{NOTE_KEY}\]"
NOTE_REFERENCE = rf"\[\^({NOTE_KEY})\]"


def footnote_parts(value: str) -> tuple[str, str]:
    key, sep, body = value.partition("|")
    key, body = key.strip(), body.strip()
    if not sep or not re.fullmatch(NOTE_KEY, key) or not body:
        raise ValueError("@footnote expects an ID (1–64 letters, digits, hyphens or underscores) | Text")
    return key, body


@dataclass
class NoteItem:
    number: int
    anchor: str
    references: list[str] = field(default_factory=list)


@dataclass
class Footnotes:
    definitions: dict[str, tuple[str, int]]
    items: dict[str, NoteItem] = field(default_factory=dict)

    def reference(self, key: str, nav) -> str:
        if key not in self.definitions:
            raise ValueError(f"Unknown footnote [^{key}]; define it with @footnote")
        if key not in self.items:
            self.items[key] = NoteItem(len(self.items) + 1, nav.unique_id("fn-" + key))
        item = self.items[key]
        anchor = nav.unique_id("fnref-" + key)
        item.references.append(anchor)
        label = escape(nav.tr("Footnote {number}").format(number=item.number), quote=True)
        return (f'<sup class="footnote-ref"><a id="{anchor}" href="#{item.anchor}" '
                f'aria-label="{label}">{item.number}</a></sup>')

    def render(self, nav, inline) -> str:
        unused = [key for key in self.definitions if key not in self.items]
        if unused:
            key = unused[0]
            raise ValueError(f"Line {self.definitions[key][1]}: unused footnote {key!r}")
        if not self.items:
            return ""
        items = []
        for key, item in self.items.items():
            body = inline(self.definitions[key][0], nav)
            links = []
            for index, anchor in enumerate(item.references, 1):
                label = escape(nav.tr("Return to footnote {number}, reference {occurrence}").format(
                    number=item.number, occurrence=index), quote=True)
                links.append(f'<a class="footnote-back" href="#{anchor}" aria-label="{label}">↩</a>')
            items.append(f'<li id="{item.anchor}" tabindex="-1"><span class="footnote-body">{body}</span>'
                         f'<span class="footnote-backlinks">{"".join(links)}</span></li>')
        label = nav.tr("Footnotes")
        heading = nav.heading(2, label)
        return (f'<section class="footnotes" aria-label="{escape(label, quote=True)}">{heading}'
                f'<ol>{"".join(items)}</ol></section>')
