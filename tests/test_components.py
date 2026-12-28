"""Responsive layout, media and metadata integration tests."""
import base64
from pathlib import Path
import tempfile
import unittest

import scriptobello
from scriptobello.highlight import python_code
from scriptobello.source import read_document

_PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aMYsAAAAASUVORK5CYII=")


class ComponentTests(unittest.TestCase):
    def test_components_and_media(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pixel.png").write_bytes(_PNG)
            source = root / "site.py"
            source.write_text("""@title Modern
@description A safe <description>
@language es
@footer Footer **text**
@columns 2
@card First card
Card prose.
@image pixel.png | Accessible photo | Caption
@end
@card Second card
@button Example | https://example.com/
@end
@end
@gallery 2
@image https://example.com/photo.webp | Remote photo
@end
```python
def hello():
    return "<safe>"
```
""", encoding="utf-8")
            output = scriptobello.build(source, root / "out")
            html = (output / "index.html").read_text()
            for item in ('lang="es"', 'content="A safe &lt;description&gt;"', 'Footer <strong>text</strong>',
                         'class="columns" style="--columns:2"', 'class="gallery"', 'class="card"',
                         'data:image/png;base64,', 'alt="Accessible photo"', '<figcaption>Caption',
                         'src="https://example.com/photo.webp"', 'class="syntax-keyword">def',
                         '&lt;safe&gt;'):
                self.assertIn(item, html)

    def test_invalid_layouts_and_local_media_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "site.py"
            for value, error in [
                ("@columns 8\n@end", "expects 2, 3 or 4"),
                ("@card Missing close", "unclosed @card"),
                ("@end", "Unexpected @end"),
                ("@card Card\n@page Other\n@end", "not allowed inside"),
                ("@image ../secret.png | Secret", "within the document directory"),
                ("@image javascript:alert | Unsafe", "must use an HTTPS/HTTP URL"),
            ]:
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, error):
                    source.write_text(value)
                    scriptobello.build(source, root / "out")

    def test_native_comment_layout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "site.py"
            source.write_text("# @columns: 2\n# @card: A\n# Content\n# @end\n# @end\n")
            document, code = read_document(source)
            self.assertIsNone(code)
            self.assertEqual(document.pages[0].blocks[0].children[0].kind, "card")

    def test_python_highlight_is_escaped_and_preserves_incomplete_code(self):
        self.assertIn('syntax-keyword">return', python_code('return "<tag>"'))
        self.assertNotIn("<tag>", python_code('return "<tag>"'))
        self.assertEqual(python_code('x = (\n<'), 'x = (\n&lt;')


if __name__ == "__main__":
    unittest.main()
