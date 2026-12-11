"""Pay first classics: the shopper's path, checked on the committed pages.

    python3 -m unittest test_classics_pay -v

Standard library only.
"""
import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(HERE, *parts), encoding="utf-8") as f:
        return f.read()


def _main(page):
    return re.search(r'<main id="main">.*</main>', page, re.S).group(0)


class PayFirst(unittest.TestCase):
    PAGES = ("classics/book/index.html", "classics/your-book/index.html", "request/index.html")

    def test_no_email_form_anywhere_in_the_path(self):
        for p in self.PAGES:
            page = _read(p)
            self.assertNotIn("<form", page, p)
            self.assertNotIn('type="email"', page, p)
            self.assertNotIn("mailerlite", page.lower(), p)
        self.assertNotIn("/request/", _read("assets/search.js"))
        self.assertNotIn("email you the day", _read("assets/search.js"))

    def test_every_id_the_script_uses_is_on_its_page(self):
        js = _read("assets/classics-buy.js")
        for prefix, p in (("cb", self.PAGES[0]), ("yb", self.PAGES[1])):
            page = _read(p)
            for i in set(re.findall(r'"(%s(?:-[a-z]+)*)"' % prefix, js)):
                self.assertIn('id="%s"' % i, page, "%s wants #%s" % (p, i)) if not i.endswith("-why") else None

    def test_the_buyers_page_measures_nothing(self):
        page = _read(self.PAGES[1])
        for w in ("googletagmanager", "gtag", "measure.js"):
            self.assertNotIn(w, page)
        self.assertIn('name="referrer" content="no-referrer"', page)

    def test_pages_are_kept_out_of_search_engines_and_the_sitemap(self):
        for p in self.PAGES:
            self.assertIn('content="noindex"', _read(p), p)
        sitemap = _read("sitemap.xml")
        for u in ("/classics/book/", "/classics/your-book/", "/request/"):
            self.assertNotIn("carrierpress.com%s<" % u, sitemap)

    def test_old_links_still_arrive(self):
        self.assertIn("/classics/book/", _read("request/index.html"))

    def test_our_words_carry_no_dashes_and_ai_note_is_last(self):
        for p in self.PAGES[:2]:
            self.assertNotRegex(re.sub(r"<[^>]+>", "", _main(_read(p))), "[–—]")
        text = [t for t in re.findall(r"<p[^>]*>.*?</p>", _main(_read(self.PAGES[0])), re.S) if "JavaScript" not in t]
        self.assertIn("Claude (Anthropic)", text[-1])

    def test_the_index_is_whole(self):
        meta = json.loads(_read("pd", "meta.json"))
        n, k, seen = 0, 0, set()
        while os.path.exists(os.path.join(HERE, "pd", "r", "%d.json" % k)):
            recs = json.loads(_read("pd", "r", "%d.json" % k))
            seen.update(r[0] for r in recs)
            n += len(recs)
            k += 1
        self.assertEqual(n, meta["books"])
        self.assertEqual(len(seen), n)


if __name__ == "__main__":
    unittest.main()
