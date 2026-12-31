"""A built page that loads Google Analytics and describes visitor counting
must also mention Google Analytics.

    python3 -m unittest test_visit_count -v

The main /privacy/ page already named both counters. About twenty app privacy,
support, and labs pages named only Cloudflare Web Analytics, while the same
static pages loaded Google Analytics 4. This test reads the committed HTML.
"""
import pathlib
import unittest

import visit_count

ROOT = pathlib.Path(__file__).resolve().parent
GA_ID = "G-7NC9NMW1P3"
COUNT_MARKERS = (
    "Cloudflare Web Analytics",
    "counts visits",
    "visit count",
    "counted by Cloudflare",
)


def _pages():
    for path in sorted(ROOT.glob("**/*.html")):
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith("support_bodies/") or rel.startswith("vendor/"):
            continue
        yield rel, path.read_text(encoding="utf-8", errors="replace")


def _html_files():
    for path in sorted(ROOT.glob("**/*.html")):
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith("vendor/"):
            continue
        yield rel, path.read_text(encoding="utf-8", errors="replace")


class VisitCountCopy(unittest.TestCase):
    def test_ga_page_that_describes_counting_names_google_analytics(self):
        missing = []
        checked = 0
        for rel, html in _pages():
            if GA_ID not in html:
                continue
            if not any(marker in html for marker in COUNT_MARKERS):
                continue
            checked += 1
            if "Google Analytics" not in html:
                missing.append(rel)
        self.assertGreater(checked, 0, "no built page described visitor counting")
        self.assertEqual(missing, [], "counted pages that load GA but never name it")

    def test_shared_paragraph_is_the_wording_on_corrected_pages(self):
        missing = []
        for rel, html in _pages():
            if GA_ID not in html:
                continue
            if "Cloudflare Web" not in html:
                continue
            if rel == "privacy/index.html":
                self.assertIn(visit_count.PRIVACY_GA_PARAGRAPH, html)
                continue
            if visit_count.WEB_GA_PARAGRAPH not in html:
                missing.append(rel)
        self.assertEqual(missing, [], "incomplete Cloudflare claim without the shared GA paragraph")

    def test_no_page_says_the_google_analytics_count_stays_off(self):
        hits = []
        for rel, html in _html_files():
            if "stays off" in html and "Google Analytics" in html:
                hits.append(rel)
        self.assertEqual(hits, [], "pages that still say the Google Analytics count stays off")

    def test_no_page_keeps_the_old_google_analytics_paragraph(self):
        hits = []
        for rel, html in _html_files():
            if visit_count.OLD_WEB_GA_PARAGRAPH in html:
                hits.append(rel)
            if visit_count.OLD_PRIVACY_GA_PARAGRAPH in html:
                hits.append(rel)
        self.assertEqual(hits, [], "pages that still keep the old Google Analytics paragraph")

    def test_control_privacy_page_already_named_both_counters(self):
        html = (ROOT / "privacy" / "index.html").read_text(encoding="utf-8")
        self.assertIn(GA_ID, html)
        self.assertIn("Cloudflare Web Analytics", html)
        self.assertIn("Google Analytics 4", html)
        self.assertIn(visit_count.PRIVACY_GA_PARAGRAPH, html)


if __name__ == "__main__":
    unittest.main()
