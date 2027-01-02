"""Release-focused authoring, validation, metadata, and Markdown regression tests."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree

import scriptobello
from scriptobello.markup import markdown
from scriptobello.seo import normalize_base_url
from scriptobello.source import check_source
from scriptobello.navigation import Navigation


def cli(*args):
    return subprocess.run([sys.executable, "-m", "scriptobello", *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", timeout=40)


class StarterAndValidationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_all_starters_build_in_both_source_formats(self):
        for template in ("website", "docs", "report", "portfolio", "dashboard"):
            for mode in ("dsl", "python"):
                with self.subTest(template=template, mode=mode):
                    source = self.root / f"{template}-{mode}.py"
                    result = cli(source, "--init", "--template", template, "--format", mode, "--color", "#abc")
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("#AABBCC", source.read_text(encoding="utf-8"))
                    result = cli(source, "--check-source")
                    self.assertEqual(result.returncode, 0, result.stderr)
                    target = self.root / f"{template}-{mode}"
                    result = cli(source, "--build", "--strict", "--output", target)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    html = (target / "index.html").read_text(encoding="utf-8")
                    self.assertIn('data-theme="dark"', html)
                    if template == "report":
                        self.assertIn('class="metric-value">305', html)
                        self.assertIn('class="metric metric-change"', html)
                        self.assertIn("Monthly results", html)
                    if template == "dashboard":
                        self.assertIn('class="metric-value">400', html)
                        self.assertIn('data-goal="met"', html)
                        self.assertIn('(+20%)', html)
                        self.assertIn('data-kind="series-bar"', html)
                        self.assertIn('class="data-table"', html)
                        csv = (target / "shipments.csv").read_text(encoding="utf-8")
                        self.assertEqual(csv.splitlines(), ["Week,Shipped,Plan", "W1,84,90",
                                                           "W2,96,95", "W3,100,105", "W4,120,110"])
                    if template == "portfolio":
                        self.assertIn("Explore my work", html)
                        self.assertTrue((target / "work/index.html").is_file())

    def test_init_refuses_overwrite_or_invalid_options(self):
        path = self.root / "web.py"
        path.write_text("original")
        for args in ((path, "--init"), (self.root / "bad.txt", "--init"),
                     (self.root / "color.py", "--init", "--color", "blue"),
                     (self.root / "wrong.py", "--template", "report"),
                     (path, "--strict"), (path, "--no-reload", "--build")):
            with self.subTest(args=args):
                self.assertNotEqual(cli(*args).returncode, 0)
        self.assertEqual(path.read_text(), "original")
        self.assertFalse((self.root / "color.py").exists())

    def test_nonexecuting_check_source(self):
        marker = self.root / "side-effect"
        for name, body in (("native.py", f"from pathlib import Path\nPath({str(marker)!r}).touch()\n# @hero Home\n"),
                           ("dsl.py", f"@hero Home\n@python\nfrom pathlib import Path\nPath({str(marker)!r}).touch()\n@end\n")):
            with self.subTest(name=name):
                source = self.root / name
                source.write_text(body, encoding="utf-8")
                result = cli(source, "--check-source")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Python was not executed", result.stdout)
                self.assertFalse(marker.exists())

    def test_source_check_catches_invalid_syntax_fence_and_include(self):
        source = self.root / "web.py"
        for body in ("@hero Home\n@python\nif :\n@end\n",
                     "@hero Home\n" + chr(96) * 3 + "python\nprint(1)\n",
                     "@hero Home\n@include missing.md\n",
                     "@card Test\n", "return 1\n# @hero Home\n"):
            with self.subTest(body=body):
                source.write_text(body, encoding="utf-8")
                result = cli(source, "--check-source")
                self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse((self.root / "_site").exists())

    def test_strict_build_fails_before_writing_and_executes_once(self):
        source = self.root / "web.py"
        target = self.root / "public"
        source.write_text("@hero Home\n")
        scriptobello.build(source, target, strict=True)
        original = (target / "index.html").read_bytes()
        source.write_text("@hero Changed\n@button Broken | /missing/\n")
        with self.assertRaisesRegex(ValueError, "Link validation failed"):
            scriptobello.build(source, target, strict=True)
        self.assertEqual((target / "index.html").read_bytes(), original)
        result = cli(source, "--build", "--strict", "--output", target)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((target / "index.html").read_bytes(), original)
        marker = self.root / "counter.txt"
        source.write_text(f"@hero Working\n@python\nfrom pathlib import Path\n"
                          f"p = Path({str(marker)!r})\np.write_text((p.read_text() if p.exists() else '') + 'x')\n@end\n")
        result = cli(source, "--build", "--strict", "--output", target)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(marker.read_text(), "x")

    def test_parent_file_collision_preflight(self):
        source = self.root / "web.py"
        target = self.root / "public"
        source.write_text("@hero Original\n")
        scriptobello.build(source, target)
        original = (target / "index.html").read_bytes()
        (target / "guide").write_text("unrelated")
        source.write_text("@page Home | /\n@hero New\n@page Guide | /guide/\n@hero Guide\n")
        with self.assertRaisesRegex(ValueError, "parent is not a directory"):
            scriptobello.build(source, target)
        self.assertEqual((target / "index.html").read_bytes(), original)
        self.assertEqual((target / "guide").read_text(), "unrelated")


class SeoTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "web.py"
        self.output = self.root / "public"

    def test_sitemap_canonical_metadata_and_strict_portable_links(self):
        self.source.write_text("""@title Library & tools
@description Default description
@base-url https://example.com/docs
@page Home | /
@hero Home
@button Sitemap | /sitemap.xml
@page Guide | /guide/intro/
@page-description Detailed <guide> & examples
@hero Guide
@button Sitemap | /sitemap.xml
@page Privacy | /privacy/ | hidden
@hero Privacy
""", encoding="utf-8")
        scriptobello.build(self.source, self.output, strict=True)
        home = (self.output / "index.html").read_text(encoding="utf-8")
        guide = (self.output / "guide/intro/index.html").read_text(encoding="utf-8")
        self.assertIn('rel="canonical" href="https://example.com/docs/"', home)
        self.assertIn('rel="canonical" href="https://example.com/docs/guide/intro/"', guide)
        self.assertIn('content="Detailed &lt;guide&gt; &amp; examples"', guide)
        self.assertIn('property="og:title"', guide)
        self.assertIn('href="../../sitemap.xml"', guide)
        sitemap = ElementTree.parse(self.output / "sitemap.xml")
        urls = [node.text for node in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertEqual(urls, ["https://example.com/docs/", "https://example.com/docs/guide/intro/",
                                "https://example.com/docs/privacy/"])
        manifest = json.loads((self.output / ".scriptobello-manifest.json").read_text())
        self.assertIn("sitemap.xml", manifest["files"])

    def test_noindex_removes_owned_sitemap_only(self):
        self.source.write_text("@base-url https://example.com/\n@hero Home\n")
        scriptobello.build(self.source, self.output)
        sitemap = self.output / "sitemap.xml"
        self.assertTrue(sitemap.is_file())
        self.source.write_text("@base-url https://example.com/\n@robots noindex\n@hero Home\n")
        scriptobello.build(self.source, self.output)
        self.assertFalse(sitemap.exists())
        self.assertIn('content="noindex, nofollow"', (self.output / "index.html").read_text())
        self.source.write_text("@base-url https://example.com/\n@hero Home\n")
        sitemap.write_text("authored sitemap")
        with self.assertRaisesRegex(ValueError, "unrelated"):
            scriptobello.build(self.source, self.output)
        self.assertEqual(sitemap.read_text(), "authored sitemap")

    def test_metadata_input_validation(self):
        for url in ("javascript:alert(1)", "//example.com", "https://user:pass@example.com/",
                    "https://example.com/?x=1", "https://example.com/#fragment", "https://example.com/a/../b",
                    "https://example.com/a//b", "https://-invalid.example/", "https://example.com:bad/",
                    "https://example.com:/", "https://example.com/a b"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                normalize_base_url(url)
        self.assertEqual(normalize_base_url("https://EXAMPLE.com/docs"), "https://example.com/docs/")
        self.assertEqual(normalize_base_url("http://[::1]:8000/"), "http://[::1]:8000/")
        for source in ("@robots nonsense\n@hero Home", "@page-description misplaced\n@page Home | /\n@hero Home",
                       "@card Here\n@base-url https://example.com\n@end"):
            self.source.write_text(source)
            with self.assertRaises(ValueError):
                check_source(self.source)


class DownloadSourceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "web.py"
        self.output = self.root / "public"
        self.body = ("@download-source document.py\n@page Home | /\n@hero Café\n"
                     "@page Guide | /docs/guide/\n@button Download | /document.py\n")

    def test_download_opt_in_exact_bytes_and_nested_link(self):
        self.source.write_bytes(self.body.encode("utf-8"))
        scriptobello.build(self.source, self.output, strict=True)
        self.assertEqual((self.output / "document.py").read_bytes(), self.source.read_bytes())
        self.assertIn('href="../../document.py"',
                      (self.output / "docs/guide/index.html").read_text(encoding="utf-8"))
        self.source.write_text("@hero No download\n", encoding="utf-8")
        scriptobello.build(self.source, self.output, strict=True)
        self.assertFalse((self.output / "document.py").exists())

    def test_protect_unrelated_or_edited_source(self):
        self.source.write_text(self.body, encoding="utf-8")
        self.output.mkdir()
        target = self.output / "document.py"
        target.write_bytes(self.source.read_bytes())
        with self.assertRaisesRegex(ValueError, "unrelated"):
            scriptobello.build(self.source, self.output)
        target.unlink()
        scriptobello.build(self.source, self.output)
        target.write_text("hand edited", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "modified"):
            scriptobello.build(self.source, self.output)
        self.source.write_text("@hero No download", encoding="utf-8")
        scriptobello.build(self.source, self.output)
        self.assertEqual(target.read_text(encoding="utf-8"), "hand edited")

    def test_invalid_filenames_and_source_collision(self):
        for directive in ("@download-source ../oops.py", "@download-source CON.py",
                          "@download-source file.html", "@download-source /absolute.py",
                          "@download-source a.py\n@download-source b.py"):
            self.source.write_text(directive + "\n@hero Home", encoding="utf-8")
            with self.subTest(directive=directive), self.assertRaises(ValueError):
                check_source(self.source)
        self.source.write_text("@download-source web.py\n@hero Home", encoding="utf-8")
        original = self.source.read_bytes()
        with self.assertRaises(ValueError):
            scriptobello.build(self.source, self.root)
        self.assertEqual(self.source.read_bytes(), original)
        self.assertFalse((self.root / "index.html").exists())


class MarkdownReleaseTests(unittest.TestCase):
    def test_markdown_table_alignment_escaping_and_code_pipes(self):
        b = chr(96)
        rendered = markdown("| Label | Center | Number |\n| :--- | :---: | ---: |\n"
                            f"| a\\|b | {b}x|y{b} | <script> |\n")
        self.assertIn('<table class="markdown-table">', rendered)
        self.assertIn('scope="col" class="align-center"', rendered)
        self.assertIn('class="align-right">&lt;script&gt;', rendered)
        self.assertIn("a|b", rendered)
        self.assertIn("<code>x|y</code>", rendered)
        self.assertNotIn("<script>", rendered)

    def test_table_fences_and_malformed_rows_remain_literal(self):
        b = chr(96)
        table = "| A | B |\n| --- | --- |\n| 1 | 2 |"
        self.assertNotIn('<table class="markdown-table">', markdown(f"{b*3}text\n{table}\n{b*3}"))
        self.assertNotIn("<table", markdown("| A | B |\n| --- |\n| 1 | 2 |"))
        rendered = markdown(table + "\n| malformed |\n\nAfter")
        self.assertIn("<p>| malformed |</p>", rendered)
        self.assertIn("<p>After</p>", rendered)

    def test_task_lists_and_strikethrough_are_safe_and_localized(self):
        nav = Navigation("/", {"/"}, language="es")
        html = markdown("- [x] Done\n- [ ] ~~pending~~ <script>\n", nav)
        self.assertIn('aria-label="Completado"', html)
        self.assertIn('aria-label="Pendiente"', html)
        self.assertIn("<del>pending</del>", html)
        self.assertIn("&lt;script&gt;", html)


if __name__ == "__main__":
    unittest.main()
