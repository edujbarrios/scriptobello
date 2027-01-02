import unittest

from scriptobello.audit import audit_site


class AuditHintTests(unittest.TestCase):
    def test_scoped_anchor_and_nested_route(self):
        pages = [("guide", '<h2 id="installl"></h2><a href="setup/#instal"></a><a href="setpu/"></a>'),
                 ("guide/setup", '<h2 id="install"></h2>')]
        issues = audit_site(pages)
        self.assertEqual(len(issues), 2)
        self.assertIn("Did you mean '#install'?", issues[0])
        self.assertIn("Did you mean '/guide/setup'?", issues[1])

    def test_no_guess_for_unrelated_external_or_long_links(self):
        pages = [("", '<a href="https://example.com"></a><a href="#xyz"></a>'
                      '<a href="#' + "a" * 300 + '"></a><div id="start"></div>')]
        issues = audit_site(pages)
        self.assertEqual(len(issues), 2)
        self.assertNotIn("Did you mean", str(issues))
