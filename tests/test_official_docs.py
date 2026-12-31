"""Regression and integration checks for the official documentation and legal pages."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

import scriptobello
from scriptobello.audit import audit_site
from scriptobello.render import render_site
from scriptobello.source import read_document
from scriptobello.includes import markdown_include

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"
GENERATOR = runpy.run_path(str(WEBSITE / "sync_docs.py"))
RELEASE = runpy.run_path(str(WEBSITE / "build.py"))


def cli(*args, cwd=ROOT):
    return subprocess.run([sys.executable, "-m", "scriptobello", *map(str, args)],
                          cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=40)


class LegalFooterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "web.py"

    def render(self, source, namespace=None):
        self.source.write_text(source, encoding="utf-8")
        document, _ = read_document(self.source)
        return dict(render_site(document, namespace or {}))

    def test_footer_hidden_page_and_relative_navigation(self):
        pages = self.render("""@title Example
@copyright 2026 | A & B <owner>
@footer Made with **ScriptoBello**
@footer-link Terms & privacy | /legal/terms/
@footer-link GitHub | https://github.com/
@page Home | /
@hero Welcome
@page Terms | /legal/terms/ | hidden
@section Terms
Legal content
""")
        self.assertEqual(len(pages), 2)
        home = pages[""]
        legal = pages["legal/terms"]
        self.assertIn("© 2026 A &amp; B &lt;owner&gt;", home)
        self.assertIn("Terms &amp; privacy", home)
        primary = home.split('<nav aria-label="Main navigation">', 1)[1].split("</nav>", 1)[0]
        self.assertNotIn("Terms", primary)
        self.assertIn('href="legal/terms/index.html"', home)
        self.assertIn('href="index.html" aria-current="page"', legal)
        self.assertIn('<strong>ScriptoBello</strong>', legal)
        self.assertEqual(audit_site(list(pages.items())), [])

    def test_footer_validation_and_default(self):
        default = self.render("@title Example\n@hero Home\n")[""]
        self.assertIn("Built with ScriptoBello", default)
        self.assertNotIn('class="footer-copyright"', default)
        for invalid in ("@footer-link Terms", "@footer-link | /x/", "@footer-link Terms | javascript:alert(1)",
                        "@page Home | / | private", "@card Card\n@copyright Test\n@end"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.render("@title Example\n" + invalid)
        pages = self.render("@title Example\n@footer-link Missing | /missing/\n@hero Home\n")
        self.assertTrue(audit_site(list(pages.items())))

    def test_native_comment_footer(self):
        pages = self.render("# @title Example\n# @language es\n# @copyright 2026 | Owner\n"
                            "# @footer-link Terms | /terms/\n# @page Home | /\n# @hero Home\n"
                            "# @page Terms | /terms/ | hidden\n# Legal\n")
        self.assertIn('aria-label="Navegación del pie de página"', pages[""])
        self.assertIn("© 2026 Owner", pages["terms"])

    def test_local_include_is_inert_and_searchable(self):
        (self.root / "guide.md").write_text("## Included heading\n\n<script>alert(1)</script>\n\n"
                                           "@python\nraise RuntimeError('not executed')\n@end\n"
                                           "[Terms](/terms/)\n", encoding="utf-8")
        pages = self.render("@title Example\n@page Home | /\n@include guide.md\n"
                            "@page Terms | /terms/ | hidden\n# Terms\n")
        html = pages[""]
        self.assertIn('id="included-heading"', html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("@python", html)
        self.assertIn('href="terms/index.html"', html)
        self.assertEqual(audit_site(list(pages.items())), [])

    def test_include_limits_and_traversal(self):
        self.source.write_text("@include sample.md", encoding="utf-8")
        (self.root / "data.txt").write_text("Text")
        (self.root / "bad.md").write_bytes(b"\xff")
        (self.root / "large.md").write_bytes(b"a" * (1024 * 1024 + 1))
        for value in ("../outside.md", str(self.root / "bad.md"), "data.txt", "bad.md", "large.md",
                      "missing.md", "https://example.com/doc.md", r"C:\guide.md"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                markdown_include(value, self.source)
        with tempfile.TemporaryDirectory() as external:
            outside = Path(external) / "outside.md"
            outside.write_text("outside")
            link = self.root / "link.md"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                return
            with self.assertRaises(ValueError):
                markdown_include("link.md", self.source)

    def test_long_fences_keep_inner_macros_inert(self):
        self.source.write_text("@title Demo\n" + chr(96) * 4 + "python\n" + chr(96) * 3 +
                               "\n@python\nraise RuntimeError('must not execute')\n@end\n" +
                               chr(96) * 3 + "\n" + chr(96) * 4 + "\n@hero After code\n",
                               encoding="utf-8")
        result = cli(self.source, "--build", "--output", self.root / "site")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = (self.root / "site/index.html").read_text(encoding="utf-8")
        self.assertIn('id="after-code"', html)
        self.assertIn("must not execute", html)
        self.assertIn("language-python", html)


class GuideText(HTMLParser):
    """Collect rendered guide text without search data, CSS or scripts."""
    def __init__(self):
        super().__init__()
        self.in_main = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main = True

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False

    def handle_data(self, data):
        if self.in_main:
            self.parts.append(data)


class OfficialDocumentationTests(unittest.TestCase):
    def test_generated_document_is_current(self):
        source = (WEBSITE / "scriptobello_web.py").read_text(encoding="utf-8")
        self.assertEqual(source, GENERATOR["generate"]())
        self.assertEqual(GENERATOR["project_version"](), scriptobello.__version__)
        self.assertIn(GENERATOR["source_revision"](), source)
        document, _ = read_document(WEBSITE / "scriptobello_web.py")
        def walk(blocks):
            for block in blocks:
                yield block.kind
                yield from walk(block.children)
        self.assertNotIn("include", [kind for page in document.pages for kind in walk(page.blocks)])
        self.assertIn("@autodoc scriptobello", source)

    def test_source_revision_changes_on_runtime_edit(self):
        with tempfile.TemporaryDirectory() as directory:
            fake = Path(directory)
            shutil.copytree(ROOT / "src/scriptobello", fake / "src/scriptobello",
                            ignore=shutil.ignore_patterns("__pycache__"))
            self.assertEqual(GENERATOR["source_revision"](fake), GENERATOR["source_revision"]())
            path = fake / "src/scriptobello/source.py"
            with path.open("a", encoding="utf-8") as file:
                file.write("\n# Changed source\n")
            self.assertNotEqual(GENERATOR["source_revision"](fake), GENERATOR["source_revision"]())

    def test_standalone_document_build_and_audit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "scriptobello_web.py"
            shutil.copyfile(WEBSITE / source.name, source)
            check = cli(source, "--check-links", cwd=root)
            self.assertEqual(check.returncode, 0, check.stderr)
            self.assertIn("Validated 11 page(s)", check.stdout)
            target = root / "public"
            build = cli(source, "--build", "--output", target, cwd=root)
            self.assertEqual(build.returncode, 0, build.stderr)
            self.assertEqual(len(list(target.rglob("index.html"))), 11)
            for route in ("copyright", "terms", "privacy", "start", "authoring", "api", "releases"):
                html = (target / route / "index.html").read_text(encoding="utf-8")
                self.assertIn("© 2026 Eduardo Barrios", html)
                self.assertIn('class="footer-links"', html)
            guides = GuideText()
            for page in target.rglob("index.html"):
                if page.parent.name != "releases":
                    guides.feed(page.read_text(encoding="utf-8"))
            guides.close()
            documented = set(re.findall(r"@([a-z][a-z0-9-]*)", "".join(guides.parts)))
            macros = {entry["name"] for entry in scriptobello.get_schema()["macros"]}
            self.assertFalse(macros - documented, f"Document these macros in the guides: {sorted(macros - documented)}")
            home = (target / "index.html").read_text(encoding="utf-8")
            self.assertIn('content="noindex, nofollow"', home)
            self.assertNotIn("DRAFT — public development preview", home)
            self.assertNotIn("Website legal review remains pending.", home)
            self.assertIn("DRAFT — for review before the final release.", (target / "terms/index.html").read_text(encoding="utf-8"))
            self.assertFalse((target / "sitemap.xml").exists())
            self.assertIn("build", (target / "api/index.html").read_text(encoding="utf-8"))
            data = (target / "data/index.html").read_text(encoding="utf-8")
            self.assertEqual(data.count('<figure class="chart"'), 13)
            self.assertIn('data-kind="series-line"', data)
            self.assertIn('data-kind="series-stacked"', data)
            self.assertIn('data-kind="series-stacked-percent"', data)
            self.assertIn("<caption>Monthly comparison</caption>", data)
            self.assertIn('id="chart-gallery"', data)
            self.assertIn('class="side-nav"', data)
            self.assertIn("Official documentation and legal footer",
                          (target / "releases/index.html").read_text(encoding="utf-8"))

    def test_official_reading_style_preserves_http_metadata_and_downloads(self):
        from website.runtime import create_official_app
        app = create_official_app(published=False)

        def fetch(path, method="GET"):
            response = []
            body = b"".join(app({"PATH_INFO": path, "REQUEST_METHOD": method},
                                lambda status, headers: response.extend([status, dict(headers)])))
            return *response, body

        status, headers, body = fetch("/")
        self.assertEqual(status, "200 OK")
        self.assertIn(b"Official documentation reading layout", body)
        self.assertNotIn(b"Website legal review remains pending.", body)
        self.assertEqual(int(headers["Content-Length"]), len(body))
        head_status, head_headers, head_body = fetch("/", "HEAD")
        self.assertEqual((head_status, head_headers, head_body), (status, headers, b""))
        status, headers, source = fetch("/scriptobello_web.py")
        self.assertEqual(status, "200 OK")
        self.assertEqual(source, (WEBSITE / "scriptobello_web.py").read_bytes())
        self.assertEqual(int(headers["Content-Length"]), len(source))
        self.assertNotIn(b"Official documentation reading layout", fetch("/schema.json")[2])
        self.assertIn(b"Official documentation reading layout", fetch("/missing/")[2])

    def test_release_gate_fails_closed(self):
        with self.assertRaises(ValueError):
            RELEASE["verify_release"](WEBSITE)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "requirements.txt").write_text("scriptobello==0.1.0\n")
            release = root / "release.json"
            release.write_text("[]")
            with self.assertRaises(ValueError):
                RELEASE["verify_release"](root)
            release.write_text(json.dumps({"approved_version": "0.1.0", "pypi_verified": True,
                                           "legal_reviewed": True, "public_site_approved": True}))
            (root / "scriptobello_web.py").write_text('expected_version = "0.1.0"\n', encoding="utf-8")
            (root / "content").mkdir()
            with self.assertRaises(ValueError):
                RELEASE["verify_release"](root)
            for name in ("release-status.md", "copyright.md", "terms.md", "privacy.md"):
                (root / "content" / name).write_text("Reviewed")
            self.assertEqual(RELEASE["verify_release"](root), "0.1.0")
            (root / "content/privacy.md").write_text("DRAFT — not reviewed", encoding="utf-8")
            with self.assertRaises(ValueError):
                RELEASE["verify_release"](root)

    def test_preview_mode_is_approved_but_final_release_is_separate(self):
        self.assertEqual(RELEASE["hosting_mode"](WEBSITE), "preview")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            status = root / "release.json"
            doc = root / "scriptobello_web.py"
            status.write_text(json.dumps({"public_preview_approved": False}))
            with self.assertRaises(ValueError):
                RELEASE["hosting_mode"](root)
            status.write_text(json.dumps({"public_preview_approved": True}))
            doc.write_text("DRAFT — for review before the final release.", encoding="utf-8")
            with self.assertRaises(ValueError):
                RELEASE["hosting_mode"](root)
            doc.write_text("@robots noindex\nDRAFT — for review before the final release.", encoding="utf-8")
            self.assertEqual(RELEASE["hosting_mode"](root), "preview")
            # An incomplete final launch must fail instead of silently falling back to preview.
            status.write_text(json.dumps({"public_preview_approved": True, "public_site_approved": True}))
            with self.assertRaises((ValueError, OSError)):
                RELEASE["hosting_mode"](root)

    def test_unreleased_code_cannot_replace_the_published_deployment(self):
        from website.deployment import ignore_production, matches_published
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "website").mkdir()
            shutil.copyfile(ROOT / "pyproject.toml", root / "pyproject.toml")
            shutil.copytree(ROOT / "src/scriptobello", root / "src/scriptobello",
                            ignore=shutil.ignore_patterns("__pycache__"))
            version = GENERATOR["project_version"](root)
            (root / "website/requirements.txt").write_text(f"scriptobello=={version}\n")
            status = root / "website/release.json"
            verified = {"pypi_verified": True, "approved_version": version,
                        "published_source_revision": GENERATOR["source_revision"](root)}
            status.write_text(json.dumps(verified))
            self.assertTrue(matches_published(root))
            self.assertFalse(ignore_production(root, environment="production"))
            path = root / "src/scriptobello/theme.py"
            path.write_text(path.read_text(encoding="utf-8") + "\n# unreleased\n", encoding="utf-8")
            self.assertFalse(matches_published(root))
            self.assertTrue(ignore_production(root, environment="production"))
            self.assertFalse(ignore_production(root, environment="preview"))
            verified["published_source_revision"] = GENERATOR["source_revision"](root)
            verified["pypi_verified"] = False
            status.write_text(json.dumps(verified))
            self.assertTrue(ignore_production(root, environment="production"))

    def test_fragments_cannot_inject_macros(self):
        with tempfile.TemporaryDirectory() as directory:
            fragment = Path(directory) / "bad.md"
            fragment.write_text("@python\nraise RuntimeError()\n@end")
            with self.assertRaises(ValueError):
                GENERATOR["fragment_text"](fragment)


if __name__ == "__main__":
    unittest.main()
