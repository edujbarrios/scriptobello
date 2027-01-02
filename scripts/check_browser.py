"""Optional real-browser integration check; requires Playwright and Chromium."""
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright
from browser_checks import assert_clipboard, assert_embedded_image, assert_no_horizontal_overflow


SOURCE = """@title Browser demo
@color #8B5CF6
@copyright 2026 | Example
@footer-link Terms | /terms/
@page Home | /
@hero-style spotlight
@hero-align center
@hero-kicker Browser test
@hero-command pip install scriptobello
@hero-image cover.png | Example project cover
@hero-action Open documentation | /docs/
@hero-action Legal information | /terms/ | ghost
@hero Hello from ScriptoBello
@python
total = 42
@end
@metric total | Completed tasks
@details Code sample
```python
print("Hello")  # This sample fits on desktop and wraps on phones.
```
@end
@columns 2
@card First card
First body.
@end
@card Second card
Second body.
@end
@end
@accordion Configuration
@panel Basic options | open
Basic configuration.
@end
@panel Advanced options
Advanced configuration.
@end
@end
@link-list Helpful links
@link-item Reference | /docs/ | Read documentation
@link-item Terms | /terms/ | Legal information
@end
@banner Ready to continue? | accent
Choose a destination.
@actions
@button Read documentation | /docs/
@button Review terms | /terms/ | ghost
@end
@end
@page Docs | /docs/
@page-density compact
@width reading
@section-index inline
@page-browser-title Documentation test
@section-style accent
@section Unique documentation heading
Searchable content.

Extra context for a documentation section. Extra context for a documentation section. Extra context for a documentation section. Extra context for a documentation section. Extra context for a documentation section. Extra context for a documentation section. Extra context for a documentation section. Extra context for a documentation section. Café discovery appears late in this section.
```javascript
const result = "Hello";
```

READING_SPACE
@section Configuration API
Unordered heading match first in source.
@section API configuration
Exact heading match should appear first in search results.
@python
current, previous = 125, 100
records = [
    {"Service": "Café API", "ID": 9007199254740993, "Region": "Europe", "Amount": 10.2},
    {"Service": "Reports", "ID": 9007199254740992, "Region": "Europe", "Amount": -2.5},
    {"Service": "Storage", "Region": "Asia", "Amount": 1.1},
    {"Service": "Unknown", "Region": "Asia", "Amount": None},
]
@end
@metric-change current | previous | Requests | Previous month
@data-table records | Services
@data-table records | Regions | Region
@section Final documentation section
The end of the guide.
@page Terms | /terms/ | hidden
@page-robots noindex
@section-style plain
@section Terms of use
Legal content.
""".replace("READING_SPACE", "\n\n".join([
    "This paragraph supplies reading space for the table of contents check. " * 8
] * 10)) + "".join(f"@section Batchsample {i}\nResult {i}.\n" for i in range(23))


def main():
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "web.py"
        source.write_text(SOURCE, encoding="utf-8")
        (source.parent / "cover.png").write_bytes(
            (Path(__file__).resolve().parents[1] / "src/scriptobello/assets/logo.png").read_bytes())
        process = subprocess.Popen(
            [sys.executable, "-m", "scriptobello", str(source), "--port", "0"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            match = re.search(r"http://127\.0\.0\.1:(\d+)", process.stdout.readline())
            if not match:
                raise RuntimeError("Preview server did not start")
            url = match[0] + "/"
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
                context = browser.new_context(color_scheme="light", viewport={"width": 1280, "height": 800})
                page = context.new_page()
                context.grant_permissions(["clipboard-read", "clipboard-write"], origin=url.rstrip("/"))
                page.goto(url)
                hero = page.locator(".hero")
                expect(hero).to_have_attribute("data-style", "spotlight")
                expect(hero.locator(".hero-kicker")).to_have_text("Browser test")
                cover = hero.get_by_role("img", name="Example project cover")
                expect(cover).to_be_visible()
                assert_embedded_image(cover)
                hero.get_by_role("button", name="Copy command").click()
                expect(hero.locator(".copy-status")).to_have_text("Copied!")
                assert_clipboard(page, "pip install scriptobello")
                expect(hero.get_by_role("link", name="Open documentation")).to_have_attribute("href", "docs/index.html")
                expect(page.locator("html")).to_have_attribute("data-theme", "dark")
                expect(page.get_by_role("button", name="Switch to light mode")).to_be_visible()
                page.get_by_role("button", name="Switch to light mode").click()
                expect(page.locator("html")).to_have_attribute("data-theme", "light")
                expect(page.locator(".metric-value")).to_have_text("42")
                expect(page.locator(".details")).not_to_have_attribute("open", "")
                page.get_by_text("Code sample", exact=True).click()
                expect(page.locator(".details")).to_have_attribute("open", "")
                expect(page.locator(".code-language")).to_have_text("Python")
                code_region = page.get_by_role("region", name="Python code")
                expect(code_region).to_have_attribute("tabindex", "0")
                code_region.focus()
                expect(code_region).to_be_focused()
                page.get_by_role("button", name="Copy code").click()
                expect(page.locator(".code-block").get_by_role("button", name="Copied!")).to_be_visible()
                example = 'print("Hello")  # This sample fits on desktop and wraps on phones.'
                assert_clipboard(page, example)
                wrap = page.get_by_role("button", name="Wrap lines")
                expect(wrap).to_be_hidden()
                # Responsive layout and keyboard search should work at narrow viewport.
                page.set_viewport_size({"width": 390, "height": 844})
                expect(wrap).to_be_visible()
                assert wrap.bounding_box()["height"] >= 44
                wrap.focus()
                wrap.press("Space")
                expect(wrap).to_have_attribute("aria-pressed", "true")
                expect(code_region).to_have_css("white-space", "pre-wrap")
                page.locator(".code-block .copy-code").click()
                expect(page.locator(".code-block .copy-code")).to_have_attribute("data-success", "true")
                assert_clipboard(page, example)
                wrap.press("Enter")
                expect(code_region).to_have_css("white-space", "pre")
                reading = page.locator("main").bounding_box()
                assert reading and reading["x"] >= 23 and 390 - reading["x"] - reading["width"] >= 23
                image_bounds = cover.bounding_box()
                copy_bounds = hero.locator(".hero-copy").bounding_box()
                assert image_bounds and copy_bounds and image_bounds["y"] >= copy_bounds["y"] + copy_bounds["height"]
                primary = hero.get_by_role("link", name="Open documentation").bounding_box()
                ghost = hero.get_by_role("link", name="Legal information").bounding_box()
                assert primary and ghost and abs(primary["width"] - ghost["width"]) < 1 and ghost["y"] > primary["y"]
                first = page.locator(".columns .card").nth(0).bounding_box()
                second = page.locator(".columns .card").nth(1).bounding_box()
                assert first and second and abs(first["x"] - second["x"]) < 1
                assert second["y"] >= first["y"] + first["height"]
                assert_no_horizontal_overflow(page)
                resources = page.get_by_role("navigation", name="Helpful links")
                reference = resources.get_by_role("link", name="Reference Read documentation")
                expect(reference).to_have_attribute("href", "docs/index.html")
                reference.focus()
                expect(reference).to_be_focused()
                assert reference.bounding_box()["height"] >= 44
                banner = page.locator(".content-banner")
                expect(banner).to_have_attribute("data-tone", "accent")
                first_action = banner.get_by_role("link", name="Read documentation").bounding_box()
                second_action = banner.get_by_role("link", name="Review terms").bounding_box()
                assert first_action and second_action and abs(first_action["width"] - second_action["width"]) < 1 and second_action["y"] > first_action["y"]
                panels = page.locator(".accordion-panel")
                expect(panels.nth(0)).to_have_attribute("open", "")
                expect(panels.nth(1)).not_to_have_attribute("open", "")
                advanced = panels.nth(1).locator("summary")
                advanced.focus()
                advanced.press("Enter")
                expect(panels.nth(1)).to_have_attribute("open", "")
                expect(panels.nth(0)).not_to_have_attribute("open", "")
                assert_no_horizontal_overflow(page)
                page.keyboard.press("Control+k")
                search = page.get_by_role("searchbox", name="Search this site")
                expect(search).to_be_focused()
                search.fill("batchsample")
                results = page.locator("#site-search-list a")
                more = page.get_by_role("button", name="Show more results")
                expect(results).to_have_count(10)
                expect(page.locator("#site-search-status")).to_have_text("Showing 10 of 23 results")
                search.press("ArrowUp")
                expect(more).to_be_focused()
                more.press("Enter")
                expect(results).to_have_count(20)
                expect(results.nth(10)).to_be_focused()
                expect(page.locator("#site-search-status")).to_have_text("Showing 20 of 23 results")
                more.click()
                expect(results).to_have_count(23)
                expect(results.nth(20)).to_be_focused()
                expect(more).not_to_be_visible()
                expect(page.locator("#site-search-status")).to_have_text("23 results")
                search.fill("batchsample 22")
                expect(results).to_have_count(1)
                search.fill("batchsample")
                expect(results).to_have_count(10)
                search.fill("NoMatchAbsolutely123")
                expect(page.get_by_text("No results", exact=True)).to_be_visible()
                page.keyboard.press("Escape")
                expect(search).to_have_attribute("aria-expanded", "false")
                search.fill("cafe")
                result = page.locator("#site-search-list a").first
                expect(result.locator(".search-excerpt")).to_contain_text("Café discovery")
                expect(result.locator("mark")).to_have_text("Café")
                search.fill("api    configuration")
                expect(page.locator("#site-search-list a").first.locator("strong")).to_have_text("API configuration")
                search.fill("configuration API")
                expect(page.locator("#site-search-list a").first.locator("strong")).to_have_text("Configuration API")
                search.fill("UNIQUE DOCUMENTATION HEADING")
                expect(page.locator("#site-search-list a").first.locator("strong mark")).to_have_count(3)
                page.keyboard.press("Escape")
                expect(search).to_have_attribute("aria-expanded", "false")
                page.keyboard.press("Control+k")
                expect(search).to_have_attribute("aria-expanded", "true")
                page.keyboard.press("ArrowDown")
                expect(page.locator("#site-search-list a").first).to_be_focused()
                page.keyboard.press("Escape")
                expect(search).to_be_focused()
                expect(search).to_have_attribute("aria-expanded", "false")
                page.keyboard.press("ArrowDown")
                expect(page.locator("#site-search-list a").first).to_be_focused()
                page.keyboard.press("ArrowUp")
                expect(search).to_be_focused()
                page.keyboard.press("Enter")
                heading = page.get_by_role("heading", name="Unique documentation heading")
                expect(heading).to_be_visible()
                expect(page).to_have_title("Documentation test")
                expect(page.locator("main")).to_have_attribute("data-density", "compact")
                comparison = page.locator(".metric-change")
                expect(comparison).to_have_attribute("data-direction", "up")
                expect(comparison.locator(".metric-value")).to_have_text("125")
                expect(comparison.locator(".metric-change-percent")).to_have_text("(+25%)")
                expect(comparison.locator(".metric-baseline")).to_have_text("Previous month: 100")
                table = page.locator(".data-table").first
                other = page.locator(".data-table").last
                search_rows = table.get_by_role("searchbox", name="Filter rows: Services")
                expect(table.get_by_role("status")).to_have_text("Showing 4 of 4 rows")
                scope = table.get_by_role("combobox", name="Search in: Services")
                expect(other.get_by_role("combobox")).to_have_count(0)
                search_rows.fill("CAFE europe")
                scope.select_option(label="Region")
                expect(table.get_by_role("status")).to_have_text("Showing 0 of 4 rows")
                search_rows.fill("Europe")
                expect(table.get_by_role("status")).to_have_text("Showing 2 of 4 rows")
                scope.select_option(label="Service")
                expect(table.get_by_role("status")).to_have_text("Showing 0 of 4 rows")
                search_rows.press("Escape")
                expect(scope).to_have_value("0")
                search_rows.fill("CAFE")
                expect(table.get_by_role("status")).to_have_text("Showing 1 of 4 rows")
                table.get_by_role("button", name="Reset table").click()
                expect(scope).to_have_value("")
                search_rows.fill("CAFE europe")
                expect(table.get_by_role("status")).to_have_text("Showing 1 of 4 rows")
                expect(table.locator("tbody tr:visible td").first).to_have_text("Café API")
                expect(other.get_by_role("status")).to_have_text("Showing 4 of 4 rows")
                page.emulate_media(media="print")
                expect(table.locator("tbody tr:visible")).to_have_count(4)
                expect(table.locator(".data-table-toolbar")).not_to_be_visible()
                page.emulate_media(media="screen")
                expect(table.locator("tbody tr:visible")).to_have_count(1)
                search_rows.fill("not present")
                expect(table.get_by_role("status")).to_have_text("Showing 0 of 4 rows")
                expect(table.locator("tbody tr:visible")).to_have_count(0)
                expect(table.locator(".data-table-empty")).to_be_visible()
                search_rows.press("Escape")
                expect(table.locator(".data-table-empty")).not_to_be_visible()
                expect(search_rows).to_have_value("")
                table.get_by_role("button", name="Sort by ID").click()
                expect(table.locator("tbody tr td:first-child")).to_have_text(["Reports", "Café API", "Storage", "Unknown"])
                search_rows.fill("Europe")
                search_rows.press("Escape")
                expect(table.locator("th[aria-sort]")).to_have_attribute("aria-sort", "ascending")
                expect(table.locator("tbody tr:visible")).to_have_count(4)
                table.get_by_role("button", name="Reset table").click()
                expect(search_rows).to_be_focused()
                expect(table.get_by_role("status")).to_have_text("Showing 4 of 4 rows")
                sort = table.get_by_role("button", name="Sort by Amount")
                sort.focus()
                sort.press("Enter")
                expect(table.locator("th[aria-sort]")).to_have_attribute("aria-sort", "ascending")
                expect(table.locator("tbody tr td:first-child")).to_have_text(["Reports", "Storage", "Café API", "Unknown"])
                sort.press("Space")
                expect(table.locator("th[aria-sort]")).to_have_attribute("aria-sort", "descending")
                expect(table.locator("tbody tr td:first-child")).to_have_text(["Café API", "Storage", "Reports", "Unknown"])
                table.get_by_role("button", name="Sort by Region").click()
                expect(table.locator("th[aria-sort]")).to_have_count(1)
                expect(table.locator("tbody tr td:first-child")).to_have_text(["Storage", "Unknown", "Café API", "Reports"])
                table.get_by_role("button", name="Reset table").click()
                expect(table.locator("th[aria-sort]")).to_have_count(0)
                expect(table.locator("tbody tr td:first-child")).to_have_text(["Café API", "Reports", "Storage", "Unknown"])
                page.set_viewport_size({"width": 360, "height": 780})
                expect(search_rows).to_be_visible()
                assert_no_horizontal_overflow(page)
                page.set_viewport_size({"width": 1280, "height": 800})
                assert_no_horizontal_overflow(page)
                expect(heading).to_have_css("border-inline-start-width", "3px")
                expect(page.locator("main")).to_have_attribute("data-section-style", "accent")
                expect(page.locator("html")).to_have_attribute("data-theme", "light")
                expect(page.locator(".code-language")).to_have_text("JavaScript")
                expect(page.locator(".syntax-keyword")).to_have_text("const")
                page.get_by_role("button", name="Copy code").click()
                expect(page.locator(".code-block").get_by_role("button", name="Copied!")).to_be_visible()
                assert_clipboard(page, 'const result = "Hello";')
                page.set_viewport_size({"width": 1280, "height": 800})
                toc = page.locator(".toc-disclosure")
                expect(toc.get_by_role("link", name="Unique documentation heading")).to_have_attribute("aria-current", "location")
                toc.get_by_role("link", name="Final documentation section").click()
                expect(toc.get_by_role("link", name="Final documentation section")).to_have_attribute("aria-current", "location")
                expect(toc.get_by_role("link", name="Unique documentation heading")).not_to_have_attribute("aria-current", "location")
                page.keyboard.press("Control+Home")
                expect(toc.get_by_role("link", name="Unique documentation heading")).to_have_attribute("aria-current", "location")
                footer = page.get_by_role("navigation", name="Footer navigation")
                expect(page.get_by_role("navigation", name="Main navigation").get_by_role("link", name="Terms")).to_have_count(0)
                expect(page.locator(".footer-copyright")).to_have_text("© 2026 Example")
                footer.get_by_role("link", name="Terms").click()
                expect(page.get_by_role("heading", name="Terms of use")).to_be_visible()
                expect(page.locator("main")).to_have_attribute("data-section-style", "plain")
                assert page.request.get(url + "terms/").headers["x-robots-tag"] == "noindex, nofollow"
                expect(page.locator("html")).to_have_attribute("data-theme", "light")
                expect(footer.get_by_role("link", name="Terms")).to_have_attribute("aria-current", "page")
                page.get_by_role("navigation", name="Main navigation").get_by_role("link", name="Docs").click()
                expect(page.get_by_role("heading", name="Unique documentation heading")).to_be_visible()
                # A save triggers a browser reload; an error keeps the last page.
                source.write_text(SOURCE.replace("Unique documentation heading", "Updated documentation heading"), encoding="utf-8")
                expect(page.get_by_role("heading", name="Updated documentation heading")).to_be_visible(timeout=20000)
                source.write_text("@title Broken\n@python\ninvalid !!!\n@end\n", encoding="utf-8")
                expect(page.get_by_text("Preview build failed. Fix the source and save again; see the terminal for details.")).to_be_visible(timeout=20000)
                expect(page.get_by_role("heading", name="Updated documentation heading")).to_be_visible()
                source.write_text(SOURCE, encoding="utf-8")
                expect(page.get_by_role("heading", name="Unique documentation heading")).to_be_visible(timeout=20000)
                source.write_text(SOURCE.replace("@title Browser demo", "@title Browser demo\n@language es"), encoding="utf-8")
                expect(page.locator("html")).to_have_attribute("lang", "es", timeout=20000)
                expect(page.get_by_role("searchbox", name="Buscar en este sitio")).to_be_visible()
                expect(page.get_by_role("searchbox", name="Filtrar filas: Services")).to_be_visible()
                expect(page.locator(".data-table").first.get_by_role("status")).to_have_text("Mostrando 4 de 4 filas")
                expect(page.get_by_role("button", name="Cambiar a modo oscuro")).to_be_visible()
                expect(page.get_by_role("navigation", name="Navegación del pie de página")).to_be_visible()
                # No JavaScript means native HTML details/navigation still work;
                # runtime-only controls are not exposed as broken controls.
                noscript = browser.new_context(java_script_enabled=False)
                fallback = noscript.new_page()
                fallback.goto(url)
                expect(fallback.locator("html")).to_have_attribute("data-theme", "dark")
                expect(fallback.locator("#theme-toggle")).not_to_be_visible()
                expect(fallback.get_by_role("link", name="Docs")).to_be_visible()
                fallback.get_by_role("link", name="Docs").click()
                expect(fallback.locator(".toc-disclosure").get_by_role("link", name="Final documentation section")).to_be_visible()
                expect(fallback.locator(".toc-disclosure [aria-current]")).to_have_count(0)
                expect(fallback.locator(".data-table-toolbar").first).not_to_be_visible()
                expect(fallback.locator(".data-table").first.locator("tbody tr:visible")).to_have_count(4)
                expect(fallback.locator(".data-table-sort")).to_have_count(0)
                shortcuts = fallback.get_by_role("navigation", name="Ir a la sección")
                shortcuts.get_by_role("link", name="Final documentation section").click()
                expect(fallback).to_have_url(re.compile("#final-documentation-section$"))
                expect(fallback.locator("main h2:target")).to_have_text("Final documentation section")
                noscript.close()
                static = SOURCE.replace("@title Browser demo", "@title Browser demo\n@runtime static\n@theme light")
                source.write_text(static, encoding="utf-8")
                expect(page.locator("html")).to_have_attribute("data-runtime", "static", timeout=20000)
                page.goto(url)
                expect(page.locator("html")).to_have_attribute("data-theme", "light")
                expect(page.locator("script")).to_have_count(0)
                expect(page.locator(".wrap-code")).to_have_count(0)
                expect(page.get_by_role("searchbox")).to_have_count(0)
                page.goto(url + "docs/")
                expect(page.get_by_role("table", name="Services")).to_be_visible()
                expect(page.get_by_role("searchbox")).to_have_count(0)
                page.goto(url)
                page.get_by_text("Code sample", exact=True).click()
                expect(page.locator(".details")).to_have_attribute("open", "")
                source.write_text(static.replace("Hello from ScriptoBello", "Static refresh"), encoding="utf-8")
                page.reload()
                expect(page.get_by_role("heading", name="Static refresh")).to_be_visible()
                browser.close()
            print("Real browser: responsive layout, metric, details, clipboard, keyboard search, Spanish UI, theme persistence, live reload and error recovery passed.")
        finally:
            process.terminate()
            process.communicate(timeout=10)


if __name__ == "__main__":
    main()
