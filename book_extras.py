"""Two optional blocks on a book page: "What readers say" and a feature panel.

Data lives in book_extras.json, keyed by the book page's slug. A title with no
entry gets nothing, and its page does not change. books.py calls block().

WHAT READERS SAY (author 2026-12-09: "put the top reviews on the website").
Short excerpts of customer reviews, each with the reviewer's name exactly as
the store shows it, the date, and the words "Amazon customer review". The
rules the data must obey, checked by check() on every build:
  - Only excerpts the author picked. The picks and where they were read are
    recorded in the entry's `picked` and `read` fields.
  - Words only. No stars beside a quote, and never "5 star": a rating is
    reported once, as the store's own average, by the rating line above.
  - No review that came from a free copy sits here without saying so, so none
    is listed at all. Nothing here asks for a review.
  - An excerpt is cut with "..." where words were left out. It is never
    reworded.

THE PANEL. A short feature about the book and its subject (for Who Wants To Be
Greek?, the Epiphany celebration the story is built around). `paras` are plain
paragraphs; `quote` is one line from the book with who says it; `journal` is
the slug of a journal post, linked only once that post is live, so a post
written ahead never gets a dead link (books._post_live).
"""
import datetime, html, json, os, re

DATA = "book_extras.json"
MAX_EXCERPT = 240          # characters; a review is quoted, not reprinted


# A star count ("5 stars", "five-star") or a free copy never appears in a quote.
_NOT_IN_A_QUOTE = re.compile(r"\b(\d|one|two|three|four|five)[ -]?stars?\b|free (copy|book)|in exchange", re.I)


def e(x):
    return html.escape(str(x), quote=True)


def _load():
    if not os.path.exists(DATA):
        return {}
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


PAGES = _load()


def check(slugs):
    """Stop the build on data that breaks the rules above. `slugs` is every book
    page slug, so an entry for a page that does not exist cannot hide."""
    for slug, x in PAGES.items():
        if slug not in slugs:
            raise SystemExit(f"book_extras: no book page for {slug}")
        rv = x.get("reviews")
        if rv:
            for need in ("source", "asin", "picked", "read", "items"):
                if not rv.get(need):
                    raise SystemExit(f"book_extras: {slug} reviews are missing '{need}'")
            for it in rv["items"]:
                for need in ("by", "date", "text"):
                    if not str(it.get(need, "")).strip():
                        raise SystemExit(f"book_extras: {slug} has a review with no '{need}'")
                datetime.date.fromisoformat(it["date"])
                if len(it["text"]) > MAX_EXCERPT:
                    raise SystemExit(f"book_extras: {slug} review by {it['by']} is longer than "
                                     f"{MAX_EXCERPT} characters; quote less")
                m = _NOT_IN_A_QUOTE.search(it["text"])
                if m:
                    raise SystemExit(f"book_extras: {slug} review by {it['by']} says {m.group(0)!r}")
        pn = x.get("panel")
        if pn:
            if not pn.get("title") or not pn.get("paras"):
                raise SystemExit(f"book_extras: {slug} panel needs a title and paras")
            q = pn.get("quote")
            if q and not (q.get("text") and q.get("by")):
                raise SystemExit(f"book_extras: {slug} panel quote needs text and by")
    return len(PAGES)


def _when(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def block(slug, post_live, post_title):
    """The blocks for one book page, as a list of HTML chunks ([] for most).
    post_live(slug) -> bool and post_title(slug) -> str come from books.py."""
    x = PAGES.get(slug)
    if not x:
        return []
    out = []
    rv = x.get("reviews")
    if rv:
        out += ['<section class="readers" aria-labelledby="h-readers">',
                '<h2 id="h-readers">What readers say</h2>', '<div class="rd-grid">']
        for it in rv["items"]:
            out.append(f'<blockquote class="quote"><p>&ldquo;{e(it["text"])}&rdquo;</p>'
                       f'<footer>{e(it["by"])}, {e(rv["source"])}, {e(_when(it["date"]))}</footer>'
                       f'</blockquote>')
        out += ['</div>',
                f'<p class="rd-more"><a href="https://www.amazon.com/product-reviews/{e(rv["asin"])}" '
                f'target="_blank" rel="noopener">Read every review on Amazon</a></p>',
                '</section>']
    pn = x.get("panel")
    if pn:
        out += ['<aside class="shelf-note feast" aria-labelledby="h-feast">',
                f'<h2 id="h-feast">{e(pn["title"])}</h2>']
        out += [f'<p>{e(p)}</p>' for p in pn["paras"]]
        q = pn.get("quote")
        if q:
            out.append(f'<blockquote class="quote"><p>&ldquo;{e(q["text"])}&rdquo;</p>'
                       f'<footer>{e(q["by"])}</footer></blockquote>')
        post = pn.get("journal")
        if post and post_live(post):
            out.append(f'<p><a href="/blog/{e(post)}.html">{e(post_title(post))}</a></p>')
        out.append('</aside>')
    return out


CSS = """<style>
.bk .readers{margin:36px 0 0;padding:26px 0 0;border-top:1px solid var(--line);max-width:980px}
.bk .readers>h2{font-family:var(--serif);font-size:1.4rem;font-weight:400;margin:0 0 18px;color:var(--ink)}
.bk .rd-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 36px}
.bk .readers .quote{margin:0 0 16px}
.bk .readers .quote p{margin:0 0 6px;font-size:1.04rem;line-height:1.6;color:var(--ink)}
.bk .rd-more{font-family:var(--sans);font-size:14px;margin:6px 0 0}
.bk .feast .quote{margin:10px 0 12px}
.bk .feast .quote p{margin:0 0 4px;color:var(--ink)}
@media(max-width:700px){.bk .rd-grid{grid-template-columns:minmax(0,1fr)}}
</style>"""
