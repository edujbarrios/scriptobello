"""Capture the runnable dashboard quickstart using the actual Python HTTP server."""
import os
from pathlib import Path
from threading import Thread
from wsgiref.simple_server import WSGIRequestHandler, make_server

from playwright.sync_api import expect, sync_playwright
import scriptobello
from browser_checks import assert_no_horizontal_overflow

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "images"


class QuietHandler(WSGIRequestHandler):
    def log_message(self, format, *args):
        pass


def capture_readme_report(browser):
    """Render the standalone sales quickstart with the pinned public wheel."""
    output = ROOT / "website" / "screenshots"
    output.mkdir(parents=True, exist_ok=True)
    app = scriptobello.create_app(ROOT / "examples/readme_quickstart.py", execute=True)
    with make_server("127.0.0.1", 0, app, handler_class=QuietHandler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}/"
        try:
            for name, options in (
                ("desktop", {"viewport": {"width": 1200, "height": 900}}),
                ("mobile", {"viewport": {"width": 390, "height": 844},
                            "is_mobile": True, "has_touch": True}),
            ):
                page = browser.new_page(**options)
                response = page.goto(url)
                assert response and response.ok and response.headers["x-scriptobello-runtime"] == "python"
                expect(page.get_by_role("heading", name="A quarter in numbers")).to_be_visible()
                expect(page.locator(".metric-value")).to_have_text(["78", "Mar"])
                expect(page.locator(".chart")).to_have_count(3)
                for title in ("Monthly sales", "Sales share", "Sales vs target"):
                    expect(page.get_by_role("img", name=title, exact=True)).to_be_visible()
                expect(page.locator(".footer-copyright")).to_have_text("© 2026 Example Studio")
                expect(page.locator("footer")).to_contain_text("Built with ScriptoBello")
                assert_no_horizontal_overflow(page)
                # Keep the existing sales example screenshot filenames.
                destination = OUTPUT if name == "desktop" else output
                destination.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(destination / f"readme-quickstart-{name}.png"),
                                full_page=True, animations="disabled")
                page.close()
        finally:
            server.shutdown()
            thread.join()


def capture():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    app = scriptobello.create_app(ROOT / "examples/dashboard_quickstart.py", execute=True)
    with make_server("127.0.0.1", 0, app, handler_class=QuietHandler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}/"
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
                page = browser.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=1)
                response = page.goto(url)
                assert response and response.ok and response.headers["x-scriptobello-runtime"] == "python"
                expect(page.get_by_role("heading", name="Project Atlas")).to_be_visible()
                expect(page.get_by_role("heading", name="Executive summary")).to_be_visible()
                expect(page.get_by_role("heading", name="Delivery results")).to_be_visible()
                expect(page.get_by_role("heading", name="Analysis and conclusions")).to_be_visible()
                expect(page.locator(".metric-value")).to_have_text(["4/4", "65 days", "7%"])
                expect(page.get_by_role("img", name="Effort by phase")).to_be_visible()
                expect(page.get_by_role("img", name="Planned vs actual days")).to_be_visible()
                expect(page.locator(".chart")).to_have_count(2)
                grid = page.locator(".auto-grid .chart")
                expect(grid).to_have_count(2)
                assert abs(grid.nth(0).bounding_box()["y"] - grid.nth(1).bounding_box()["y"]) < 2
                chart = page.get_by_role("img", name="Planned vs actual days", exact=True)
                expect(chart).to_be_visible()
                expect(page.locator("html")).to_have_attribute("data-theme", "dark")
                assert_no_horizontal_overflow(page)
                page.screenshot(path=str(OUTPUT / "quickstart-dark.png"), full_page=True, animations="disabled")
                page.get_by_role("button", name="Switch to light mode").click()
                expect(page.locator("html")).to_have_attribute("data-theme", "light")
                page.screenshot(path=str(OUTPUT / "quickstart-light.png"), full_page=True, animations="disabled")
                toc = page.locator(".toc-disclosure")
                expect(toc).to_have_attribute("open", "")
                toc.locator("summary").focus()
                page.keyboard.press("Space")
                expect(toc).not_to_have_attribute("open", "")
                page.keyboard.press("Space")
                expect(toc).to_have_attribute("open", "")
                page.locator(".chart-viewport").first.focus()
                expect(page.locator(".chart-viewport").first).to_be_focused()
                page.locator(".chart-data summary").first.focus()
                page.keyboard.press("Space")
                expect(page.locator(".chart").first.get_by_role("cell", name="28", exact=True)).to_be_visible()
                mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
                mobile.goto(url)
                expect(mobile.locator("html")).to_have_attribute("data-theme", "dark")
                assert_no_horizontal_overflow(mobile)
                cards = mobile.locator(".metric")
                assert cards.nth(1).bounding_box()["y"] > cards.first.bounding_box()["y"]
                mobile_grid = mobile.locator(".auto-grid .chart")
                assert mobile_grid.nth(1).bounding_box()["y"] > mobile_grid.first.bounding_box()["y"]
                expect(mobile.get_by_role("img", name="Planned vs actual days")).to_be_visible()
                # Grouped charts can scroll within their focusable viewport on narrow screens.
                viewport = mobile.locator(".chart-viewport").first
                expect(viewport).to_have_attribute("tabindex", "0")
                viewport.scroll_into_view_if_needed()
                bounds = viewport.bounding_box()
                plot = viewport.locator("svg")
                initial = plot.bounding_box()
                if initial["width"] > bounds["width"] + 1:
                    viewport.focus()
                    expect(viewport).to_be_focused()
                    for _ in range(30):
                        viewport.press("ArrowRight")
                        mobile.wait_for_timeout(60)
                        if plot.bounding_box()["x"] + initial["width"] <= bounds["x"] + bounds["width"] + 2:
                            break
                    final = plot.bounding_box()
                    assert final["x"] < initial["x"]
                    assert final["x"] + final["width"] <= bounds["x"] + bounds["width"] + 2
                    for _ in range(30):
                        viewport.press("ArrowLeft")
                        mobile.wait_for_timeout(60)
                        if plot.bounding_box()["x"] >= initial["x"] - 2:
                            break
                else:
                    assert initial["x"] >= bounds["x"] - 1 and initial["x"] + initial["width"] <= bounds["x"] + bounds["width"] + 1
                assert_no_horizontal_overflow(mobile)
                mobile.screenshot(path=str(OUTPUT / "quickstart-mobile.png"), full_page=True, animations="disabled")
                capture_readme_report(browser)
                browser.close()
        finally:
            server.shutdown()
            thread.join()
    print("Captured the actual one-file Python quickstart in dark, light and mobile layouts.")


if __name__ == "__main__":
    capture()
