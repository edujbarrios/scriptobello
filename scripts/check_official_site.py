"""Build and smoke-test the official documentation, with real browser screenshots."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
import shutil
from pathlib import Path
import subprocess
import sys
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"
OUTPUT = WEBSITE / "public"
CAPTURES = WEBSITE / "screenshots"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def main():
    subprocess.run([sys.executable, str(WEBSITE / "build.py")], check=True, cwd=ROOT)
    CAPTURES.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(OUTPUT)))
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
            expect(page.get_by_role("heading", name="Write Python. Publish the web.")).to_be_visible()
            expect(page.locator("html")).to_have_attribute("data-theme", "dark")
            assert page.locator("html").evaluate("el => getComputedStyle(el).getPropertyValue('--seed').trim()") == "#40E0D0"
            source = page.request.get(base + "scriptobello_web.py")
            assert source.ok and source.body() == (WEBSITE / "scriptobello_web.py").read_bytes()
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
            assert not errors, errors
            mobile = browser.new_page(viewport={"width": 390, "height": 844}, color_scheme="light", is_mobile=True, has_touch=True)
            response = mobile.goto(base)
            assert response and response.ok
            expect(mobile.locator("html")).to_have_attribute("data-theme", "dark")
            assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            mobile.screenshot(path=str(CAPTURES / "official-home-mobile.png"), full_page=True, animations="disabled")
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    shutil.copyfile(CAPTURES / "official-home-dark.png", ROOT / "docs/images/official-home-dark.png")
    print("Official documentation: desktop, mobile, themes, generated API and legal footer passed.")


if __name__ == "__main__":
    main()
