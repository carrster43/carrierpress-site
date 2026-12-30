"""Cast title 36 stays off sale while HIDE_GREEK_ENGLISH_CAST_BUY is on.

    python3 -m unittest test_greek_cast_buy -v

The English Narrative Edition's Gumroad buy link is
jeffreycarrier.gumroad.com/l/cast?variant=36. While the switch is on, no built
page may carry that buy link. Turning the switch off must put the same link
back on the book page. Other Cast titles are not part of this check.
"""
import pathlib
import unittest

import books
import listen

ROOT = pathlib.Path(__file__).parent
PAGE = ROOT / "books" / "who-wants-to-be-greek-english-narrative-edition" / "index.html"
ASIN = "B07VPL3FS3"
TITLE = "Who Wants To Be Greek? English Narrative Edition"
BUY = "variant=36"


def variant36_buy_links(text):
    return [line for line in text.splitlines()
            if BUY in line and "gumroad.com/l/cast" in line]


class GreekCastBuy(unittest.TestCase):
    def test_switch_is_on_and_built_site_has_no_variant_36_buy_link(self):
        self.assertTrue(books.HIDE_GREEK_ENGLISH_CAST_BUY)
        hits = []
        for path in ROOT.rglob("*.html"):
            if ".git" in path.parts:
                continue
            found = variant36_buy_links(path.read_text(encoding="utf-8"))
            if found:
                hits.append("%s: %s" % (path.relative_to(ROOT), found[0][:160]))
        self.assertEqual(hits, [])
        page = PAGE.read_text(encoding="utf-8")
        self.assertIn("A corrected audio version is on the way.", page)
        self.assertIn("Listen now in Cast", page)
        self.assertIn("About Cast", page)
        self.assertNotIn("Buy the performance, $16.99", page)

    def test_buy_link_returns_when_the_switch_is_off(self):
        previous = books.HIDE_GREEK_ENGLISH_CAST_BUY
        try:
            books.HIDE_GREEK_ENGLISH_CAST_BUY = False
            html = "\n".join(listen.book_block(ASIN, TITLE))
        finally:
            books.HIDE_GREEK_ENGLISH_CAST_BUY = previous
        self.assertIn(BUY, html)
        self.assertIn("Buy the performance, $16.99", html)
        self.assertNotIn("A corrected audio version is on the way.", html)
        self.assertTrue(books.HIDE_GREEK_ENGLISH_CAST_BUY)


if __name__ == "__main__":
    unittest.main()
