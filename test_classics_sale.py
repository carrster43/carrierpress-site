"""The Reader's Editions on sale: what is committed agrees with itself. Exact checks.

    python3 -m unittest test_classics_sale -v

classics_sale.py already stops build.py when its inputs disagree. These tests read
the files that are COMMITTED, the ones a visitor is served, so a hand edit or a
half run cannot leave a Buy button with the wrong book behind it, or a search row
that says "for sale" over the wrong title. Standard library only.
"""
import json
import os
import re
import unittest

import classics_sale

HERE = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(HERE, *parts), encoding="utf-8") as f:
        return f.read()


def _index():
    shard = json.loads(_read("pd", "meta.json"))["shard"]
    recs, k = {}, 0
    while os.path.exists(os.path.join(HERE, "pd", "r", "%d.json" % k)):
        for i, rec in enumerate(json.loads(_read("pd", "r", "%d.json" % k))):
            recs[k * shard + i] = rec
        k += 1
    return recs


class Committed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sale = json.loads(_read("pd", "sale.json"))
        cls.search = json.loads(_read("pd", "sale-search.json"))
        cls.ours = cls.search.pop("ours", [])
        cls.index = _index()
        cls.catalog = json.loads(_read("catalog.json"))

    def test_search_file_lists_exactly_the_titles_on_sale(self):
        self.assertEqual(sorted(int(n) for n in self.sale),
                         sorted(row[0] for row in self.search.values()))

    def test_each_search_row_sits_on_its_own_book_in_the_index(self):
        for rank, row in self.search.items():
            n, price, slug, flag = row[:4]
            self.assertEqual(self.index[int(rank)][0], n, "rank %s" % rank)
            self.assertEqual([price, slug, flag],
                             [self.sale[str(n)][0], self.sale[str(n)][1], self.sale[str(n)][3]])

    def test_every_title_has_its_page_and_the_buy_button_names_that_book(self):
        for n, (price, slug, thumb, flag) in self.sale.items():
            page = _read("classics", slug, "index.html")
            self.assertIn(classics_sale.MARK, page)
            self.assertEqual(re.findall(r'href="(/__gate/[^"]*)"', page),
                             ["/__gate/classics/buy?book=lib_%06d" % int(n)], slug)
            self.assertIn("$%.2f" % price, page)
            self.assertIn(classics_sale.DELIVERY, page)
            self.assertTrue(os.path.exists(os.path.join(HERE, thumb.lstrip("/"))), thumb)
            # A title some countries cannot buy says so; one sold everywhere does not.
            self.assertEqual("Not for sale to buyers in" in page, bool(flag), slug)
            self.assertEqual("Sold worldwide." in page, not flag, slug)

    def test_no_page_is_left_over_from_a_title_no_longer_on_sale(self):
        made = {d for d in os.listdir(os.path.join(HERE, "classics"))
                if os.path.isfile(os.path.join(HERE, "classics", d, "index.html"))
                and classics_sale.MARK in _read("classics", d, "index.html")}
        self.assertEqual(made, {row[1] for row in self.sale.values()})

    def test_the_ai_note_is_the_last_line_of_the_introduction(self):
        for _, slug, _, _ in self.sale.values():
            section = re.search(r'<section[^>]*class="[^"]*re-intro.*?</section>',
                                _read("classics", slug, "index.html"), re.S)
            self.assertIsNotNone(section, slug)
            last = re.findall(r"<p[^>]*>", section.group(0))[-1]
            self.assertIn("re-ai", last, slug)

    def test_rows_hidden_as_ours_are_books_on_our_shelf_and_not_on_sale(self):
        shelf = {classics_sale._main_title(b["t"])
                 for sec in self.catalog["sections"] for b in sec["books"]}
        for rank in self.ours:
            self.assertIn(classics_sale._main_title(self.index[rank][1]), shelf)
            self.assertNotIn(str(rank), self.search)

    def test_a_held_title_is_nowhere_on_sale(self):
        self.assertTrue(classics_sale.HELD)
        slugs = set(os.listdir(os.path.join(HERE, "classics")))
        for n in classics_sale.HELD:
            self.assertNotIn(str(n), self.sale)
            self.assertNotIn(n, [row[0] for row in self.search.values()])
            self.assertFalse(os.path.exists(os.path.join(HERE, "assets", "classics", "%d.jpg" % n)))
            # No page buys it, and search does not offer it: everything in search can
            # be bought (author 2026-12-11).
            for d in slugs:
                f = os.path.join(HERE, "classics", d, "index.html")
                if os.path.isfile(f):
                    self.assertNotIn("book=lib_%06d" % n, _read("classics", d, "index.html"), d)
            self.assertNotIn(n, [rec[0] for rec in self.index.values()])

    def test_listing_has_one_card_per_title(self):
        page = _read("classics", "index.html")
        for _, slug, _, _ in self.sale.values():
            # One card: its cover links to the page, and so does its title.
            self.assertEqual(page.count('<a class="cover" href="/classics/%s/"' % slug), 1, slug)


if __name__ == "__main__":
    unittest.main()
