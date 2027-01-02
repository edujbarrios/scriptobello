"""Rebuild real README screenshots from the example documents.

Optional developer dependencies: matplotlib and playwright (with Chromium).
Run from anywhere with: python scripts/capture_readme.py
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread

from playwright.sync_api import expect, sync_playwright
from browser_checks import assert_embedded_image, assert_no_horizontal_overflow


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "website" / "screenshots" / "readme"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def capture():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for name in ("website", "docs", "report", "advanced", "charts"):
            subprocess.run(
                [sys.executable, "-m", "scriptobello",
                 str(ROOT / "examples" / f"readme_{name}.py"),
                 "--build", "--output", str(root / name)],
                check=True, env={**os.environ, "MPLBACKEND": "Agg"},
            )
        subprocess.run([sys.executable, "-m", "scriptobello",
                        str(ROOT / "examples/components.py"), "--build", "--strict",
                        "--output", str(root / "components")], check=True)
        subprocess.run([sys.executable, "-m", "scriptobello",
                        str(ROOT / "examples/executed_report.py"), "--build", "--strict",
                        "--output", str(root / "executed")], check=True)
        subprocess.run([sys.executable, "-m", "scriptobello",
                        str(ROOT / "examples/dashboard_quickstart.py"), "--build", "--strict",
                        "--output", str(root / "quickstart")], check=True)
        subprocess.run([sys.executable, "-m", "scriptobello",
                        str(ROOT / "examples/hello.py"), "--build", "--strict",
                        "--output", str(root / "hello")], check=True)
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=directory))
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    executable_path=os.environ.get("CHROMIUM_PATH"))
                context = browser.new_context(
                    viewport={"width": 1200, "height": 780},
                    device_scale_factor=1, color_scheme="light")
                page = context.new_page()

                def shot(url, heading, filename, height=780, *, full_page=False):
                    page.set_viewport_size({"width": 1200, "height": height})
                    response = page.goto(base + url)
                    assert response and response.ok, url
                    expect(page.get_by_role("heading", name=heading, exact=True)).to_be_visible()
                    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
                    page.screenshot(path=str(OUTPUT / filename), full_page=full_page, animations="disabled")

                shot("/hello/", "Hello, Python!", "hello-report.png", 820, full_page=True)
                expect(page.locator(".metric-value")).to_have_text("44")
                expect(page.get_by_role("img", name="Monthly sales")).to_be_visible()
                shot("/website/", "Make your ideas visible", "website-dark.png", 740, full_page=True)
                page.get_by_role("button", name="Switch to light mode").click()
                expect(page.locator("html")).to_have_attribute("data-theme", "light")
                page.screenshot(path=str(OUTPUT / "website-light.png"), full_page=True, animations="disabled")

                # A new visitor gets dark mode and a responsive one-column layout.
                mobile = browser.new_context(
                    viewport={"width": 390, "height": 844}, device_scale_factor=1,
                    is_mobile=True, has_touch=True, color_scheme="light")
                phone = mobile.new_page()
                phone.goto(base + "/website/")
                expect(phone.locator("html")).to_have_attribute("data-theme", "dark")
                assert_no_horizontal_overflow(phone)
                phone.screenshot(path=str(OUTPUT / "website-mobile.png"), full_page=True, animations="disabled")
                mobile.close()

                shot("/docs/reference/", "API reference", "api-reference.png", 840)
                expect(page.locator(".api-signature").first).to_be_visible()
                shot("/report/", "A quarter of growth", "data-report.png", 820, full_page=True)
                expect(page.locator(".plot img")).to_be_visible()
                assert_embedded_image(page.locator(".plot img"))
                page.set_viewport_size({"width": 1200, "height": 820})
                response = page.goto(base + "/advanced/")
                assert response and response.ok
                expect(page.get_by_role("heading", name="Indicadores del proyecto")).to_be_visible()
                expect(page.locator("html")).to_have_attribute("lang", "es")
                expect(page.locator("html")).to_have_attribute("data-theme", "dark")
                page.get_by_text("¿Cómo se calcula el progreso?", exact=True).click()
                expect(page.get_by_role("button", name="Copiar código")).to_be_visible()
                page.screenshot(path=str(OUTPUT / "advanced.png"), full_page=True, animations="disabled")
                shot("/components/", "Your first release", "components.png", 820, full_page=True)
                expect(page.get_by_role("tab", name="Development")).to_have_attribute("aria-selected", "true")
                expect(page.get_by_role("progressbar", name="Release readiness")).to_have_attribute("value", "3")
                shot("/executed/", "A report that runs", "executed-report.png", 820, full_page=True)
                expect(page.locator(".brand")).to_have_text("Executable report")
                expect(page.locator(".execution-cell .text-output pre").first).to_have_text("Mean score: 91.0")
                expect(page.locator(".execution-cell .text-output pre").last).to_have_text("Maximum: 97")
                expect(page.locator("script")).to_have_count(0)
                page.set_viewport_size({"width": 390, "height": 844})
                assert_no_horizontal_overflow(page)
                expect(page.locator(".execution-cell .text-output pre").first).to_have_text("Mean score: 91.0")
                shot("/charts/", "A report from one file", "charts.png", 820, full_page=True)
                expect(page.locator("figure.chart")).to_have_count(3)
                expect(page.get_by_role("img", name="Monthly sales")).to_be_visible()
                expect(page.locator(".execution-cell .text-output pre")).to_have_text("Total sales: 107")
                page.locator(".chart-data summary").first.click()
                expect(page.get_by_role("cell", name="18", exact=True)).to_be_visible()
                page.set_viewport_size({"width": 390, "height": 844})
                assert_no_horizontal_overflow(page)
                shot("/quickstart/", "Project Atlas", "quickstart.png", 1000, full_page=True)
                expect(page.locator(".metric-value")).to_have_text(["4/4", "65 days", "7%"])
                expect(page.locator("figure.chart")).to_have_count(2)
                expect(page.get_by_role("heading", name="Analysis and conclusions")).to_be_visible()
                assert_no_horizontal_overflow(page)
                destination = ROOT / "docs" / "images" / "readme-quickstart-desktop.png"
                destination.parent.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(destination), full_page=True, animations="disabled")
                browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
    print(f"Captured real browser screenshots in {OUTPUT}")


if __name__ == "__main__":
    capture()
