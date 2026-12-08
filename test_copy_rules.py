"""Each never-name guard still refuses the word, and still lets clean copy by.

    python3 -m unittest test_copy_rules -v

Run by .github/workflows/test.yml. One test class per guard, and each has a
CONTROL: clean copy must pass. Without the control a guard that refused
everything would look like a guard that works.

The word is never spelled out here. It is assembled the same way copy_rules
assembles it, in upper, lower and mixed case, so the tests prove the guards
match it without this file naming it.
"""
import contextlib, datetime, io, os, pathlib, tempfile, unittest
from zoneinfo import ZoneInfo

import check_never_name
import copy_rules
import make_guides
import make_kiy_pages
import publish_due_drafts

WORD = "".join(("Gu", "ten", "berg"))
CASES = (WORD, WORD.lower(), WORD.upper())
CLEAN = "<p>A new edition of an old book, with our own introduction.</p>"


def dirty(word):
    return "<p>Text from Project %s, tidied.</p>" % word


class CopyRules(unittest.TestCase):
    def test_matches_in_every_case(self):
        for w in CASES:
            self.assertTrue(copy_rules.names_source(dirty(w)), w)
            self.assertTrue(copy_rules.names_source("www.%s.org/ebooks/1" % w.lower()))

    def test_control_clean_copy_passes(self):
        self.assertFalse(copy_rules.names_source(CLEAN))
        self.assertFalse(copy_rules.names_source(""))
        self.assertFalse(copy_rules.names_source(None))

    def test_this_module_does_not_spell_it(self):
        for name in ("copy_rules.py", "check_never_name.py", "test_copy_rules.py"):
            text = pathlib.Path(name).read_text(encoding="utf-8").lower()
            self.assertNotIn(copy_rules.SOURCE_WORD, text, name)


class MakeGuidesGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = pathlib.Path(self.tmp.name) / "guide" / "index.html"
        self._patch = make_guides.nav.patch
        make_guides.nav.patch = lambda path: False  # the nav sync is not under test

    def tearDown(self):
        make_guides.nav.patch = self._patch
        self.tmp.cleanup()

    def test_refuses_and_writes_nothing(self):
        for w in CASES:
            with self.assertRaises(SystemExit) as cm:
                make_guides._write(self.out, dirty(w))
            self.assertIn("public domain source", str(cm.exception))
            self.assertFalse(self.out.exists(), "the page was written before the guard ran")

    def test_control_clean_copy_is_written(self):
        make_guides._write(self.out, CLEAN)
        self.assertEqual(self.out.read_text(encoding="utf-8"), CLEAN)


class MakeKiyPagesGuard(unittest.TestCase):
    def test_refuses(self):
        for w in CASES:
            with self.assertRaises(SystemExit) as cm:
                make_kiy_pages._guard(dirty(w), "/king-in-yellow/x/")
            self.assertIn("forbidden word", str(cm.exception))

    def test_still_refuses_its_other_rules(self):
        # Moving the source rule out must not have dropped the two beside it.
        for s in ("A best seller.", "A bestselling book.", "One — two", "One &ndash; two"):
            with self.assertRaises(SystemExit):
                make_kiy_pages._guard(s, "/king-in-yellow/x/")

    def test_control_clean_copy_passes(self):
        self.assertIsNone(make_kiy_pages._guard(CLEAN, "/king-in-yellow/x/"))


class PublishDueDraftsGuard(unittest.TestCase):
    """End to end: a due draft goes through main() in a scratch posts/ folder."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = os.getcwd()
        os.chdir(self.tmp.name)
        os.mkdir("posts")
        self.today = datetime.datetime.now(ZoneInfo("America/Chicago")).date().isoformat()

    def tearDown(self):
        os.chdir(self.cwd)
        self.tmp.cleanup()

    def _post(self, body, title="A quiet post"):
        p = pathlib.Path("posts/a.md")
        p.write_text("---\ntitle: %s\nslug: a\ndate: %s\ndraft: true\n---\n\n%s\n"
                     % (title, self.today, body), encoding="utf-8")
        return p

    def _run(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = publish_due_drafts.main(False)
        return code, buf.getvalue()

    def test_refuses_in_body_and_title_and_leaves_the_draft(self):
        for w in CASES:
            for kw in ({"body": "Sourced from %s." % w}, {"body": "Fine.", "title": "On %s" % w}):
                p = self._post(**kw)
                code, out = self._run()
                self.assertEqual(code, 1, out)
                self.assertIn(copy_rules.SOURCE_LABEL, out)
                self.assertNotIn("PUBLISHED", out)
                self.assertIn("draft: true", p.read_text(encoding="utf-8"))

    def test_control_clean_draft_is_published(self):
        p = self._post("A plain post about an old book.")
        code, out = self._run()
        self.assertEqual(code, 0, out)
        self.assertIn("PUBLISHED a", out)
        self.assertIn("draft: false", p.read_text(encoding="utf-8"))


class WholeRepoCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_finds_text_binary_name_and_zip_member(self):
        import zipfile
        (self.d / "page.html").write_text(dirty(WORD.upper()), encoding="utf-8")
        (self.d / "cover.jpg").write_bytes(b"\xff\xd8\x00" + WORD.encode() + b"\x00\xff")
        (self.d / ("from-%s.txt" % WORD.lower())).write_text("clean", encoding="utf-8")
        with zipfile.ZipFile(self.d / "book.epub", "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("OEBPS/ch1.xhtml", dirty(WORD) * 50)
        (self.d / "clean.html").write_text(CLEAN, encoding="utf-8")
        with zipfile.ZipFile(self.d / "clean.epub", "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("OEBPS/ch1.xhtml", CLEAN)
        hits = check_never_name.scan(sorted(str(p) for p in self.d.iterdir()))
        joined = "\n".join(hits)
        for want in ("page.html", "cover.jpg", "(in the file name)", "book.epub -> OEBPS/ch1.xhtml"):
            self.assertIn(want, joined)
        self.assertNotIn("clean.html", joined)
        self.assertNotIn("clean.epub", joined)

    def test_the_repo_itself_is_clean(self):
        self.assertEqual(check_never_name.scan(check_never_name._files()), [])


if __name__ == "__main__":
    unittest.main()
