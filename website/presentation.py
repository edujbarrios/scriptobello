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


/* Homepage: product-led, restrained editorial composition. */
@media screen {
  main:has(>.hero #scriptobello-from-python-to-the-web)>.hero{
    position:relative;isolation:isolate;overflow:hidden;
    padding:clamp(2rem,5vw,4.5rem) clamp(1.2rem,4vw,3rem);
    border-radius:1.25rem;border:1px solid var(--line);
    background:var(--surface);
    background:radial-gradient(ellipse at 50% 0%,color-mix(in srgb,var(--accent) 12%,transparent),transparent 65%),var(--surface);
  }
  .hero:has(#scriptobello-from-python-to-the-web)::before{
    width:100%;height:2px;inset:0 0 auto;transform:none;
    background:linear-gradient(90deg,transparent,var(--accent),transparent);
  }
  .hero:has(#scriptobello-from-python-to-the-web) h1{
    font-size:clamp(2.15rem,4.8vw,4.1rem);max-width:19ch;
    letter-spacing:-.045em;line-height:1.08;font-weight:780;
  }
  .hero:has(#scriptobello-from-python-to-the-web) h1>strong{
    font-size:.36em;letter-spacing:.045em;margin-bottom:1.15em;font-weight:750;
  }
  .hero:has(#scriptobello-from-python-to-the-web) .hero-subtitle{
    max-width:52ch;font-size:clamp(1rem,1.6vw,1.2rem);line-height:1.65;margin-top:1.2rem;
  }
  .hero:has(#scriptobello-from-python-to-the-web) .hero-actions{gap:.75rem;margin-top:1.65rem}
  .hero:has(#scriptobello-from-python-to-the-web) .hero-actions .button{min-height:48px;padding-inline:1.3rem}
  .hero:has(#scriptobello-from-python-to-the-web) .hero-command{
    margin:1.35rem auto 0;border-radius:.7rem;max-width:100%;
  }
  main>.split-layout:has(#how-it-works) .split-pane{border-radius:1rem}
  main .link-card{border-radius:.85rem;line-height:1.55}
  main .link-card:focus-visible,main .button:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
  main .link-card-description{line-height:1.6}
  .side-nav a{border-radius:.5rem}
  .side-nav a[aria-current=page]{font-weight:700}
  .side-nav a:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
}
@media screen and (max-width:600px){
  main:has(>.hero #scriptobello-from-python-to-the-web)>.hero{padding:2rem 1rem;border-radius:1rem}
  .hero:has(#scriptobello-from-python-to-the-web) h1{font-size:clamp(1.9rem,8vw,2.7rem)}
  .hero:has(#scriptobello-from-python-to-the-web) .hero-actions{gap:.5rem}
}
@media (forced-colors:active){
  .hero:has(#scriptobello-from-python-to-the-web)::before{background:CanvasText}
  main .link-card:focus-visible,main .button:focus-visible,.side-nav a:focus-visible{outline-color:Highlight}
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
