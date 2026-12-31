"""Smoke-test the official Python application, with real browser screenshots."""
from wsgiref.simple_server import make_server, WSGIRequestHandler
import os
import json
import re
from pathlib import Path
import sys
from threading import Thread

from playwright.sync_api import expect, sync_playwright
from browser_checks import assert_embedded_image, assert_no_horizontal_overflow

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"
CAPTURES = WEBSITE / "screenshots"


class QuietHandler(WSGIRequestHandler):
    def log_message(self, format, *args):
        pass


def assert_home_prose(page):
    """Cover the release paragraph and workflow list on the actual home page."""
    main = page.locator("main")
    release = main.locator(".split-pane > p").filter(has_text="Available on PyPI")
    expect(release).to_have_count(1)
    expect(release).to_have_css("text-align", re.compile(r"^(start|left|-webkit-auto)$"))
    left, right = [pane.bounding_box() for pane in main.locator(".split-pane").all()]
    if page.viewport_size["width"] >= 1001:
        assert abs(left["y"] - right["y"]) < 2
        assert abs(left["height"] - right["height"]) < 2
        nav = page.locator("header > nav").bounding_box()
        frame = page.locator(".layout").bounding_box()
        assert abs(nav["x"] - frame["x"]) < 2 and abs(nav["width"] - frame["width"]) < 2
    else:
        assert right["y"] >= left["y"] + left["height"]
    workflow = main.locator(":scope > ul > li")
    expect(workflow).to_have_count(6)
    for item in workflow.all():
        expect(item).to_have_css("text-align", "justify")
    hero = page.locator(".hero")
    expect(hero).to_have_css("text-align", "center")
    expect(hero.locator(".hero-subtitle")).to_have_text("Build websites, docs and data reports from one Python file.")
    expect(hero.locator(".hero-command code")).to_have_text("pip install scriptobello")
    command = hero.get_by_role("button", name="Copy command")
    expect(command).to_be_visible()
    assert command.bounding_box()["height"] >= 44
    if page.viewport_size["width"] < 420:
        bounds = hero.bounding_box()
        # Allow the brand line, two title lines and up to three lines of supporting copy.
        assert hero.locator("h1").bounding_box()["height"] <= 112
        assert hero.locator(".hero-subtitle").bounding_box()["height"] <= 86
        for item in hero.locator("h1, .hero-subtitle, .hero-actions a, .hero-command").all():
            rect = item.bounding_box()
            assert rect["x"] >= bounds["x"] + 17
            assert rect["x"] + rect["width"] <= bounds["x"] + bounds["width"] - 17
    title = page.locator(".hero h1")
    expect(title).to_have_text("ScriptoBello: From Python to the web.")
    expect(title.locator("strong")).to_have_text("ScriptoBello:")
    expect(title.locator("strong")).to_have_css("display", "block")
    if page.viewport_size["width"] < 420:
        assert title.bounding_box()["height"] <= 112
    expect(page.locator(".card p").first).to_have_css("text-align", re.compile(r"^(start|left|-webkit-auto)$"))
    expect(page.locator(".button").first).to_have_css("text-align", "center")
    expect(page.get_by_role("heading", name="A publishing workflow built for Python")).to_have_css(
        "text-align", re.compile(r"^(start|left|-webkit-auto)$"))


def assert_mobile_reading_gutters(page):
    main = page.locator("main")
    bounds = main.bounding_box()
    viewport = page.viewport_size["width"]
    minimum = max(20, viewport * .06)
    assert bounds and bounds["x"] >= minimum - 1, bounds
    assert viewport - bounds["x"] - bounds["width"] >= minimum - 1, bounds
    assert_no_horizontal_overflow(page)


def assert_mobile_back_to_top(page):
    link = page.get_by_role("link", name="Back to top", exact=True)
    link.tap()
    expect(page).to_have_url(re.compile("#main-content$"))
    expect(page.locator("main")).to_have_css("outline-style", "none")


def check_iphone(playwright, base):
    """Exercise iPhone-sized layout in WebKit, not only mobile Chromium."""
    webkit = playwright.webkit.launch()
    try:
        device = dict(playwright.devices["iPhone 13 Mini"])
        device.pop("default_browser_type", None)
        device["viewport"] = {"width": 375, "height": 812}
        phone = webkit.new_page(**device)
        response = phone.goto(base)
        assert response and response.ok
        assert_home_prose(phone)
        shortcuts = phone.get_by_role("navigation", name="Jump to section")
        first_step = shortcuts.get_by_role("link", name="Your first page", exact=True)
        expect(first_step).to_have_attribute("href", "#your-first-page")
        assert first_step.bounding_box()["height"] >= 44
        assert_mobile_reading_gutters(phone)
        assert_no_horizontal_overflow(phone)
        phone.screenshot(path=str(CAPTURES / "official-home-iphone.png"),
                         full_page=True, scale="css", animations="disabled")
        phone.locator("main > ul").screenshot(
            path=str(CAPTURES / "official-workflow-iphone.png"), scale="css")
        phone.locator(".split-pane > p").filter(has_text="Available on PyPI").screenshot(
            path=str(CAPTURES / "official-intro-iphone.png"), scale="css")
        assert_mobile_back_to_top(phone)
        phone.get_by_role("button", name="Switch to light mode").tap()
        expect(phone.locator("html")).to_have_attribute("data-theme", "light")
        assert_home_prose(phone)
        assert_mobile_reading_gutters(phone)
        assert_no_horizontal_overflow(phone)
    finally:
        webkit.close()


def main():
    sys.path.insert(0, str(ROOT))
    from website.runtime import create_official_app
    app = create_official_app()
    CAPTURES.mkdir(exist_ok=True)
    server = make_server("127.0.0.1", 0, app, handler_class=QuietHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
            page = browser.new_page(viewport={"width": 1440, "height": 900}, color_scheme="light")
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            response = page.goto(base)
            assert response and response.ok
            assert response.headers["x-scriptobello-runtime"] == "python"
            expect(page.get_by_role("heading", name="ScriptoBello: From Python to the web.")).to_be_visible()
            expect(page.locator("html")).to_have_attribute("data-theme", "dark")
            assert "Website legal review remains pending." not in page.locator("main").inner_text()
            expect(page.locator(".hero")).to_have_attribute("data-style", "spotlight")
            expect(page.locator(".hero").get_by_role("link", name="Get started")).to_have_attribute("href", "start/index.html")
            expect(page.locator(".hero").get_by_role("link", name="Explore the library")).to_have_attribute("href", "authoring/index.html")
            assert "--seed:#40E0D0;" in page.locator("style").text_content()
            expect(page.locator(".brand")).to_have_text("ScriptoBello")
            expect(page.locator("main")).to_have_attribute("data-text-align", "justify")
            expect(page.locator("main > p").first).to_have_css("text-align", "justify")
            page.set_viewport_size({"width": 1880, "height": 917})
            assert_home_prose(page)
            assert_no_horizontal_overflow(page)
            page.screenshot(path=str(CAPTURES / "official-home-wide.png"), animations="disabled")
            page.set_viewport_size({"width": 1440, "height": 900})
            expect(page.locator(".card p").first).to_have_css("text-align", "start")
            expect(page.locator("main > .callout > p").first).to_have_css("text-align", "justify")
            # With both navigation columns visible, the main reading area is
            # narrower than the former 40rem threshold but still comfortably readable.
            page.set_viewport_size({"width": 1100, "height": 900})
            page.goto(base + "start/")
            measure = page.locator("main").bounding_box()["width"]
            assert 480 <= measure < 640, measure
            expect(page.locator("main > p").first).to_have_css("text-align", "justify")
            expect(page.locator(".code-block pre").first).to_have_css("text-align", "start")
            assert_no_horizontal_overflow(page)
            page.set_viewport_size({"width": 1440, "height": 900})
            page.goto(base)
            # Keyboard users still land on the main landmark, with a local
            # focus cue instead of an outline around the whole scrolling page.
            skip = page.get_by_role("link", name="Skip to content")
            page.keyboard.press("Tab")
            expect(skip).to_be_focused()
            skip.press("Enter")
            main = page.locator("main")
            expect(main).to_be_focused()
            expect(main).to_have_css("outline-style", "none")
            expect(main.locator(":scope > :first-child")).to_have_css("outline-style", "solid")
            page.goto(base)
            back_to_top = page.get_by_role("link", name="Back to top", exact=True)
            expect(back_to_top).to_have_attribute("href", "#main-content")
            back_to_top.click()
            expect(page).to_have_url(re.compile("#main-content$"))
            expect(page.locator("main")).to_have_css("outline-style", "none")
            page.goto(base)
            expect(page.locator(".brand-logo")).to_be_visible()
            assert_embedded_image(page.locator(".brand-logo"))
            expect(page.locator('link[rel="icon"]')).to_have_attribute("href", re.compile("^data:image/png;base64,"))
            expect(page.locator(".content-banner").get_by_role("heading", name="Keep a local copy")).to_be_visible()
            expect(page.get_by_role("link", name="Download this document")).to_have_attribute("download", "")
            source = page.request.get(base + "scriptobello_web.py")
            assert source.ok and source.body() == (WEBSITE / "scriptobello_web.py").read_bytes()
            assert source.headers["content-disposition"] == 'attachment; filename="scriptobello_web.py"'
            assert page.request.get(base + "pyproject.toml").status == 404
            index = json.loads(page.locator("#site-search-data").text_content())
            assert not any(row["url"].startswith(("terms/", "privacy/", "copyright/")) for row in index)
            search = page.get_by_role("searchbox", name="Search this site")
            search.fill("chart")
            total = sum("chart" in (row["title"] + " " + row["page"] + " " + row["terms"]).lower() for row in index)
            if total > 10:
                expect(page.locator("#site-search-status")).to_have_text(f"Showing 10 of {total} results")
                expect(page.locator("#site-search-list a")).to_have_count(10)
            search.fill("stacked")
            expect(page.locator("#site-search-results")).to_be_visible()
            page.get_by_role("button", name="Switch to light mode").focus()
            expect(page.locator("#site-search-results")).not_to_be_visible()
            search.fill("")
            first_steps = page.get_by_role("heading", name="Your first page", exact=True)
            expect(first_steps).to_be_visible()
            steps = page.locator(".card").filter(has=page.get_by_role("heading", name=re.compile(r"^[123]\. (Install ScriptoBello|Create hello.py|Run your website)$")))
            expect(steps).to_have_count(3)
            expect(steps.nth(0)).to_contain_text("pip install scriptobello")
            expect(steps.nth(1)).to_contain_text("import scriptobello")
            expect(steps.nth(2)).to_contain_text("python -m scriptobello hello.py")
            cards = page.locator(".link-card")
            expect(cards).to_have_count(7)
            expect(page.get_by_role("heading", name="What's new and where to find it")).to_be_visible()
            for title, destination in (
                ("Python API", "api/index.html"),
                ("Authoring reference", "authoring/index.html"),
                ("AI agent resources", "agents/index.html"),
                ("Publishing and validation", "publishing/index.html"),
            ):
                card = cards.filter(has_text=title)
                expect(card).to_have_count(1)
                expect(card).to_have_attribute("href", destination)
            assert abs(cards.nth(0).bounding_box()["y"] - cards.nth(1).bounding_box()["y"]) < 2
            docs_cards = page.locator(".auto-grid").filter(has=cards.filter(has_text="Python API")).locator(".link-card")
            assert abs(docs_cards.nth(0).bounding_box()["y"] - docs_cards.nth(1).bounding_box()["y"]) < 2
            assert docs_cards.nth(2).bounding_box()["y"] > docs_cards.nth(0).bounding_box()["y"]
            expect(page.get_by_role("heading", name="Join the community")).to_be_visible()
            expect(page.get_by_role("link", name="Contribution guide")).to_have_attribute("href", "https://github.com/edujbarrios/scriptobello/blob/main/CONTRIBUTING.md")
            cards.filter(has_text="Create a website").focus()
            page.keyboard.press("Enter")
            expect(page.get_by_role("heading", name="Authoring and components")).to_be_visible()
            resources = page.get_by_role("navigation", name="Useful resources")
            expect(resources.get_by_role("link", name=re.compile("Installation"))).to_have_attribute("href", "../start/index.html")
            expect(page.locator(".content-banner").get_by_role("heading", name="Ready to publish?")).to_be_visible()
            page.goto(base)
            expect(page.locator(".layout")).to_have_class(re.compile("is-wide"))
            page.screenshot(path=str(CAPTURES / "official-home-dark.png"), full_page=True, animations="disabled")
            page.get_by_role("button", name="Switch to light mode").click()
            expect(page.locator("html")).to_have_attribute("data-theme", "light")
            page.screenshot(path=str(CAPTURES / "official-home-light.png"), full_page=True, animations="disabled")
            page.get_by_role("navigation", name="Main navigation").get_by_role("link", name="API reference").click()
            expect(page.get_by_role("heading", name="Public Python API")).to_be_visible()
            expect(page.locator("main")).to_have_attribute("data-density", "compact")
            expect(page.locator("main")).to_have_attribute("data-text-align", "justify")
            expect(page.locator("main > p").first).to_have_css("text-align", "justify")
            expect(page.locator(".api-signature").first).to_be_visible()
            expect(page.locator(".api-signature").first).to_have_css("text-align", "start")
            expect(page.locator(".api-signature").first).to_have_css("white-space", "pre-wrap")
            expect(page.locator("html")).to_have_attribute("data-theme", "light")
            page.screenshot(path=str(CAPTURES / "official-api.png"), animations="disabled")
            page.goto(base + "agents/")
            expect(page.locator(".side-nav").get_by_role("link", name="AI agents", exact=True)).to_have_attribute("aria-current", "page")
            agent_toc = page.locator(".toc-disclosure")
            expect(agent_toc).not_to_have_attribute("open", "")
            agent_toc.locator("summary").click()
            expect(agent_toc).to_have_attribute("open", "")
            expect(page.get_by_role("heading", name="For humans and AI agents", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="JSON authoring catalog")).to_be_visible()
            catalog = page.request.get(base + "schema.json")
            assert catalog.ok and catalog.headers["x-scriptobello-runtime"] == "python"
            schema = catalog.json()
            assert schema["schema_version"] == 1
            assert any(row["name"] == "diagnose_document" for row in schema["api"])
            llms = page.request.get(base + "llms.txt")
            assert llms.ok and "For humans and AI agents".lower() in llms.text().lower()
            assert page.request.head(base + "schema.json").body() == b""
            assert page.request.post(base + "schema.json").status == 405
            page.screenshot(path=str(CAPTURES / "official-agents.png"), animations="disabled")
            footer = page.get_by_role("navigation", name="Footer navigation")
            footer.get_by_role("link", name="Terms and conditions").click()
            expect(page.get_by_role("heading", name="Terms of use", exact=True)).to_be_visible()
            expect(footer.get_by_role("link", name="Terms and conditions")).to_have_attribute("aria-current", "page")
            expect(page.locator(".footer-copyright")).to_contain_text("Eduardo Barrios")
            page.screenshot(path=str(CAPTURES / "official-terms.png"), full_page=True, animations="disabled")
            page.goto(base + "authoring/")
            trail = page.get_by_role("navigation", name="Breadcrumb")
            expect(trail).to_be_visible()
            expect(trail.locator('[aria-current="page"]')).to_have_text("Authoring")
            expect(page.locator('.hero .date-note[data-kind="page-updated"] time')).to_have_attribute("datetime", "2026-12-31")
            trail.get_by_role("link", name="Home", exact=True).focus()
            page.keyboard.press("Enter")
            expect(page.get_by_role("heading", name="ScriptoBello: From Python to the web.")).to_be_visible()
            page.goto(base + "authoring/#publication-dates-and-breadcrumbs")
            date_heading = page.get_by_role("heading", name="Publication dates and breadcrumbs", exact=True)
            expect(date_heading).to_be_visible()
            expect(page.locator('.date-note[data-kind="updated"] time')).to_have_text(["29 December 2026", "29 December 2026"])
            expect(page.locator('.date-note[data-kind="published"] time')).to_have_attribute("datetime", "2026-12-01")
            expect(page.locator('.date-note[data-kind="reviewed"] time')).to_have_attribute("datetime", "2026-12-20")
            date_heading.scroll_into_view_if_needed()
            page.screenshot(path=str(CAPTURES / "official-publication-dates.png"), animations="disabled")
            page.goto(base + "authoring/#heading-styles-and-section-links")
            expect(page.locator(".hero")).to_have_attribute("data-style", "minimal")
            expect(page.get_by_role("heading", level=2, name="Heading styles and section links", exact=True)).to_be_visible()
            expect(page.get_by_role("heading", level=3, name="A readable subsection", exact=True)).to_be_visible()
            section_link = page.get_by_role("link", name="Link to section: A readable subsection", exact=True)
            section_link.focus()
            expect(section_link).to_be_focused()
            page.keyboard.press("Enter")
            expect(page).to_have_url(re.compile("#a-readable-subsection$"))
            expect(page.locator(".heading-description").first).to_contain_text("editorial hierarchy")
            page.screenshot(path=str(CAPTURES / "official-headings.png"), animations="disabled")
            page.goto(base + "authoring/#references-and-permanent-links")
            expect(page.locator("#references-and-permanent-links")).to_have_text("References and permanent links")
            expect(page.locator("#reference-download")).to_have_attribute("tabindex", "-1")
            expect(page.locator('.date-note[data-kind="updated"] time').nth(1)).to_have_attribute("datetime", "2026-12-29")
            refs = page.locator('.footnote-ref a[href="#fn-portable"]')
            expect(refs).to_have_count(2)
            refs.nth(1).focus()
            page.keyboard.press("Enter")
            expect(page).to_have_url(re.compile("#fn-portable$"))
            note = page.locator("#fn-portable")
            expect(note).to_be_visible()
            expect(note.locator(".footnote-back")).to_have_count(2)
            note.locator(".footnote-back").nth(1).click()
            expect(page).to_have_url(re.compile("#fnref-portable-2$"))
            page.screenshot(path=str(CAPTURES / "official-references.png"), animations="disabled")
            page.goto(base + "authoring/#live-component-gallery")
            development = page.get_by_role("tab", name="Development")
            validation = page.get_by_role("tab", name="Validation")
            expect(development).to_have_attribute("aria-selected", "true")
            development.focus()
            page.keyboard.press("ArrowRight")
            expect(validation).to_be_focused()
            expect(validation).to_have_attribute("aria-selected", "true")
            expect(page.get_by_role("heading", name="Validate your links")).to_be_visible()
            page.keyboard.press("Home")
            expect(development).to_have_attribute("aria-selected", "true")
            page.goto(base + "authoring/#validate-your-links")
            expect(validation).to_have_attribute("aria-selected", "true")
            expect(page.get_by_role("heading", name="Validate your links")).to_be_visible()
            # Repeated navigation to the same URL must reopen its hidden panel.
            development.click()
            expect(validation).to_have_attribute("aria-selected", "false")
            page.locator(".toc a[href='#validate-your-links']").click()
            expect(validation).to_have_attribute("aria-selected", "true")
            expect(page.get_by_role("heading", name="Validate your links")).to_be_visible()
            # A heading nested in both a tab and a native details element is revealed.
            page.goto(base + "authoring/#inspect-a-failed-link")
            trouble = page.locator(".details:has(#inspect-a-failed-link)")
            expect(validation).to_have_attribute("aria-selected", "true")
            expect(trouble).to_have_attribute("open", "")
            expect(page.get_by_role("heading", name="Inspect a failed link")).to_be_visible()
            trouble.locator("summary").click()
            expect(trouble).not_to_have_attribute("open", "")
            development.click()
            page.locator(".toc a[href='#inspect-a-failed-link']").click()
            expect(validation).to_have_attribute("aria-selected", "true")
            expect(trouble).to_have_attribute("open", "")
            expect(page.get_by_role("progressbar", name="Example release readiness")).to_have_attribute("value", "3")
            expect(page.locator(".steps li")).to_have_count(3)
            checklist = page.locator(".checklist")
            expect(checklist.get_by_role("progressbar", name="Release readiness")).to_have_attribute("value", "2")
            expect(checklist.get_by_role("progressbar")).to_have_attribute("max", "4")
            expect(checklist.get_by_role("listitem")).to_have_count(4)
            expect(checklist).to_contain_text("Blocked")
            page.goto(base + "authoring/#technical-documentation-components")
            expect(page.locator(".file-tree").get_by_text("client.py", exact=True)).to_be_visible()
            expect(page.locator(".endpoint")).to_have_count(2)
            expect(page.locator(".endpoint").first.get_by_role("heading")).to_contain_text("/v1/projects/{id}")
            expect(page.locator(".shortcut kbd").first).to_have_text("Ctrl")
            page.screenshot(path=str(CAPTURES / "official-technical.png"), animations="disabled")
            page.goto(base + "authoring/#publishing-options")
            highlights = page.locator(".highlights li")
            expect(highlights).to_have_count(3)
            assert abs(highlights.first.bounding_box()["y"] - highlights.nth(1).bounding_box()["y"]) < 2
            page.goto(base + "authoring/#compare-publishing-modes")
            opened = page.locator(".details").filter(has=page.get_by_text("Initially expanded details", exact=True))
            expect(opened).to_have_attribute("open", "")
            expect(opened.locator(".details-body")).to_be_visible()
            opened.locator("summary").click()
            expect(opened.locator(".details-body")).not_to_be_visible()
            comparison = page.locator(".comparison")
            expect(comparison.get_by_role("columnheader")).to_have_count(3)
            expect(comparison.get_by_role("rowheader")).to_have_count(3)
            expect(comparison.get_by_role("region")).to_have_attribute("tabindex", "0")
            glossary = page.locator(".glossary")
            expect(glossary.locator("dt")).to_have_count(3)
            term, detail = glossary.locator("dt").first.bounding_box(), glossary.locator("dd").first.bounding_box()
            assert detail["x"] > term["x"] and abs(detail["y"] - term["y"]) < 8
            page.goto(base + "authoring/#split-layouts-properties-and-code-diffs")
            split = page.locator(".split-layout")
            expect(split.locator(".split-pane")).to_have_count(2)
            left, right = [pane.bounding_box() for pane in split.locator(".split-pane").all()]
            assert left["width"] > right["width"] and abs(left["y"] - right["y"]) < 2
            expect(page.locator(".property-list .property-row")).to_have_count(3)
            diff = page.locator(".code-diff")
            expect(diff.locator('.diff-line[data-kind="added"]')).to_have_count(2)
            expect(diff.locator('.diff-line[data-kind="removed"]')).to_have_count(1)
            expect(diff.locator(".diff-add")).to_contain_text("+2")
            split.screenshot(path=str(CAPTURES / "official-split-layout.png"), animations="disabled")
            page.locator(".property-list").screenshot(path=str(CAPTURES / "official-properties.png"), animations="disabled")
            diff.screenshot(path=str(CAPTURES / "official-code-diff.png"), animations="disabled")
            page.goto(base + "authoring/#responsive-ui-components")
            expect(page.locator(".profile-initials")).to_have_text("AR")
            expect(page.locator(".timeline-event")).to_have_count(3)
            faq = page.locator(".faq-question")
            expect(faq).to_have_count(2)
            expect(faq.first).to_have_attribute("open", "")
            assert faq.first.locator("summary").bounding_box()["height"] >= 44
            expect(faq.first.locator("summary")).to_have_css("display", "block")
            expect(faq.nth(1).locator(".faq-answer")).not_to_be_visible()
            faq.nth(1).locator("summary").focus()
            page.keyboard.press("Space")
            expect(faq.nth(1).locator(".faq-answer")).to_be_visible()
            page.screenshot(path=str(CAPTURES / "official-responsive-ui.png"), animations="disabled")
            page.locator(".profile").screenshot(path=str(CAPTURES / "official-profile.png"), animations="disabled")
            page.locator(".timeline").screenshot(path=str(CAPTURES / "official-timeline.png"), animations="disabled")
            page.locator(".faq").screenshot(path=str(CAPTURES / "official-faq.png"), animations="disabled")
            page.goto(base + "data/#live-execution-example")
            expect(page.locator(".layout")).to_have_class(re.compile("is-wide"))
            expect(page.locator(".execution-cell .text-output pre")).to_have_text("Mean score: 91.0")
            expect(page.locator(".execution-cell .code-language")).to_have_text("Python")
            expect(page.locator(".execution-cell .copy-code")).to_be_visible()
            page.goto(base + "data/#chart-gallery")
            expect(page.locator("figure.chart")).to_have_count(13)
            expect(page.get_by_role("img", name="Monthly sales")).to_be_visible()
            expect(page.get_by_role("img", name="Sales trend")).to_be_visible()
            expect(page.get_by_role("img", name="Sales by month")).to_be_visible()
            expect(page.get_by_role("img", name="Study hours and score")).to_be_visible()
            for title in ("Sales over time", "Sales by category", "Actual vs target", "Actual and target trend"):
                expect(page.get_by_role("img", name=title)).to_be_visible()
            comparison = page.locator('figure[data-kind="series-bar"]')
            expect(comparison.locator(".chart-series-bar")).to_have_count(8)
            expect(comparison.locator(".chart-legend")).to_contain_text("Actual")
            expect(page.locator("table caption")).to_have_text("Monthly comparison")
            expect(page.get_by_role("navigation", name="Main navigation")).to_be_visible()
            expect(page.get_by_role("link", name="Data and documentation")).to_have_attribute("aria-current", "page")
            expect(page.get_by_role("group", name="Reference")).to_be_visible()
            expect(page.locator('.page-pagination a[rel="prev"]')).to_contain_text("Authoring")
            expect(page.locator('.page-pagination a[rel="next"]')).to_contain_text("API reference")
            expect(page.get_by_role("link", name="Download sales CSV")).to_have_attribute("download", "")
            expect(page.get_by_role("link", name="Download sales JSON")).to_have_attribute("download", "")
            csv = page.request.get(base + "sales.csv")
            assert csv.ok and csv.text().startswith("Month,Sales")
            data = page.request.get(base + "sales.json")
            assert data.ok and data.json()[0] == {"Month": "Jan", "Sales": 18}
            page.locator(".chart-data summary").first.click()
            expect(page.locator('figure[data-kind="bar"]').first.get_by_role("cell", name="18", exact=True)).to_be_visible()
            page.screenshot(path=str(CAPTURES / "official-chart-gallery.png"), animations="disabled")
            page.goto(base + "data/#compare-multiple-series")
            page.screenshot(path=str(CAPTURES / "official-series.png"), animations="disabled")
            page.goto(base + "data/#stacked-and-percentage-charts")
            stack = page.locator('figure[data-kind="series-stacked"]')
            share = page.locator('figure[data-kind="series-stacked-percent"]')
            expect(stack.get_by_role("img", name="Sales by channel")).to_be_visible()
            expect(share.get_by_role("img", name="Sales mix by channel")).to_be_visible()
            expect(stack.locator(".chart-stack-bar")).to_have_count(6)
            expect(share.locator(".chart-stack-bar")).to_have_count(6)
            expect(share.locator("svg").get_by_text("100%", exact=True)).to_be_visible()
            share.locator("summary").focus()
            page.keyboard.press("Space")
            expect(share.get_by_role("cell", name="26", exact=True)).to_be_visible()
            stack.screenshot(path=str(CAPTURES / "official-stacked.png"), animations="disabled")
            share.screenshot(path=str(CAPTURES / "official-stacked-percent.png"), animations="disabled")
            fallback = browser.new_context(java_script_enabled=False)
            fallback_page = fallback.new_page()
            fallback_page.goto(base + "authoring/")
            expect(fallback_page.get_by_role("navigation", name="Breadcrumb")).to_be_visible()
            expect(fallback_page.locator('.date-note[data-kind="updated"] time[datetime="2026-12-29"]')).to_have_count(2)
            fallback_page.get_by_role("navigation", name="Breadcrumb").get_by_role("link", name="Home").click()
            expect(fallback_page.get_by_role("heading", name="ScriptoBello: From Python to the web.")).to_be_visible()
            fallback_page.goto(base + "authoring/#heading-styles-and-section-links")
            fallback_page.get_by_role("link", name="Link to section: A readable subsection", exact=True).click()
            expect(fallback_page).to_have_url(re.compile("#a-readable-subsection$"))
            fallback_page.goto(base + "authoring/#references-and-permanent-links")
            fallback_page.locator('.footnote-ref a[href="#fn-portable"]').first.click()
            expect(fallback_page).to_have_url(re.compile("#fn-portable$"))
            fallback_page.locator("#fn-portable .footnote-back").first.click()
            expect(fallback_page).to_have_url(re.compile("#fnref-portable$"))
            fallback_page.goto(base + "authoring/#live-component-gallery")
            expect(fallback_page.get_by_role("heading", name="Development", exact=True)).to_be_visible()
            expect(fallback_page.get_by_role("heading", name="Validation", exact=True)).to_be_visible()
            expect(fallback_page.locator(".checklist").get_by_role("progressbar")).to_have_attribute("aria-valuetext", "2 of 4 completed")
            fallback_page.goto(base + "authoring/#responsive-ui-components")
            disclosure = fallback_page.locator(".faq-question").nth(1)
            expect(disclosure.locator(".faq-answer")).not_to_be_visible()
            disclosure.locator("summary").click()
            expect(disclosure.locator(".faq-answer")).to_be_visible()
            fallback_page.goto(base + "authoring/#split-layouts-properties-and-code-diffs")
            expect(fallback_page.locator(".code-diff .diff-add")).to_contain_text("+2")
            expect(fallback_page.locator(".property-list")).to_be_visible()
            fallback_page.goto(base + "data/#one-file-quickstart")
            expect(fallback_page.get_by_role("img", name="Quarterly sales", exact=True)).to_be_visible()
            expect(fallback_page.get_by_role("img", name="Share of quarterly sales")).to_be_visible()
            expect(fallback_page.get_by_role("img", name="Sales vs target")).to_be_visible()
            expect(fallback_page.locator(".metric-value").filter(has_text="78")).to_be_visible()
            expect(fallback_page.locator(".toc-disclosure")).to_have_attribute("open", "")
            fallback_page.locator(".toc-disclosure summary").focus()
            fallback_page.keyboard.press("Space")
            expect(fallback_page.locator(".toc-disclosure")).not_to_have_attribute("open", "")
            fallback.close()
            response = page.goto(base + "missing-page/")
            assert response and response.status == 404
            expect(page.get_by_role("heading", name="Page not found")).to_be_visible()
            assert "--seed:#40E0D0;" in page.locator("style").text_content()
            assert_no_horizontal_overflow(page)
            page.screenshot(path=str(CAPTURES / "official-404.png"), animations="disabled")
            page.get_by_role("link", name="Back to home").click()
            expect(page.get_by_role("heading", name="ScriptoBello: From Python to the web.")).to_be_visible()
            assert not errors, errors
            mobile = browser.new_page(viewport={"width": 390, "height": 844}, color_scheme="light", is_mobile=True, has_touch=True)
            response = mobile.goto(base)
            assert response and response.ok
            expect(mobile.locator("html")).to_have_attribute("data-theme", "dark")
            assert_home_prose(mobile)
            assert_mobile_reading_gutters(mobile)
            expect(mobile.locator("main > p").first).to_have_css("text-align", "justify")
            expect(mobile.locator("main > .callout > p").first).to_have_css("text-align", "justify")
            assert_mobile_back_to_top(mobile)
            mobile.goto(base)
            assert_no_horizontal_overflow(mobile)
            mobile_cards = mobile.locator(".link-card")
            assert mobile_cards.nth(1).bounding_box()["y"] > mobile_cards.first.bounding_box()["y"]
            mobile.screenshot(path=str(CAPTURES / "official-home-mobile.png"), full_page=True, animations="disabled")
            mobile_nav = mobile.locator(".mobile-nav")
            expect(mobile_nav).to_be_visible()
            expect(mobile_nav.locator("summary")).to_contain_text("Home")
            expect(mobile_nav).not_to_have_attribute("open", "")
            mobile_nav.locator("summary").click()
            expect(mobile_nav).to_have_attribute("open", "")
            mobile_nav.get_by_role("link", name="Authoring").click()
            expect(mobile_nav.locator("summary")).to_contain_text("Authoring")
            expect(mobile_nav).not_to_have_attribute("open", "")
            assert_no_horizontal_overflow(mobile)
            mobile.goto(base + "agents/")
            expect(mobile.locator(".mobile-nav summary")).to_contain_text("AI agents")
            closed_toc = mobile.locator(".toc-disclosure")
            expect(closed_toc).not_to_have_attribute("open", "")
            assert closed_toc.locator("summary").bounding_box()["height"] >= 44
            closed_toc.locator("summary").tap()
            expect(closed_toc).to_have_attribute("open", "")
            assert_mobile_reading_gutters(mobile)
            mobile.goto(base + "authoring/")
            sample = mobile.locator(".code-block").filter(has_text="Quarterly observations")
            wrap = sample.get_by_role("button", name="Wrap lines")
            expect(wrap).to_be_visible()
            wrap.tap()
            expect(sample.locator("pre")).to_have_css("white-space", "pre-wrap")
            assert_mobile_reading_gutters(mobile)
            expect(mobile.get_by_role("navigation", name="Breadcrumb")).to_be_visible()
            expect(mobile.locator('.hero .date-note time')).to_have_attribute("datetime", "2026-12-31")
            assert_no_horizontal_overflow(mobile)
            mobile.goto(base + "data/")
            toc = mobile.locator(".toc-disclosure")
            assert toc.locator("summary").bounding_box()["height"] >= 44
            assert toc.locator("li > a").first.bounding_box()["height"] >= 44
            prev, next_page = [mobile.locator(f'.page-pagination a[rel="{rel}"]').bounding_box()
                               for rel in ("prev", "next")]
            assert next_page["y"] >= prev["y"] + prev["height"]
            assert abs(next_page["width"] - prev["width"]) < 2
            mobile_search = mobile.get_by_role("searchbox", name="Search this site")
            mobile_search.fill("chart")
            panel = mobile.locator("#site-search-results")
            expect(panel).to_be_visible()
            bounds = panel.bounding_box()
            tools = mobile.locator("header .nav-tools").bounding_box()
            assert abs(bounds["x"] - tools["x"]) < 2
            assert abs(bounds["width"] - tools["width"]) < 2
            assert panel.locator("a").first.bounding_box()["height"] >= 44
            mobile_search.press("Escape")
            expect(panel).not_to_be_visible()
            table_region = mobile.locator(".table-scroll").first
            expect(table_region).to_have_attribute("tabindex", "0")
            assert_no_horizontal_overflow(mobile)
            mobile.goto(base + "authoring/")
            mobile.goto(base + "authoring/#publication-dates-and-breadcrumbs")
            mobile.locator('.date-note[data-kind="updated"]').first.scroll_into_view_if_needed()
            expect(mobile.locator('.date-note[data-kind="updated"] time').first).to_have_text("29 December 2026")
            mobile.screenshot(path=str(CAPTURES / "official-publication-dates-mobile.png"), animations="disabled")
            mobile.goto(base + "authoring/#heading-styles-and-section-links")
            expect(mobile.get_by_role("heading", level=2, name="Heading styles and section links", exact=True)).to_be_visible()
            assert_no_horizontal_overflow(mobile)
            mobile.screenshot(path=str(CAPTURES / "official-headings-mobile.png"), animations="disabled")
            mobile.goto(base + "authoring/#references-and-permanent-links")
            mobile.locator('.footnote-ref a[href="#fn-portable"]').first.click()
            expect(mobile.locator("#fn-portable")).to_be_visible()
            assert_no_horizontal_overflow(mobile)
            mobile.screenshot(path=str(CAPTURES / "official-references-mobile.png"), animations="disabled")
            mobile.goto(base + "authoring/#release-checklist")
            expect(mobile.locator(".checklist")).to_be_visible()
            assert_no_horizontal_overflow(mobile)
            mobile.goto(base + "authoring/#responsive-ui-components")
            expect(mobile.locator(".profile")).to_be_visible()
            assert_no_horizontal_overflow(mobile)
            mobile.goto(base + "authoring/#split-layouts-properties-and-code-diffs")
            highlights = mobile.locator(".highlights li")
            assert highlights.nth(1).bounding_box()["y"] > highlights.first.bounding_box()["y"]
            comparison = mobile.locator(".comparison .table-scroll")
            comparison.scroll_into_view_if_needed()
            expect(comparison).to_have_css("overflow-x", "auto")
            expect(comparison).to_have_attribute("tabindex", "0")
            comparison.focus()
            expect(comparison).to_be_focused()
            glossary = mobile.locator(".glossary")
            glossary.scroll_into_view_if_needed()
            term, detail = glossary.locator("dt").first.bounding_box(), glossary.locator("dd").first.bounding_box()
            assert detail["y"] >= term["y"] + term["height"]
            assert_no_horizontal_overflow(mobile)
            mobile_panes = mobile.locator(".split-pane")
            expect(mobile_panes).to_have_count(2)
            assert mobile_panes.nth(1).bounding_box()["y"] > mobile_panes.first.bounding_box()["y"]
            assert_no_horizontal_overflow(mobile)
            mobile.goto(base + "data/#stacked-and-percentage-charts")
            expect(mobile.get_by_role("img", name="Sales mix by channel")).to_be_visible()
            assert_no_horizontal_overflow(mobile)
            mobile.goto(base + "data/#chart-gallery")
            expect(mobile.get_by_role("img", name="Monthly sales")).to_be_visible()
            mobile.goto(base + "data/#one-file-quickstart")
            for title in ("Share of quarterly sales", "Sales vs target"):
                plot = mobile.get_by_role("img", name=title)
                expect(plot).to_be_visible()
                viewport = plot.locator("..")
                pbox, vbox = plot.bounding_box(), viewport.bounding_box()
                assert pbox and vbox and pbox["width"] <= vbox["width"] + 1
            assert_no_horizontal_overflow(mobile)
            response = mobile.goto(base + "missing-page/")
            assert response and response.status == 404
            expect(mobile.get_by_role("heading", name="Page not found")).to_be_visible()
            assert_no_horizontal_overflow(mobile)
            mobile.screenshot(path=str(CAPTURES / "official-404-mobile.png"), animations="disabled")
            browser.close()
            check_iphone(playwright, base)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    print("Official documentation: desktop, mobile Chromium and iPhone WebKit, themes, generated API and legal footer passed.")


if __name__ == "__main__":
    main()
