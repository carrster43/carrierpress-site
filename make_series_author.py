#!/usr/bin/env python3
"""The Marjorie Corey Files reading-order page and the author page.

    python3 make_series_author.py

Called from build.py before the sitemap. No new buy links. The BookBub
address is the one already on the home page.
"""
import datetime, html, json, pathlib

import books
import copy_rules
import nav

DOMAIN = "carrierpress.com"
SERIES_PATH = "/series/the-marjorie-corey-files/"
AUTHOR_PATH = "/author/"
GOODREADS = "https://www.goodreads.com/author/show/71232009.Jeffrey_L_Carrier"

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://{domain}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Carrier Press">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://{domain}{path}">
<meta property="og:image" content="https://{domain}/assets/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{og_title}">
<meta name="twitter:description" content="{desc}">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="stylesheet" href="/styles.css">
<script type="application/ld+json">{ld}</script>
<style>
.sa h1{{font-size:clamp(1.8rem,6vw,2.6rem);font-weight:400;letter-spacing:-.02em;margin:0 0 12px}}
.sa .lede,.sa p,.sa li{{line-height:1.65;max-width:68ch}}
.sa h2{{font-size:clamp(1.3rem,4vw,1.6rem);font-weight:400;margin:32px 0 10px}}
.sa ol{{padding-left:1.3em}} .sa li{{margin:0 0 12px}}
.sa .who{{display:flex;gap:22px;align-items:flex-start}}
.sa .who img{{width:160px;height:auto;border-radius:4px}}
@media(max-width:700px){{.sa .who{{display:block}} .sa .who img{{margin-bottom:14px}}}}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-in">
    <a class="brand" href="/">
      <img class="mark-dark" src="/assets/logo-mark-small.png" alt="" width="34" height="24">
      <img class="mark-light" src="/assets/logo-mark-light-small.png" alt="" width="34" height="24">
      <span>Carrier Press</span>
    </a>
    <nav class="nav" aria-label="Main">
      <a href="/fiction/">Fiction</a>
      <a class="nav-cta" href="/#free">Free Sample</a>
    </nav>
  </div>
</header>
<main id="main">
"""

FOOT = """</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="colophon">
      <span>&copy; {year} Jeffrey L. Carrier. All rights reserved.</span>
      <span><a href="/">Carrier Press LLC</a>, Diamondhead, Mississippi.</span>
    </div>
  </div>
</footer>
</body>
</html>
"""


def e(x):
    return html.escape(str(x), quote=True)


def _write(path, s):
    for bad in ("—", "–", "&mdash;", "&ndash;"):
        if bad in s:
            raise SystemExit("make_series_author: a dash reached %s" % path)
    if copy_rules.names_source(s):
        raise SystemExit("make_series_author: the public domain source is named in %s" % path)
    json.loads(s.split('<script type="application/ld+json">', 1)[1].split("</script>", 1)[0])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(s, encoding="utf-8")
    nav.patch(path)


def _page(path, title, desc, og_title, ld, body):
    year = datetime.date.today().year
    s = (HEAD.format(title=e(title), desc=e(desc), domain=DOMAIN, path=path,
                     og_title=e(og_title), ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"))
         + body + FOOT.format(year=year))
    _write(pathlib.Path(path.strip("/")) / "index.html", s)


def _series(D):
    sec = next(s for s in D["sections"] if s["id"] == "marjorie-corey")
    books_ = sorted((b for b in sec["books"] if b.get("n")), key=lambda b: b["n"])
    if [b["t"] for b in books_] != [
            "The Second Shooter", "The Recipe Notebooks", "The Sea Captain's Portrait",
            "The Prattler Files", "The Morning Table"]:
        raise SystemExit("make_series_author: Marjorie Corey reading order does not match the catalogue")
    items = []
    lis = []
    blurbs = [
        "Book 1. A JFK assassination thread and a secret the island kept for sixty years. Start here.",
        "Book 2. A dead lawyer in the dunes, a patent worth four hundred million dollars, and a stack of handwritten recipe notebooks that were never really about food.",
        "Book 3. An old painting in a coffee shop hallway, a four-hundred-thousand-dollar authentication, a lawyer dead on the ferry, and a land deed that reaches back to the Civil War.",
        "Book 4. Sixteen issues of the island newspaper are missing from the archive. Not lost. Removed. The book asks what an Outer Banks town deletes from its own record, and why.",
        "Book 5, the final book. The cedar box had a false bottom. Beneath it: a stack of letters and the last answer to the question the whole series has been asking. New readers can begin here, though the full resolution lands hardest for those who have followed all five.",
    ]
    for b, blurb in zip(books_, blurbs):
        slug = books.slugify(books.display_title(b, sec))
        url = "https://%s/books/%s/" % (DOMAIN, slug)
        items.append({"@type": "ListItem", "position": b["n"], "url": url, "name": b["t"]})
        lis.append("<li><a href=\"/books/%s/\"><strong>%s</strong></a> %s</li>" % (slug, e(b["t"]), e(blurb)))
    omnibus = next(b for b in sec["books"] if b.get("omnibus"))
    omnibus_slug = books.slugify(books.display_title(omnibus, sec))
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "ItemList", "name": "The Marjorie Corey Files: reading order",
             "url": "https://%s%s" % (DOMAIN, SERIES_PATH),
             "numberOfItems": 5,
             "itemListOrder": "https://schema.org/ItemListOrderAscending",
             "itemListElement": items},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://%s/" % DOMAIN},
                {"@type": "ListItem", "position": 2, "name": "The Marjorie Corey Files",
                 "item": "https://%s%s" % (DOMAIN, SERIES_PATH)}]},
        ],
    }
    title = "The Marjorie Corey Files: Series and Reading Order"
    desc = ("The Marjorie Corey Files in order: all five Patchogu Island cozy mysteries by Jeffrey L. Carrier, "
            "with what each book is about and where to start.")
    body = """<section class="wrap sa" style="padding-top:44px;padding-bottom:64px">
<p class="sec-head" style="margin:0 0 10px"><span class="kicker">Series</span></p>
<h1>The Marjorie Corey Files: series and reading order</h1>
<p class="lede">All five Patchogu Island mysteries by Jeffrey L. Carrier, in the order to read them.</p>
<p>On a six-mile barrier island in North Carolina's Outer Banks, the Ginger Mae Coffee Shop opens at seven-fifteen every morning, the way it has for forty years. When the woman the island called Grandma Knapp dies, she leaves the shop to Victoria, Olivia and Solei, three friends in their late twenties who only meant to make coffee. What she also leaves them, scattered through cedar boxes, fireproof safes and a back-hallway portrait no one ever looked at twice, is a trail.</p>
<p>Book by book, a single quiet death pulls a thread that runs far past the island. Each case stands on its own. Together they answer one question the series asks from its first page: who was she, really?</p>
<p>The series is an upmarket cozy mystery. It is warmly atmospheric and quietly literary, and it is built around three women who together make one complete investigator. For readers of Richard Osman, Ann Cleeves and Jacqueline Winspear.</p>
<h2>The reading order</h2>
<ol>
%s
</ol>
<h2>All five in one volume</h2>
<p><a href="/books/%s/">The Marjorie Corey Files: The Complete Series</a> gathers all five mysteries in one volume.</p>
<h2>Where to start</h2>
<p>Start with <a href="/books/the-second-shooter/">The Second Shooter</a> and read in order. Each book stands alone and opens one more drawer in the life of the woman who left the shop behind, but the series builds toward the answer in <a href="/books/the-morning-table/">The Morning Table</a>.</p>
<p><a href="/fiction/">Fiction</a> &middot; <a href="/author/">Jeffrey L. Carrier</a></p>
</section>
""" % ("\n".join(lis), omnibus_slug)
    _page(SERIES_PATH, title, desc, title, ld, body)


def _author(D):
    S = D["site"]
    ld = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": S["author"],
        "url": "https://%s%s" % (DOMAIN, AUTHOR_PATH),
        "image": "https://%s/assets/portrait.jpg" % DOMAIN,
        "sameAs": [S["amazon_author"], S["bookbub_profile"], GOODREADS],
    }
    title = "Jeffrey L. Carrier, Author | Carrier Press"
    desc = ("Jeffrey L. Carrier writes literary suspense, cozy mystery and historical crime, "
            "books for young readers, and edits the Carrier Press classics line.")
    body = """<section class="wrap sa" style="padding-top:44px;padding-bottom:64px">
<p class="sec-head" style="margin:0 0 10px"><span class="kicker">The author</span></p>
<div class="who">
<img src="/assets/portrait.jpg" width="210" height="207" alt="Jeffrey L. Carrier">
<div>
<h1>Jeffrey L. Carrier</h1>
<p>Jeffrey L. Carrier writes fiction about the things families leave unsaid: inheritance, memory, and the quiet cost of a choice that looked simple from the outside.</p>
<p>His novels run from literary suspense (The Sponge Cache and the Greek diaspora Things Left Open series) to small town cozy mystery (The Marjorie Corey Files) to the literary Keystone Cycle. Whatever the shelf, the pull is the same: a documented record, a family secret, and someone who decides to keep reading when it would be easier to stop.</p>
<p>The American Firsts are his historical crime novels, built from the documented record.</p>
<p>For readers ages 8 to 12 he writes The Atherton Manor Mysteries, the Gadget Sandbox Chronicles and The Glitch Blocks.</p>
<p>He also edits the Carrier Press classics line, restoring and annotating work from the decades before horror and detective fiction found their names.</p>
<p>Before he wrote fiction he served in the U.S. Navy and the U.S. Air Force. He founded Carrier Press, and lives on the Mississippi Gulf Coast with his two sons.</p>
</div>
</div>
<h2>His books</h2>
<ul>
<li><a href="/series/the-marjorie-corey-files/">The Marjorie Corey Files</a> (upmarket cozy mystery): series and reading order</li>
<li><a href="/fiction/#h-things-left-open">Things Left Open</a> (literary suspense)</li>
<li><a href="/fiction/#h-keystone-cycle">The Keystone Cycle</a> (literary fiction)</li>
<li><a href="/fiction/#h-american-firsts">The American Firsts</a> (historical crime)</li>
<li><a href="/young-readers/">Books for young readers</a>: The Atherton Manor Mysteries, the Gadget Sandbox Chronicles, The Glitch Blocks</li>
<li>The classics line he edits: <a href="/classics/">Restored and annotated classics</a></li>
</ul>
<p><a href="/catalog/">Browse every book</a> &middot; <a href="/fiction/">Fiction</a></p>
<h2>Follow</h2>
<p><a href="%s">Follow on BookBub</a></p>
</section>
""" % e(S["bookbub_profile"])
    _page(AUTHOR_PATH, title, desc, "Jeffrey L. Carrier, Author", ld, body)


def build():
    D = json.loads(pathlib.Path("catalog.json").read_text(encoding="utf-8"))
    _series(D)
    _author(D)
    return [SERIES_PATH, AUTHOR_PATH]


if __name__ == "__main__":
    print("wrote", ", ".join(build()))
