"""Optional real-browser integration check; requires Playwright and Chromium."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright


SOURCE = """@title Browser demo
@color #8B5CF6
@page Home | /
@hero Hello from ScriptoBello
@columns 2
@card First card
First body.
@end
@card Second card
Second body.
@end
@end
@page Docs | /docs/
@section Unique documentation heading
Searchable content.
"""


def main():
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "web.py"
        source.write_text(SOURCE, encoding="utf-8")
        process = subprocess.Popen(
            [sys.executable, "-m", "scriptobello", str(source), "--port", "0"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            match = re.search(r"http://127\.0\.0\.1:(\d+)", process.stdout.readline())
            if not match:
                raise RuntimeError("Preview server did not start")
            url = match[0] + "/"
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                context = browser.new_context(color_scheme="light", viewport={"width": 1280, "height": 800})
                page = context.new_page()
                page.goto(url)
                expect(page.locator("html")).to_have_attribute("data-theme", "dark")
                expect(page.get_by_role("button", name="Switch to light mode")).to_be_visible()
                page.get_by_role("button", name="Switch to light mode").click()
                expect(page.locator("html")).to_have_attribute("data-theme", "light")
                # Responsive layout and search should work at narrow viewport.
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.locator(".columns").evaluate("el => getComputedStyle(el).gridTemplateColumns.trim().split(/\\s+/).length") == 1
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.get_by_role("searchbox", name="Search this site").fill("Unique documentation heading")
                page.locator("#site-search-list a").filter(has_text="Unique documentation heading").first.click()
                expect(page.get_by_role("heading", name="Unique documentation heading")).to_be_visible()
                expect(page.locator("html")).to_have_attribute("data-theme", "light")
                # A save triggers a browser reload; an error keeps the last page.
                source.write_text(SOURCE.replace("Unique documentation heading", "Updated documentation heading"), encoding="utf-8")
                expect(page.get_by_role("heading", name="Updated documentation heading")).to_be_visible(timeout=20000)
                source.write_text("@title Broken\n@python\ninvalid !!!\n@end\n", encoding="utf-8")
                expect(page.get_by_text("Preview build failed. Fix the source and save again; see the terminal for details.")).to_be_visible(timeout=20000)
                expect(page.get_by_role("heading", name="Updated documentation heading")).to_be_visible()
                source.write_text(SOURCE, encoding="utf-8")
                expect(page.get_by_role("heading", name="Unique documentation heading")).to_be_visible(timeout=20000)
                browser.close()
            print("Real browser: responsive layout, dark default, theme persistence, search, live reload and error recovery passed.")
        finally:
            process.terminate()
            process.communicate(timeout=10)


if __name__ == "__main__":
    main()
