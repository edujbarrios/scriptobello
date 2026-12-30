"""Responsive, script-free components for content and navigation."""
from html import escape

from .markup import inline
from .media import image_source
from .navigation import plain


def link_card(value, nav):
    """Make one accessible link whose complete visual card is clickable."""
    parts = [part.strip() for part in value.split("|", 2)]
    if len(parts) < 2 or not all(parts[:2]):
        raise ValueError("Link card syntax: @link-card Title | URL | Description (optional)")
    title, url = parts[:2]
    href = nav.url(url)
    download = nav.download_attribute(href)
    description = f'<span class="link-card-description">{escape(parts[2])}</span>' if len(parts) == 3 and parts[2] else ""
    return (f'<a class="link-card" href="{escape(href, quote=True)}"{download}>'
            f'<span class="link-card-header"><strong>{escape(title)}</strong>'
            f'<span class="link-card-arrow" aria-hidden="true">→</span></span>{description}</a>')


def resource_link(value, nav):
    """Render a compact, entirely clickable navigation row."""
    parts = [part.strip() for part in value.split("|", 2)]
    if len(parts) < 2 or not all(parts[:2]):
        raise ValueError("Link item syntax: @link-item Label | URL | Optional description")
    label, url = parts[:2]
    href = nav.url(url)
    description = (f'<span class="resource-link-description">{escape(parts[2])}</span>'
                   if len(parts) == 3 and parts[2] else "")
    return (f'<li><a class="resource-link" href="{escape(href, quote=True)}"{nav.download_attribute(href)}>'
            f'<span class="resource-link-copy"><span class="resource-link-title">{escape(label)}</span>'
            f'{description}</span><span class="resource-link-arrow" aria-hidden="true">→</span></a></li>')


def profile(value, body, document, nav):
    """Present a person or team with optional portrait and nested content."""
    parts = [part.strip() for part in value.split("|")]
    if not 1 <= len(parts) <= 3 or not parts[0] or len(parts[0]) > 120:
        raise ValueError("Profile syntax: @profile Name | Role (optional) | Image (optional)")
    name = parts[0]
    role = parts[1] if len(parts) > 1 else ""
    image = parts[2] if len(parts) > 2 else ""
    if image:
        src = escape(image_source(image, document), quote=True)
        portrait = f'<img class="profile-avatar" src="{src}" alt="" width="80" height="80" loading="lazy" decoding="async">'
    else:
        initials = "".join(word[0].upper() for word in name.split()[:2])
        portrait = f'<span class="profile-avatar profile-initials" aria-hidden="true">{escape(initials)}</span>'
    heading = nav.heading(3, name)
    subtitle = f'<p class="profile-role">{escape(role)}</p>' if role else ""
    content = body()
    details = f'<div class="profile-body">{content}</div>' if content else ""
    return f'<section class="profile"><div class="profile-header">{portrait}<div class="profile-identity">{heading}{subtitle}</div></div>{details}</section>'


def timeline_event(value, body, nav):
    """Render a milestone in author-supplied order, without inferring dates."""
    date, sep, title = value.partition("|")
    if not sep or not date.strip() or not title.strip():
        raise ValueError("Event syntax: @event Date | Title")
    heading = inline(title.strip(), nav)
    return (f'<li class="timeline-event"><div class="timeline-date">{escape(date.strip())}</div>'
            f'<div class="timeline-content">{nav.heading(3, plain(heading), heading)}{body()}</div></li>')


def question(value, body):
    """A native FAQ disclosure, usable with the browser's scripts disabled."""
    parts = [part.strip() for part in value.split("|")]
    if not 1 <= len(parts) <= 2 or not parts[0] or (len(parts) == 2 and parts[1] != "open"):
        raise ValueError("Question syntax: @question Question | open (optional)")
    opened = " open" if len(parts) == 2 else ""
    return f'<details class="faq-question"{opened}><summary>{escape(parts[0])}</summary><div class="faq-answer">{body()}</div></details>'


def property_row(value, nav):
    """Render a semantic name/value pair, supporting safe inline markup."""
    name, _, detail = value.partition("|")
    return f'<div class="property-row"><dt>{inline(name.strip(), nav)}</dt><dd>{inline(detail.strip(), nav)}</dd></div>'
