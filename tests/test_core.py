from pathlib import Path
import tempfile
import unittest

import scriptobello
from scriptobello.source import parse
from scriptobello.render import button


class CoreTests(unittest.TestCase):
    def test_build_demo(self):
        source = Path(__file__).resolve().parents[1] / "examples" / "site.py"
        with tempfile.TemporaryDirectory() as output:
            result = scriptobello.build(source, output, namespace={
                "records": [{"Month": "<January>", "Sales": 120}],
                "scriptobello": scriptobello,
            })
            home = (result / "index.html").read_text()
            reference = (result / "reference" / "index.html").read_text()
            self.assertIn("Write Python. Publish the web.", home)
            self.assertIn("&lt;January&gt;", home)
            self.assertIn('href="reference/index.html"', home)
            self.assertIn("build", reference)

    def test_ignore_fake_comments_and_inline_comments(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "web.py"
            path.write_text('x = """\n# @invalid: foo\n"""\nx = 2 # ignored\n# ## Heading\n')
            self.assertEqual(parse(path).pages[0].blocks[0].value, "## Heading")

    def test_reject_unsafe_button_and_routes(self):
        with self.assertRaises(ValueError):
            button("Click | javascript:alert(1)")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "web.py"
            path.write_text("# @page: Home | /../outside\n")
            with self.assertRaises(ValueError):
                parse(path)


if __name__ == "__main__":
    unittest.main()
