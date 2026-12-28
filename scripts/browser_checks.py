"""Browser assertions using Playwright's Python API and standard-library tools."""
import base64
import struct


def png_dimensions(data):
    assert data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR"
    return struct.unpack(">II", data[16:24])


def assert_no_horizontal_overflow(page):
    width, _ = png_dimensions(page.screenshot(full_page=True, scale="css", animations="disabled"))
    assert width == page.viewport_size["width"], (width, page.viewport_size)


def assert_embedded_image(locator):
    assert locator.is_visible()
    source = locator.get_attribute("src")
    assert source and source.startswith("data:image/png;base64,")
    width, height = png_dimensions(base64.b64decode(source.split(",", 1)[1], validate=True))
    assert width > 0 and height > 0
    assert locator.bounding_box()["height"] > 0


def assert_clipboard(page, expected):
    search = page.get_by_role("searchbox", name="Search this site")
    search.fill("")
    search.focus()
    page.keyboard.press("Control+v")
    from playwright.sync_api import expect
    expect(search).to_have_value(expected)
    search.fill("")
    page.keyboard.press("Escape")
