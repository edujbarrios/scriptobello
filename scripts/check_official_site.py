"""Smoke-test the official Python application, with real browser screenshots."""
from wsgiref.simple_server import make_server, WSGIRequestHandler
import os
import re
import shutil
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
            expect(page.get_by_role("heading", name="Write Python. Publish the web.")).to_be_visible()
            expect(page.locator("html")).to_have_attribute("data-theme", "dark")
            assert "--seed:#40E0D0;" in page.locator("style").text_content()
            expect(page.locator(".brand")).to_have_text("ScriptoBello")
            expect(page.locator(".brand-logo")).to_be_visible()
            assert_embedded_image(page.locator(".brand-logo"))
            expect(page.locator('link[rel="icon"]')).to_have_attribute("href", re.compile("^data:image/png;base64,"))
            expect(page.get_by_role("link", name="Download this document")).to_have_attribute("download", "")
            source = page.request.get(base + "scriptobello_web.py")
            assert source.ok and source.body() == (WEBSITE / "scriptobello_web.py").read_bytes()
            assert source.headers["content-disposition"] == 'attachment; filename="scriptobello_web.py"'
            assert page.request.get(base + "pyproject.toml").status == 404
            cards = page.locator(".link-card")
            expect(cards).to_have_count(3)
            assert abs(cards.nth(0).bounding_box()["y"] - cards.nth(1).bounding_box()["y"]) < 2
            cards.first.focus()
            page.keyboard.press("Enter")
            expect(page.get_by_role("heading", name="Authoring and components")).to_be_visible()
            page.goto(base)
            expect(page.locator(".layout")).to_have_class(re.compile("is-wide"))
            page.screenshot(path=str(CAPTURES / "official-home-dark.png"), full_page=True, animations="disabled")
            page.get_by_role("button", name="Switch to light mode").click()
            expect(page.locator("html")).to_have_attribute("data-theme", "light")
            page.screenshot(path=str(CAPTURES / "official-home-light.png"), full_page=True, animations="disabled")
            page.get_by_role("navigation", name="Main navigation").get_by_role("link", name="API reference").click()
            expect(page.get_by_role("heading", name="Public Python API")).to_be_visible()
            expect(page.locator(".api-signature").first).to_be_visible()
            expect(page.locator("html")).to_have_attribute("data-theme", "light")
            page.screenshot(path=str(CAPTURES / "official-api.png"), animations="disabled")
            footer = page.get_by_role("navigation", name="Footer navigation")
            footer.get_by_role("link", name="Terms and conditions").click()
            expect(page.get_by_role("heading", name="Terms of use", exact=True)).to_be_visible()
            expect(footer.get_by_role("link", name="Terms and conditions")).to_have_attribute("aria-current", "page")
            expect(page.locator(".footer-copyright")).to_contain_text("Eduardo Barrios")
            page.screenshot(path=str(CAPTURES / "official-terms.png"), full_page=True, animations="disabled")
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
            expect(page.get_by_role("progressbar", name="Example release readiness")).to_have_attribute("value", "3")
            expect(page.locator(".steps li")).to_have_count(3)
            page.goto(base + "authoring/#technical-documentation-components")
            expect(page.locator(".file-tree").get_by_text("client.py", exact=True)).to_be_visible()
            expect(page.locator(".endpoint")).to_have_count(2)
            expect(page.locator(".endpoint").first.get_by_role("heading")).to_contain_text("/v1/projects/{id}")
            expect(page.locator(".shortcut kbd").first).to_have_text("Ctrl")
            page.screenshot(path=str(CAPTURES / "official-technical.png"), animations="disabled")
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
            expect(page.locator("figure.chart")).to_have_count(9)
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
            expect(page.locator('figure[data-kind="bar"]').get_by_role("cell", name="18", exact=True)).to_be_visible()
            page.screenshot(path=str(CAPTURES / "official-chart-gallery.png"), animations="disabled")
            page.goto(base + "data/#compare-multiple-series")
            page.screenshot(path=str(CAPTURES / "official-series.png"), animations="disabled")
            fallback = browser.new_context(java_script_enabled=False)
            fallback_page = fallback.new_page()
            fallback_page.goto(base + "authoring/#live-component-gallery")
            expect(fallback_page.get_by_role("heading", name="Development", exact=True)).to_be_visible()
            expect(fallback_page.get_by_role("heading", name="Validation", exact=True)).to_be_visible()
            fallback_page.goto(base + "authoring/#responsive-ui-components")
            disclosure = fallback_page.locator(".faq-question").nth(1)
            expect(disclosure.locator(".faq-answer")).not_to_be_visible()
            disclosure.locator("summary").click()
            expect(disclosure.locator(".faq-answer")).to_be_visible()
            fallback_page.goto(base + "authoring/#split-layouts-properties-and-code-diffs")
            expect(fallback_page.locator(".code-diff .diff-add")).to_contain_text("+2")
            expect(fallback_page.locator(".property-list")).to_be_visible()
            fallback_page.goto(base + "data/#one-file-quickstart")
            expect(fallback_page.get_by_role("img", name="Quarterly sales")).to_be_visible()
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
            expect(page.get_by_role("heading", name="Write Python. Publish the web.")).to_be_visible()
            assert not errors, errors
            mobile = browser.new_page(viewport={"width": 390, "height": 844}, color_scheme="light", is_mobile=True, has_touch=True)
            response = mobile.goto(base)
            assert response and response.ok
            expect(mobile.locator("html")).to_have_attribute("data-theme", "dark")
            assert_no_horizontal_overflow(mobile)
            mobile_cards = mobile.locator(".link-card")
            assert mobile_cards.nth(1).bounding_box()["y"] > mobile_cards.first.bounding_box()["y"]
            mobile.screenshot(path=str(CAPTURES / "official-home-mobile.png"), full_page=True, animations="disabled")
            mobile.goto(base + "authoring/#responsive-ui-components")
            expect(mobile.locator(".profile")).to_be_visible()
            assert_no_horizontal_overflow(mobile)
            mobile.goto(base + "authoring/#split-layouts-properties-and-code-diffs")
            mobile_panes = mobile.locator(".split-pane")
            expect(mobile_panes).to_have_count(2)
            assert mobile_panes.nth(1).bounding_box()["y"] > mobile_panes.first.bounding_box()["y"]
            assert_no_horizontal_overflow(mobile)
            mobile.goto(base + "data/#chart-gallery")
            expect(mobile.get_by_role("img", name="Monthly sales")).to_be_visible()
            assert_no_horizontal_overflow(mobile)
            response = mobile.goto(base + "missing-page/")
            assert response and response.status == 404
            expect(mobile.get_by_role("heading", name="Page not found")).to_be_visible()
            assert_no_horizontal_overflow(mobile)
            mobile.screenshot(path=str(CAPTURES / "official-404-mobile.png"), animations="disabled")
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    shutil.copyfile(CAPTURES / "official-home-dark.png", ROOT / "docs/images/official-home-dark.png")
    print("Official documentation: desktop, mobile, themes, generated API and legal footer passed.")


if __name__ == "__main__":
    main()
