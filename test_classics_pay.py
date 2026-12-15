"""Pay first classics: the shopper's path, checked on the committed pages.

    python3 -m unittest test_classics_pay -v

Standard library only.
"""
import json
import os
import re
import shutil
import subprocess
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(HERE, *parts), encoding="utf-8") as f:
        return f.read()


def _main(page):
    return re.search(r'<main id="main">.*</main>', page, re.S).group(0)


# Runs assets/classics-buy.js on a pretend book page and prints the title and author it shows.
# argv: the script, what the gate says, what the index says, and which of the two answers last.
BOOK_PAGE = r"""
const [file, offer, rec, last] = process.argv.slice(1);
const ids = {}, el = () => ({ textContent: "", hidden: false, addEventListener() {} });
globalThis.document = { getElementById: (i) => (/^yb/.test(i) ? null : (ids[i] = ids[i] || el())), querySelectorAll: () => [], title: "" };
globalThis.location = { search: "?b=1&r=0", href: "https://carrierpress.com/classics/book/?b=1&r=0" };
globalThis.localStorage = { getItem: () => null, setItem() {} };
globalThis.addEventListener = () => {};
globalThis.fetch = (u) => new Promise((ok) => {
  const gate = u.startsWith("/__gate/");
  setTimeout(() => ok({ ok: true, json: async () => JSON.parse(gate ? offer : rec) }), gate === (last === "gate") ? 40 : 1);
});
new Function(require("fs").readFileSync(file, "utf8"))();
setTimeout(() => console.log(JSON.stringify([ids["cb-title"].textContent, ids["cb-by"].textContent, ids["cb-cover-by"].textContent])), 150);
"""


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

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_an_empty_author_from_the_gate_never_blanks_the_page(self):
        def shown(gate, index, last, credit=None, index_credit=None):
            offer = {"ok": True, "title": "Emma", "author": gate, "ready": True, "price": 799}
            recs = [[1, "Emma: A Novel", index]]
            if credit:
                offer["credit"] = credit
            if index_credit:
                recs[0].append(index_credit)
            out = subprocess.run(["node", "-e", BOOK_PAGE, os.path.join(HERE, "assets", "classics-buy.js"),
                                  json.dumps(offer), json.dumps(recs), last], capture_output=True, text=True, timeout=60)
            self.assertEqual(out.returncode, 0, out.stderr)
            return json.loads(out.stdout)
        for last in ("gate", "index"):
            # The gate has no author: the index's stays, whichever answer lands last.
            self.assertEqual(shown("", "Jane Austen", last), ["Emma", "by Jane Austen", "Jane Austen"], last)
            # The gate has one: it wins. Nobody has one: nothing is claimed.
            self.assertEqual(shown("Jane Austen", "J. Austen", last), ["Emma", "by Jane Austen", "Jane Austen"], last)
            self.assertEqual(shown("", "", last), ["Emma", "", ""], last)
            # No author, but a translator: said as it is, from either answer, and never on the cover.
            for pair in (("translated by J. Hall", None), (None, "translated by J. Hall")):
                self.assertEqual(shown("", "", last, *pair), ["Emma", "translated by J. Hall", ""], last)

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

    def test_a_translator_is_never_shown_as_the_author(self):
        recs, k = {}, 0
        while os.path.exists(os.path.join(HERE, "pd", "r", "%d.json" % k)):
            recs.update((r[0], r) for r in json.loads(_read("pd", "r", "%d.json" % k)))
            k += 1
        self.assertEqual(recs[43][2:], ["", "translated by J. Lesslie Hall"])      # Beowulf
        for r in recs.values():
            if len(r) > 3:
                self.assertEqual(r[2], "", r)         # an author or a credit, never both
                self.assertRegex(r[3], r"^(attributed to|translated by|with commentary by|with work by|"
                                       r"original introduction by|originally illustrated by) \S", r)
        self.assertIn("formats(rec[2] || rec[3], PRICE)", _read("assets/search.js"))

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
