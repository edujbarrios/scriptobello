"""Small site-only presentation overrides for the pinned public wheel."""

# Keep the published package untouched. These styles are also being developed
# in the library itself for the next release.
READING_CSS = """
/* Official documentation reading layout */
/* One desktop frame for the brand, sidebar and document. */
@media screen {
  header>nav,.layout.has-sidebar{max-width:88rem}
  main:has(>.hero #scriptobello-from-python-to-the-web){--home-gap:clamp(1rem,2vw,1.65rem)}
  main:has(>.hero #scriptobello-from-python-to-the-web)>.hero{
    margin-bottom:var(--home-gap);padding-block:clamp(1.65rem,3.4vw,3rem);
    background:var(--surface);
    background:radial-gradient(ellipse at 50% 0%,color-mix(in srgb,var(--accent) 6%,transparent),transparent 74%),var(--surface)
  }
  .hero:has(#scriptobello-from-python-to-the-web) h1{
    max-width:30ch;margin-inline:auto;line-height:1.13;letter-spacing:-.025em;
    font-size:clamp(1.85rem,4vw,3.55rem);font-weight:750;text-wrap:balance;hyphens:none
  }
  .hero:has(#scriptobello-from-python-to-the-web) h1>strong{
    display:block;color:var(--accent);font-size:.62em;font-weight:700;letter-spacing:0;
    line-height:1.3;margin-bottom:.45em
  }
  .hero:has(#scriptobello-from-python-to-the-web)::before{
    display:block;inset:0 auto auto 50%;width:4.5rem;height:3px;
    background:var(--accent);border-radius:0 0 4px 4px;opacity:1;
    mask-image:none;transform:translateX(-50%);pointer-events:none
  }
  .hero:has(#scriptobello-from-python-to-the-web) .hero-subtitle{
    margin:.85rem auto 0;color:var(--ink);color:color-mix(in srgb,var(--ink) 85%,var(--muted));
    max-width:48ch;text-wrap:balance;line-height:1.55;hyphens:none
  }
  main:has(>.hero #scriptobello-from-python-to-the-web)>.actions{justify-content:center;margin-block:var(--home-gap)}
  main:has(>.hero #scriptobello-from-python-to-the-web)>.split-layout{align-items:stretch;margin-block:var(--home-gap)}
  main>.split-layout:has(#how-it-works) .split-pane{padding:clamp(1.15rem,2vw,1.65rem);line-height:1.6}
  main>.split-layout:has(#how-it-works) h3{margin:0 0 .65rem;letter-spacing:-.015em;font-size:1.22rem}
  main>.split-layout:has(#how-it-works) p{margin:0;text-align:start;hyphens:none}
  main>.split-layout:has(#how-it-works) p+p{margin-top:.7rem}
  main>.split-layout:has(#how-it-works) .split-pane:last-child{background:var(--hero)}
  @media(min-width:1001px){
    .side-nav{font-size:.95rem;line-height:1.45}
    .side-nav a{padding:.68rem .65rem}
    .side-nav-heading{font-size:.74rem;letter-spacing:.065em}
  }
}
@media screen and (max-width:700px){
  main:has(>.hero #scriptobello-from-python-to-the-web)>.actions{display:grid;grid-template-columns:minmax(0,1fr)}
  main:has(>.hero #scriptobello-from-python-to-the-web)>.actions .button{width:100%;min-height:44px}
}

main h2,main h3,main h4{ text-wrap:balance }
.heading-line{align-items:flex-start;gap:.45rem}
.heading-anchor{flex-shrink:0;align-self:flex-start;margin-top:.03em}
main>.heading-line:has(>h2),main>.document-heading[data-level="2"]{
  padding-bottom:.8rem;margin-bottom:1.05rem
}
@media screen and (max-width:600px){
  .layout{padding-inline:clamp(1.25rem,6.4vw,1.75rem)}
  header>nav{padding-inline:clamp(1.25rem,6.4vw,1.75rem)}
  main>.heading-line:has(>h2),main>h2,main>.document-heading[data-level="2"]{
    margin-top:2.1rem;line-height:1.26
  }
  main>.heading-line:first-child,main>h2:first-child,main>.document-heading:first-child{margin-top:0}
  .heading-anchor{min-width:44px;min-height:44px}
  main h2,main h3,main h4{scroll-margin-top:1.5rem}
}
/* Consistent navigation, touch targets and reading surfaces. */
@media screen {
  .side-nav a,.mobile-nav nav a{border:1px solid transparent}
  .side-nav a[aria-current=page],.mobile-nav nav a[aria-current=page]{
    border-color:color-mix(in srgb,var(--accent) 35%,var(--line))
  }
  .side-nav a:focus-visible,.toc-disclosure a:focus-visible,.page-pagination a:focus-visible{
    outline:2px solid var(--accent);outline-offset:-3px
  }
  .toc-disclosure li>a{line-height:1.45;overflow-wrap:anywhere}
  .toc-disclosure li:has(>a[aria-current=location]){color:var(--accent)}
  .toc-disclosure li>a[aria-current=location]{border-radius:.5rem}
  .toc-disclosure .toc-level-1{padding-inline-start:.6rem;padding-inline-end:0}
  .toc-disclosure .toc-level-2{padding-inline-start:1.15rem;padding-inline-end:0}
  .toc-disclosure ul{scroll-padding:.5rem}
  .page-pagination{padding:1.25rem 0 0;gap:.8rem;margin-block-start:2.5rem;max-width:none}
  .page-pagination a{justify-content:center;min-height:84px;gap:.45rem;padding:1rem 1.15rem;line-height:1.4;border-radius:.85rem}
  .page-pagination a:only-child{grid-column:1/-1}
  .page-pagination a span{display:flex;align-items:center;gap:.45rem;font-weight:650;font-size:.82rem}
  .page-pagination a[rel=prev] span::before{content:"";width:.44rem;height:.44rem;border:solid currentColor;border-width:0 0 2px 2px;transform:rotate(45deg)}
  .page-pagination a[rel=next] span{justify-content:flex-end}
  .page-pagination a[rel=next] span::after{content:"";width:.44rem;height:.44rem;border:solid currentColor;border-width:2px 2px 0 0;transform:rotate(45deg)}
  .page-pagination a strong{color:var(--ink);font-size:1.05rem}
  .page-pagination a:hover strong{color:var(--accent)}
  .link-card{background:var(--surface);border-radius:.85rem;box-shadow:none;padding:1.15rem 1.25rem}
  .link-card-header{align-items:flex-start;font-size:1.1rem;line-height:1.35}
  .link-card-description{line-height:1.55;color:var(--ink);color:color-mix(in srgb,var(--ink) 78%,var(--muted))}
  .link-card:hover,.link-card:focus-visible{background:var(--hero);border-color:var(--accent)}
  .footer-links a{display:inline-flex;align-items:center;min-height:44px;padding-inline:.35rem}
  .footer-links{gap:.15rem .65rem}
}
@media screen and (max-width:1000px){
  .toc-disclosure summary{min-height:44px}
  .layout.has-sidebar.has-toc .toc-disclosure ul,.toc-disclosure ul{max-height:min(34vh,20rem);padding:.5rem .65rem}
  .toc-disclosure li>a{display:flex;align-items:center;min-height:44px;padding:.5rem .7rem}
}
@media screen and (max-width:600px){
  header>nav .nav-tools{position:relative;width:100%;margin-inline:0}
  header>nav .site-search{position:static}
  header>nav .search-panel{inset-inline:0;width:100%;max-width:none;max-height:55vh}
  header>nav .search-panel a{min-height:44px;line-height:1.45}
  .link-card{padding:1rem 1.15rem}
}
@media screen and (max-width:480px){
  .page-pagination{grid-template-columns:minmax(0,1fr)}
  .page-pagination a[rel=next]{grid-column:1}
}

/* Consistent disclosures and readable API declarations. */
:is(.details,.faq-question,.accordion-panel){border-radius:.85rem}
:is(.details,.faq-question,.accordion-panel)>summary{
  display:block;position:relative;
  padding:.85rem 2.5rem .85rem 1.15rem;min-height:44px;line-height:1.45;list-style:none;
  font-weight:680;cursor:pointer;border-radius:.8rem;color:var(--ink)
}
:is(.details,.faq-question,.accordion-panel)>summary::-webkit-details-marker{display:none}
:is(.details,.faq-question,.accordion-panel)>summary::after{
  content:"";position:absolute;inset-inline-end:1.15rem;top:50%;width:.55rem;height:.55rem;
  border:solid currentColor;border-width:0 2px 2px 0;transform:translateY(-65%) rotate(45deg);
  color:var(--accent)
}
:is(.details,.faq-question,.accordion-panel)[open]>summary{
  background:var(--hero);border-bottom:1px solid var(--line);border-radius:.8rem .8rem 0 0;color:var(--ink)
}
:is(.details,.faq-question,.accordion-panel)[open]>summary::after{content:"";transform:translateY(-35%) rotate(225deg)}
:is(.details,.faq-question,.accordion-panel)>summary:hover{background:var(--hero)}
:is(.details,.faq-question,.accordion-panel)>summary:focus-visible{
  outline:2px solid var(--accent);outline-offset:-3px
}
:is(.details-body,.faq-answer,.accordion-body){padding:1rem 1.15rem;min-width:0}
.api-entry{min-width:0;padding:clamp(1rem,2.4vw,1.5rem)}
.api-entry :is(h2,h3,h4) code{font-size:1em;line-height:1.35;overflow-wrap:anywhere;background:transparent;padding:0}
.api-kind{font-size:.84rem;font-weight:650;margin:.4rem 0 .75rem}
.api-signature{padding:.9rem 1rem;border:1px solid var(--line);border-radius:.65rem;white-space:pre-wrap;overflow-wrap:anywhere;word-break:normal}
.api-signature code{white-space:inherit;overflow-wrap:inherit}
@media(max-width:600px){
  :is(.details,.faq-question,.accordion-panel)>summary{padding:.85rem 2.5rem .85rem 1rem}
  :is(.details-body,.faq-answer,.accordion-body){padding:.85rem 1rem}
  .api-signature{padding:.75rem .85rem}
}

"""


def reading_layout(app):
    """Style only the HTML generated by the official uncached WSGI app."""
    css = READING_CSS.encode("utf-8")

    def dispatch(environ, start_response):
        # HEAD has the same metadata as GET, including the styled byte length.
        head = environ.get("REQUEST_METHOD", "GET").upper() == "HEAD"
        request = {**environ, "REQUEST_METHOD": "GET"} if head else environ
        response = []

        def capture(status, headers, exc_info=None):
            response[:] = [status, headers, exc_info]

        result = app(request, capture)
        try:
            body = b"".join(result)
        finally:
            if hasattr(result, "close"):
                result.close()

        status, headers, exc_info = response
        content_type = next((value for name, value in headers
                             if name.lower() == "content-type"), "")
        if content_type.startswith("text/html") and b"</style>" in body:
            body = body.replace(b"</style>", css + b"</style>", 1)
            headers = [(name, value) for name, value in headers
                       if name.lower() != "content-length"]
            headers.append(("Content-Length", str(len(body))))
        if exc_info is None:
            start_response(status, headers)
        else:
            start_response(status, headers, exc_info)
        return [] if head else [body]

    return dispatch
