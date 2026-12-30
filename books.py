"""One page per title, at /books/<slug>/, generated from catalog.json.

WHY. Every book used to live only as a card on the homepage, so Google had one
url to rank for 86 titles. A page per book gives each title its own search
entry: its own <title>, description, canonical url and Book structured data.

THE COPY IS THE CATALOGUE'S, NEVER NEW. A page shows the title's own `hook` if it
has one, else the editorial line the catalogue already wrote for it in the
bestseller or Start Here bands, verbatim. Nothing is paraphrased, summarised or
invented here. The shelf blurb rides along as context and is labelled as being
about the shelf, not the book. A title with no line of its own simply has none.

`desc` (added 2026-11-08 for the book fair review) is the book's own live Amazon
description, copied verbatim as a list of paragraphs. The only edit is the house
dash rule: an em or en dash becomes a comma. It is the copy the author already
publishes for that book, so it is the book's own words, not new ones. The first
paragraph shows; the rest folds under "Read more" so the Buy row stays high on a
phone. A title with no `desc` shows none.

HOUSE RULES ENFORCED AT BUILD TIME, because a rule nobody checks drifts:
  - no em or en dash anywhere in a page,
  - no "best seller" wording (that claim lives only in the sourced band),
  - the buy link says "available on Amazon" and names no format and no price.
A page that breaks one stops the build.

`isbn` is emitted only when a catalogue record carries one. The catalogue keys
on ASIN, and an ASIN is not an ISBN and must never be passed off as one.
"""
import datetime, html, json, os, re, shutil, unicodedata

import commerce
import listen
import make_sprout
import aplus
import book_extras
import merch
import nav
import weird_data

AMZ = commerce.AMZ_URL   # tag lives in commerce.AMZ_TAG; empty until approved
REVIEW = "https://www.amazon.com/review/create-review?asin={}"


def _post_live(slug):
    """True when posts/ holds a journal post with this slug that is not a draft.
    Lets a book page carry a link to a post written ahead of its date: the link
    appears in the same build that publishes the post (blog.py), never before."""
    from _md import front_matter
    for name in os.listdir("posts"):
        if name.endswith(".md"):
            meta, _ = front_matter(open(os.path.join("posts", name), encoding="utf-8").read())
            if meta.get("slug") == slug:
                return str(meta.get("draft", "")).lower() != "true"
    return False


# Journal posts written ahead (2026-11-29, author "create 3 month advance journals to
# be released on schedule"), one a Saturday from 2026-12-12 to 2027-02-27. Book slug
# to post slug. journal-publish.yml flips each draft live on its date; the link on the
# book page appears in that same build, never before (_post_live).
JOURNAL_AHEAD = {
    "the-king-in-yellow": "the-king-in-yellow-the-play-you-must-not-read",          # 2026-12-12
    "the-secret-of-chimneys": "the-secret-of-chimneys-a-house-full-of-guests",      # 2026-12-19
    "the-mysteries-of-udolpho": "the-mysteries-of-udolpho-for-the-quiet-week",      # 2026-12-26
    "the-murder-of-roger-ackroyd": "the-murder-of-roger-ackroyd-to-start-the-year", # 2027-01-02
    "dr-mabuse-the-gambler": "dr-mabuse-a-villain-to-start-the-year",               # 2027-01-09
    "the-extraordinary-adventures-of-arsene-lupin": "arsene-lupin-for-grey-january", # 2027-01-16
    "carcosa": "carcosa-for-the-deep-of-winter",                                    # 2027-01-23
    "the-man-who-was-thursday": "the-man-who-was-thursday-a-nightmare-for-february", # 2027-01-30
    "the-monk": "the-monk-for-the-dark-end-of-winter",                              # 2027-02-06
    "the-blue-castle": "the-blue-castle-for-valentines-weekend",                    # 2027-02-13
    "the-enchanted-april": "the-enchanted-april-a-cure-for-late-february",          # 2027-02-20
    "dancers-in-the-dark": "dancers-in-the-dark-the-end-of-winter",                 # 2027-02-27
}


def _post_title(slug):
    """The title of the journal post with this slug ("" when there is none)."""
    from _md import front_matter
    for name in os.listdir("posts"):
        if name.endswith(".md"):
            meta, _ = front_matter(open(os.path.join("posts", name), encoding="utf-8").read())
            if meta.get("slug") == slug:
                return str(meta.get("title", ""))
    return ""


def _journal_ahead_link(book_slug):
    """The book page's link to its written-ahead journal post, once that post is live."""
    post = JOURNAL_AHEAD.get(book_slug)
    if not post or not _post_live(post):
        return ""
    from _md import front_matter
    for name in os.listdir("posts"):
        if name.endswith(".md"):
            meta, _ = front_matter(open(os.path.join("posts", name), encoding="utf-8").read())
            if meta.get("slug") == post:
                return (f'<p><a href="/blog/{post}.html">'
                        f'{html.escape(str(meta.get("title", "")), quote=True)}</a></p>')
    return ""

# A printing correction shown on one book page (author approved 2026-11-04). Keyed by
# the catalog ASIN. It never mentions ratings or reviews, and it stays apart from the
# Leave a review link so the contact route is open to every reader, not only unhappy
# ones. Text source: SALES_PUSH/KIY_CORRECTIONS_NOTE_DRAFT_2026-11-04.md
CORRECTIONS = {
    "B0H7W7VY7S": (
        '<section class="correction" aria-labelledby="h-correction">'
        '<h2 id="h-correction">A correction to this edition</h2>'
        '<p>Some copies of this edition have a printing error on page 201: the lower half of '
        'the Rue Barr\u00e9e illustration came out solid black. That was our mistake, and we '
        'are sorry.</p>'
        '<p>We have corrected the illustration, along with some smaller typesetting errors, '
        'in our print and Kindle files. Here is the illustration as it was meant to look.</p>'
        '<figure><a href="/assets/corrections/king-in-yellow-rue-barree.jpg">'
        '<img src="/assets/corrections/king-in-yellow-rue-barree-700.jpg" width="350" '
        'height="560" loading="lazy" alt="The corrected Rue Barr\u00e9e illustration: a man '
        'holding flowers stands in the rain before a doorway, under a lit window."></a>'
        '<figcaption><a href="/assets/corrections/king-in-yellow-rue-barree.jpg">Open the '
        'larger version to download or print</a></figcaption></figure>'
        '<p><strong>If your copy is affected,</strong> you are welcome to view, download or '
        'print the illustration above. If you would rather return or exchange your copy, the '
        'store where you bought it can help under its own policy.</p>'
        '<h3>Tell us what you noticed</h3>'
        '<p>Spotted an error, or have an idea for a future edition? We would like to hear it. '
        'We read every message.</p>'
        '<p><a class="write" href="mailto:support@carrierpress.com?subject=The%20King%20in%20'
        'Yellow%3A%20correction%20or%20suggestion&amp;body=Which%20format%20do%20you%20have%3F'
        '%0A%0AWhat%20did%20you%20notice%2C%20and%20on%20what%20page%3F%0A%0AAnything%20you%20'
        'would%20like%20to%20see%20in%20a%20future%20edition%3F%0A">Write to us</a></p>'
        '</section>'
    ),
}

# Formats, prices, ISBNs and page counts, read from each title's live Amazon
# product page (author 2026-11-01, adopting the ChatGPT site review #2; this
# replaces the old "name no formats, never the Kindle price" rule for the site).
# Regenerate with make_formats.py; the date it was read is shown on every page.
_FMT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "formats.json")
FORMATS = json.load(open(_FMT_PATH, encoding="utf-8")) if os.path.exists(_FMT_PATH) else {"books": {}}
FORMAT_ORDER = ["Hardcover", "Paperback", "Kindle", "Audiobook"]

# Hide Kindle buy links for Who Wants To Be Greek? English Narrative Edition.
# The live Kindle file is being corrected. B07VPL3FS3 stays the catalog key
# (covers, reviews, audio). Set False to put the Kindle buy links back.
HIDE_GREEK_ENGLISH_KINDLE_BUY = True
# Hide hardcover buy links for the English hardcover B0GVB42HZ1. The live
# hardcover has the same text problem. Set False to put those links back.
HIDE_GREEK_ENGLISH_HARDCOVER_BUY = True
# Show the English paperback buy button. Hold until the corrected paperback
# is live. Set False to take the paperback button down again.
SHOW_GREEK_ENGLISH_PAPERBACK_BUY = True
GREEK_ENGLISH_KINDLE_ASIN = "B07VPL3FS3"
GREEK_ENGLISH_HARDCOVER_ASIN = "B0GVB42HZ1"
GREEK_ENGLISH_PAPERBACK_ASIN = "1080751726"
CORRECTED_EDITION_LINE = "A corrected edition is on the way."


def show_greek_paperback_buy(asin=None):
    """True when the English paperback may be offered for sale."""
    if not SHOW_GREEK_ENGLISH_PAPERBACK_BUY:
        return False
    return asin in (None, GREEK_ENGLISH_PAPERBACK_ASIN, GREEK_ENGLISH_KINDLE_ASIN, "B07ZTZ7WXQ")


def hide_kindle_buy(asin):
    """True when purchase links to this Kindle ASIN should stay off the site."""
    return bool(HIDE_GREEK_ENGLISH_KINDLE_BUY) and asin == GREEK_ENGLISH_KINDLE_ASIN


def hide_hardcover_buy(asin):
    """True when purchase links to this hardcover ASIN should stay off the site."""
    return bool(HIDE_GREEK_ENGLISH_HARDCOVER_BUY) and asin == GREEK_ENGLISH_HARDCOVER_ASIN


def format_buy_hidden(fmt):
    """True when this formats.json row must not be offered for sale."""
    if not fmt:
        return False
    if fmt.get("f") == "Kindle" and hide_kindle_buy(fmt.get("asin")):
        return True
    if fmt.get("f") == "Hardcover" and hide_hardcover_buy(fmt.get("asin")):
        return True
    return False


def amazon_listing_asin(asin):
    """ASIN a sameAs URL should open. Catalog keys stay unchanged.
    A hidden Kindle or hardcover listing is not offered. Returns None when
    this title currently has no buyable replacement edition."""
    if hide_kindle_buy(asin) or hide_hardcover_buy(asin):
        return print_edition(asin)[1]
    return asin


def _formats_html(asin, title):
    """The formats list on a book page. No prices and no paperback row (author
    2026-11-20): hardcovers sell most, so the page sends readers to the hardcover,
    and a reader who wants the paperback picks it on Amazon's own format switcher."""
    rec = FORMATS["books"].get(asin)
    if not rec or not rec.get("formats"):
        return ""
    # A book with no hardcover keeps its paperback row, or it would list no print edition.
    has_hc = any(f["f"] == "Hardcover" and f.get("asin") for f in rec["formats"])
    paperback_first = show_greek_paperback_buy(asin) and any(
        f.get("asin") == GREEK_ENGLISH_PAPERBACK_ASIN for f in rec["formats"])
    order = ["Paperback", "Hardcover", "Kindle", "Audiobook"] if paperback_first else FORMAT_ORDER
    rows = []
    for f in sorted(rec["formats"], key=lambda f: order.index(f["f"]) if f["f"] in order else 9):
        if f["f"] == "Paperback" and has_hc and not paperback_first:
            continue
        if format_buy_hidden(f):
            continue
        bits = [x for x in (f"{f['pages']} pages" if f.get("pages") else "",
                            f"ISBN {f['isbn']}" if f.get("isbn") else "") if x]
        rows.append(f'<li><a href="{AMZ.format(f["asin"])}" target="_blank" rel="noopener" '
                    f'aria-label="Buy the {e(f["f"].lower())} of {e(title)} on Amazon">{e(f["f"])}</a>'
                    f'<span>{e(" · ".join(bits))}</span></li>')
    if not rows:
        return ""
    pub = f'<p class="fmt-pub">Published {e(rec["pub"])} by Carrier Press.</p>' if rec.get("pub") else ""
    return '<div class="formats"><h2>Formats</h2><ul>' + "".join(rows) + '</ul>' + pub + '</div>'
def print_edition(asin):
    """The edition every Buy button opens: hardcover, else paperback, else the
    catalog listing. Hardcover first (author 2026-11-20: hardcovers have the most
    sales; Amazon's page lets a reader switch to the paperback). Prices are no
    longer shown anywhere on the site, so the third value is always None; it stays
    in the tuple so callers keep their shape. Returns (format, asin, None)."""
    fmts = {f["f"]: f for f in (FORMATS["books"].get(asin) or {}).get("formats", [])}
    hc = fmts.get("Hardcover") or {}
    pb = fmts.get("Paperback") or {}
    # English paperback is the main button while its hold switch is on.
    if pb.get("asin") == GREEK_ENGLISH_PAPERBACK_ASIN and show_greek_paperback_buy(pb["asin"]):
        return "Paperback", pb["asin"], None
    if hc.get("asin") and not hide_hardcover_buy(hc["asin"]):
        return "Hardcover", hc["asin"], None
    # Paperback stays off the buy buttons while a hardcover listing exists,
    # even if that hardcover buy is temporarily hidden.
    if pb.get("asin") and not hc.get("asin"):
        return "Paperback", pb["asin"], None
    if hc.get("asin") and hide_hardcover_buy(hc["asin"]):
        return None, None, None
    return None, asin, None


def buy_label(fmt):
    """The words on a Buy button: "Buy the hardcover" when it opens one."""
    return "Buy the hardcover" if fmt == "Hardcover" else "Buy on Amazon"


def kindle_asin(asin):
    """The Kindle edition ASIN from formats.json, or None when the title has none."""
    for f in (FORMATS["books"].get(asin) or {}).get("formats", []):
        if f.get("f") == "Kindle" and f.get("asin"):
            return None if hide_kindle_buy(f["asin"]) else f["asin"]
    return None


def _buy_link(asin, title, label=None):
    """The Amazon button. label: one wording for every cell of a row (the A+
    series chart), where "Buy the hardcover" next to "Buy on Amazon" reads as
    a mismatch; the screen-reader label still names the format."""
    name, a, _ = print_edition(asin)
    if not a or hide_kindle_buy(a) or hide_hardcover_buy(a):
        return ""
    fmt = "Buy the paperback" if a == GREEK_ENGLISH_PAPERBACK_ASIN else buy_label(name)
    return (f'<a class="go" href="{AMZ.format(a)}" target="_blank" rel="noopener" '
            f'aria-label="{e(fmt)}, {e(title)}, on Amazon">{e(label or fmt)}</a>')


def other_formats_html(asin, title, page="", cls="alt-buy", gifts=False):
    """The line under every hardcover button (author 2026-11-20): the ebook from
    our own direct sales, Listen now in the Cast app (the book's player), and the book's
    podcast episode and video (to their rows in the Listen section of `page`,
    the book's own URL; "" on the book page itself). Each link
    shows only where it exists: an ebook needs its commerce.EBOOKS product, or
    else its EPUB in the Access Books tier (commerce.ACCESS_EBOOKS); never a KDP
    Select or US-only title, an audiobook needs a Cast performance. No
    prices, like the rest of the site. "" when the book has neither.
    gifts=True uses the /gifts/ labels: Access is a monthly membership, and
    Cast plays the free opening until a license key opens the full performance."""
    links = []
    eb = commerce.EBOOKS.get(asin)
    direct_ok = asin not in commerce.KDP_SELECT and asin not in commerce.NEVER_DIRECT
    if eb and eb.get("url") and direct_ok:
        links.append(f'<a href="{e(eb["url"])}" target="_blank" rel="noopener" '
                     f'aria-label="Buy the ebook of {e(title)} direct from Carrier Press">Ebook, direct</a>')
    elif asin in commerce.ACCESS_EBOOKS and direct_ok:
        # No single-book product yet: the ebook comes with Carrier Press Access
        # (Books tier). The label says so, so nobody expects a one-book checkout.
        if gifts:
            links.append(f'<a href="{e(commerce.ACCESS_URL)}" target="_blank" rel="noopener" '
                         f'aria-label="Read the ebook of {e(title)} with a Carrier Press Access monthly membership">'
                         f'Ebook with Access membership</a>')
        else:
            links.append(f'<a href="{e(commerce.ACCESS_URL)}" target="_blank" rel="noopener" '
                         f'aria-label="Read the ebook of {e(title)} with Carrier Press Access, Books tier">Ebook, with Access</a>')
    c = listen.CAST.get(asin)
    if c:
        if gifts:
            links.append(f'<a href="{e(listen.cast_listen_url(c))}" '
                         f'aria-label="Hear the free opening of {e(title)} in Cast. The full performance needs a license key.">'
                         f'Hear the opening in Cast</a>')
        else:
            links.append(f'<a href="{e(listen.cast_listen_url(c))}" '
                         f'aria-label="Listen now to {e(title)} in the Cast app">Listen now in Cast</a>')
    if listen.episode(asin) or listen.member(asin):
        links.append(f'<a href="{e(page)}#ls-podcast" '
                     f'aria-label="The podcast episode on {e(title)}">Podcast</a>')
    if listen.video(asin):
        links.append(f'<a href="{e(page)}#ls-video" '
                     f'aria-label="The video on {e(title)}">Video</a>')
    if not links:
        return ""
    return f'<p class="{cls}">' + '<span aria-hidden="true"> &middot; </span>'.join(links) + '</p>'


# The stylesheet's content hash on the link: Pages lets a browser keep styles.css
# for four hours, and new markup with the old styles looks broken until then.
import hashlib as _hashlib
CSS_V = _hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles.css"), "rb")
                        .read()).hexdigest()[:10]


MARK = "<!-- GENERATED by books.py -->"
FORMAT_ONLY = {"paperback", "hardcover", "ebook", "kindle", "kindle edition"}


def e(x): return html.escape(str(x), quote=True)


def seo_overrides():
    """Per-page head overrides. Keys starting with _ are notes and an example.
    A missing file, or a missing field, keeps the generated text."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seo_overrides.json")
    if not os.path.exists(path):
        return {}
    data = json.load(open(path, encoding="utf-8"))
    return {k: v for k, v in data.items() if not str(k).startswith("_") and isinstance(v, dict)}


def warn_length(slug, title, desc):
    """Build-time notice. It does not stop the build: approved copy can sit
    a few characters over the search-result cutoff."""
    if title and len(title) > 60:
        print(f"seo warning: {slug} title is {len(title)} characters (limit 60)")
    if desc and len(desc) > 160:
        print(f"seo warning: {slug} description is {len(desc)} characters (limit 160)")


# A series with its own page. books.build writes /books/<slug>/ and links the
# book pages here. Every other series still points at its category shelf.
SERIES_PAGES = {
    "atherton-manor": "the-atherton-manor-mysteries",
}
# A reading-order page that is not a /books/ page. books.build does not write these.
SERIES_ORDER = {
    "marjorie-corey": "/series/the-marjorie-corey-files/",
}


def series_path(sec):
    """The series page when there is one, else ""."""
    ordered = SERIES_ORDER.get(sec.get("id"))
    if ordered:
        return ordered
    slug = SERIES_PAGES.get(sec.get("id"))
    return f"/books/{slug}/" if slug else ""


def shelf_url(sec):
    """Where a book page's series name points. A series with its own page
    (series_path) goes there. Every other shelf stays on its category page
    (build.py CATEGORIES); the home page shows only the first few books of a
    long shelf."""
    home = series_path(sec)
    if home:
        return home
    cat = ("classics" if sec["id"] == "classics" else "young-readers" if sec.get("kids")
           else "money" if sec.get("nonfic") else "fiction")
    return f"/{cat}/#h-{sec['id']}"


def breadcrumb_url(sec):
    """The real page a book breadcrumb names, with no #fragment."""
    return shelf_url(sec).split("#", 1)[0]


# Agatha Christie pages stay byte for byte. No translated site pages were found.
UNTOUCHED = {"the-secret-of-chimneys", "the-murder-of-roger-ackroyd"}


def title_count(D):
    """Every title record. A coming-soon title counts. A series page does not."""
    return sum(len(s["books"]) for s in D["sections"])


def on_sale_count(D):
    """Titles a reader can buy now."""
    return sum(1 for s in D["sections"] for b in s["books"] if not b.get("soon"))


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "-", s.lower().replace(",", ""))
    return s.strip("-")


def display_title(b, sec):
    """The omnibus is titled "The Complete Series" in the catalogue, which means
    nothing in a search result on its own, so it carries its series name."""
    return f'{sec["name"]}: {b["t"]}' if b.get("omnibus") else b["t"]


def records(D):
    """[(book, section, slug)] in catalogue order. Slugs must be unique."""
    out, seen = [], {}
    for sec in D["sections"]:
        for b in sec["books"]:
            slug = slugify(display_title(b, sec))
            if slug in seen:
                raise SystemExit(f'books.py: slug {slug!r} is shared by {seen[slug]} and {b["a"]}')
            seen[slug] = b["a"]
            out.append((b, sec, slug))
    return out


def url_for(D):
    """{asin: "/books/<slug>/"}, for the homepage tiles."""
    return {b["a"]: f"/books/{slug}/" for b, _, slug in records(D)}


def _own_line(D, asin):
    """The catalogue's own words for this one title, or None."""
    B = D.get("bestseller") or {}
    if B.get("enabled") and B.get("lead") == asin and B.get("blurb"):
        return B["blurb"]
    for band in ((D.get("featured") or {}).get("books", []), B.get("connected") or []):
        for f in band:
            if f.get("a") == asin and f.get("why"):
                return f["why"]
    return None


# The book in 3D and on the table (assets/xr/book3d.js). A module, so it runs
# after the page has rendered; it draws its buttons only where WebGL exists and
# loads three.js only when one is pressed. Not on a square cover: that is an
# audiobook, and there is no book to turn.
BOOK3D = '<script type="module" src="/assets/xr/book3d.js"></script>'


def print_pages(asin):
    """The print edition's page count from formats.json (paperback first), or None."""
    fmts = (FORMATS["books"].get(asin) or {}).get("formats", [])
    for want in ("Paperback", "Hardcover"):
        for f in fmts:
            if f.get("f") == want and f.get("pages"):
                return int(f["pages"])
    return None


# The real spine and back, cut from the print wraps by make_book_panels.py:
# {asin: {"trim": [w, h], "spine": inches}}. Titles not in it get a drawn spine.
_PANELS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "covers", "panels.json")
PANELS = json.load(open(_PANELS_PATH, encoding="utf-8")) if os.path.exists(_PANELS_PATH) else {}


def b3_attrs(mode, asin, title):
    """The data-b3 slot attributes book3d.js reads. With panels from the print
    wrap: the real trim, spine width, spine and back. Otherwise the page count,
    where known, makes the drawn spine the real thickness."""
    a = f'data-b3="{mode}" data-title="{e(title)}" data-cover="/assets/covers/{asin}.jpg"'
    p = PANELS.get(asin)
    if p:
        return (a + f' data-trim="{p["trim"][0]}x{p["trim"][1]}" data-spine-in="{p["spine"]}"'
                f' data-spine="/assets/covers/spine/{asin}.jpg" data-back="/assets/covers/back/{asin}.jpg"')
    pages = print_pages(asin)
    return a + (f' data-pages="{pages}"' if pages else "")


CSS = """<style>
.bk{padding:40px 0 72px}
.bk .crumb{font-family:var(--sans);font-size:14px;margin:0 0 26px}
.bk .crumb a{color:var(--ink-soft);text-decoration:none;border-bottom:1px solid var(--line)}
.bk .crumb a:hover{color:var(--ink);border-bottom-color:var(--gold)}
.bk-in{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:44px;align-items:start}
.bk-cover img{width:100%;height:auto;border-radius:3px;box-shadow:var(--shadow-lift)}
.bk h1{font-family:var(--serif);font-size:clamp(1.9rem,4vw,2.7rem);line-height:1.15;margin:4px 0 8px;color:var(--ink)}
.bk .by{font-style:italic;color:var(--muted);margin:0 0 6px}
.bk .ser{font-family:var(--sans);font-size:14px;color:var(--ink-soft);margin:0 0 18px}
.bk .ser a{color:inherit}
.bk .fmt{font-family:var(--sans);font-size:14px;color:var(--muted);margin:0 0 14px}
.bk .blurb{font-size:1.08rem;line-height:1.7;color:var(--ink);max-width:62ch;margin:0 0 18px}
.bk .about-bk{max-width:62ch;margin:0 0 20px}
.bk .about-bk p{font-size:1.02rem;line-height:1.68;color:var(--ink);margin:0 0 12px}
.bk .about-bk summary{font-family:var(--sans);font-size:14px;font-weight:600;color:var(--ink-soft);cursor:pointer;
  padding:6px 0;text-decoration:underline;text-decoration-color:var(--gold);text-underline-offset:3px}
.bk .about-bk details[open] summary{margin-bottom:10px}
.bk .rating{font-family:var(--sans);font-size:14px;color:var(--ink-soft)}
.bk .rating .stars{color:var(--gold);margin-right:4px}
.bk .quote{border-left:3px solid var(--gold);margin:18px 0;padding:4px 0 4px 18px;color:var(--ink-soft)}
.bk .quote footer{font-family:var(--sans);font-size:13px;color:var(--muted)}
.bk .adds{border-left:3px solid var(--gold);padding:4px 0 4px 18px;margin:8px 0 18px;max-width:62ch}
.bk .adds h2{font-family:var(--sans);font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-soft);margin:0 0 8px}
.bk .adds ul{margin:0;padding-left:18px;line-height:1.6}
.bk .formats{margin:20px 0 6px;max-width:62ch}
.bk .formats h2{font-family:var(--sans);font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-soft);margin:0 0 8px}
.bk .formats ul{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.bk .formats li{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:baseline;padding:9px 0;border-bottom:1px solid var(--line);font-family:var(--sans);font-size:15px}
.bk .formats li a{font-weight:600;color:var(--ink);min-width:6.5em}
.bk .formats li span{color:var(--ink-soft)}
.bk .fmt-pub,.bk .fmt-asof{font-family:var(--sans);font-size:13px;color:var(--ink-soft);margin:8px 0 0}
.bk .avail{font-family:var(--sans);font-size:15px;color:var(--ink-soft);margin:22px 0 10px}
.bk .acts{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:0}
.bk .acts a{font-family:var(--sans);font-size:15px;font-weight:600;text-decoration:none}
.bk .acts .go{background:var(--gold);color:#151a33;padding:11px 20px;border-radius:6px}
.bk .acts .go:hover{background:var(--gold-bright)}
.bk .acts .rev{color:var(--ink-soft);border-bottom:1px solid var(--line)}
.bk .acts .rev:hover{color:var(--ink)}
.bk .correction{margin:36px 0 0;padding:26px 0 0;border-top:1px solid var(--line);max-width:72ch}
.bk .correction h2{margin:0 0 12px}
.bk .correction h3{font-family:var(--sans);font-size:16px;margin:26px 0 8px}
.bk .correction p{margin:0 0 12px;line-height:1.6}
.bk .correction figure{margin:16px 0 18px}
.bk .correction img{display:block;width:100%;max-width:350px;height:auto;border:1px solid var(--line)}
.bk .correction figcaption{font-family:var(--sans);font-size:14px;margin-top:8px}
.bk .correction .write{display:inline-block;font-family:var(--sans);font-size:15px;font-weight:600;text-decoration:none;background:var(--gold);color:#151a33;padding:11px 20px;border-radius:6px}
.bk .correction .write:hover{background:var(--gold-bright)}
.bk .shelf-note{background:var(--paper-2);border:1px solid var(--line);border-left:3px solid var(--gold);border-radius:4px;padding:16px 20px;margin:40px 0 0;max-width:72ch}
.bk .shelf-note h2{font-family:var(--sans);font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:0 0 6px}
.bk .shelf-note p{margin:0 0 8px;color:var(--ink-soft);line-height:1.6}
.bk .shelf-note p:last-child{margin:0}
.bk .more h2{font-family:var(--serif);font-size:1.4rem;margin:56px 0 16px;color:var(--ink)}
.bk .more ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:18px}
.bk .more a{text-decoration:none;color:var(--ink);font-size:.86rem;line-height:1.3;display:block}
.bk .more img{width:100%;aspect-ratio:313/500;object-fit:cover;border-radius:2px;box-shadow:var(--shadow);margin-bottom:8px}
.bk .more img.sq{aspect-ratio:1}
.bk .more a:hover span{text-decoration:underline;text-decoration-color:var(--gold)}
.bk-fig{min-width:0}
.bk-in{grid-template-rows:auto 1fr;row-gap:0}.bk-txt{grid-column:2;grid-row:1/span 2}.bk-3d{grid-column:1;grid-row:2;align-self:start}
.bk-3d:empty{display:none}
@media(max-width:700px){.bk-in{grid-template-columns:minmax(0,1fr);gap:26px}.bk-cover{max-width:240px}.bk-txt,.bk-3d{grid-column:auto;grid-row:auto}}
</style>"""


_NOTE_WORDS = ("note", "headnote", "glossary", "annotat", "footnote")


def _annotated(b):
    # Only from the `adds` list, which is filled from what was seen in the
    # edition's final interior. No adds entry naming notes, no label.
    return any(w in str(a).lower() for a in (b.get("adds") or []) for w in _NOTE_WORDS)


def _description(b, sec, author, line):
    # Google shows roughly the first 155 characters of this as the search
    # snippet, and the <title> already names the book and author. So the
    # title's own selling line goes FIRST and the who/where boilerplate after
    # it (focus on the work, not the publisher). Before 2026-11-20 the order
    # was reversed and the snippet was all boilerplate, the hook cut off.
    if sec["kind"] == "series" and b.get("n"):
        who = f'Book {b["n"]} of {sec["name"]} by {author}.'
    else:
        who = f'{display_title(b, sec)} by {author}.'
    tail = f'{who} {sec["shelf"]} from Carrier Press, available on Amazon.'
    # The line is used only whole. Cutting a catalogue sentence short would be
    # rewording it; Google truncates the boilerplate tail by itself.
    if line and len(line) <= 320:
        return f'{line} {tail}'
    return tail


def _weird_next(D, asin):
    """The "Read next in weird fiction" block on a hub title's own page: four
    titles from weird_data.NEXT, then the hub link. Same markup as "More from"
    so it needs no new CSS and no page outside the hub titles changes a byte."""
    ids = weird_data.NEXT.get(asin)
    if not ids:
        return []
    by = {b["a"]: (b, sec, slug) for b, sec, slug in records(D)}
    out = ['<section class="more" aria-labelledby="h-weird">',
           f'<h2 id="h-weird">{e(weird_data.NEXT_HEADING)}</h2>', '<ul>']
    for a in ids:
        sb, ssec, sslug = by[a]
        out.append(f'<li><a href="/books/{sslug}/"><img src="/assets/covers/{a}.jpg" alt="" '
                   f'loading="lazy" decoding="async" width="110" height="176">'
                   f'<span>{e(display_title(sb, ssec))}</span></a></li>')
    out += ['</ul>',
            f'<p style="margin:18px 0 0;font-family:var(--sans);font-size:15px">'
            f'<a href="/{weird_data.SLUG}/">{e(weird_data.HUB_LINK_TEXT)}</a></p>',
            '</section>']
    return out


def _page(D, S, b, sec, slug, siblings):
    dom = S["domain"]
    asin = b["a"]
    title = display_title(b, sec)
    author = b.get("by") or S["author"]
    canon = f"https://{dom}/books/{slug}/"
    line = b.get("hook") or _own_line(D, asin)
    about = [p for p in (b.get("desc") or []) if str(p).strip()]
    desc = _description(b, sec, author, line or (about[0] if about else None))
    sq = bool(b.get("square"))
    w, h = (500, 500) if sq else (313, 500)
    img = f"https://{dom}/assets/covers/{asin}.jpg"
    # The link preview: the wide card make_book_og.py drew for this title when
    # there is one, else the cover as a small thumbnail. The structured data
    # keeps the cover either way: there a Book's image is its cover.
    # Two spellings of the same file on purpose. os.path.join gives the OS path
    # that os.path.exists needs; on Windows that is "assets\og\books\x.jpg", and
    # interpolating it into a URL produced
    # "https://carrierpress.com/assets\og\books\x.jpg" on all 93 book pages
    # (found 2026-11-23, after a build on the Windows machine). A URL is always
    # forward slashes, so it is built as one and never from the OS path.
    card_rel = "assets/og/books/%s.jpg" % slug
    card = os.path.join("assets", "og", "books", f"{slug}.jpg")
    if os.path.exists(card):
        og_img, og_w, og_h, tw = f"https://{dom}/{card_rel}", 1200, 630, "summary_large_image"
    else:
        og_img, og_w, og_h, tw = img, w, h, "summary"

    ld = {
        "@context": "https://schema.org",
        "@type": "Audiobook" if b.get("narrator") else "Book",
        "name": title,
        "author": {"@type": "Person", "name": author},
        "publisher": {"@type": "Organization", "name": "Carrier Press", "url": f"https://{dom}/"},
        "inLanguage": "en",
        "url": canon,
        "image": img,
        "description": desc,
    }
    # A "soon" title has no Amazon listing yet, so no sameAs, no buy and no review link.
    listing = amazon_listing_asin(asin)
    if not b.get("soon") and listing:
        ld["sameAs"] = AMZ.format(listing)
    if b.get("isbn"):
        ld["isbn"] = b["isbn"]
    # One workExample per print edition, so a crawler sees the real ISBNs.
    # No Offer: prices are a dated snapshot, not a live offer we control.
    eds = [f for f in (FORMATS["books"].get(asin) or {}).get("formats", [])
           if f.get("isbn") and not format_buy_hidden(f)]
    if eds:
        ld["workExample"] = [dict({"@type": "Book", "bookFormat": f"https://schema.org/{'Hardcover' if f['f'] == 'Hardcover' else 'Paperback'}",
                                   "isbn": f["isbn"].replace("-", "")},
                                  **({"numberOfPages": f["pages"]} if f.get("pages") else {})) for f in eds]
        ld.setdefault("isbn", eds[0]["isbn"].replace("-", ""))
    if b.get("narrator"):
        ld["readBy"] = {"@type": "Person", "name": b["narrator"]}
    if sec["kind"] == "series":
        part = {"@type": "BookSeries", "name": sec["name"]}
        home = SERIES_ORDER.get(sec.get("id"))
        if home:
            part["url"] = f"https://{dom}{home}"
        ld["isPartOf"] = part
        if b.get("n"):
            ld["position"] = b["n"]
        if home and b.get("n"):
            pub = (FORMATS["books"].get(asin) or {}).get("pub")
            try:
                ld["datePublished"] = datetime.datetime.strptime(pub, "%B %d, %Y").date().isoformat()
            except (TypeError, ValueError):
                pass
    crumbs = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Carrier Press", "item": f"https://{dom}/"},
            {"@type": "ListItem", "position": 2, "name": sec["name"], "item": f"https://{dom}{breadcrumb_url(sec)}"},
            {"@type": "ListItem", "position": 3, "name": title, "item": canon},
        ],
    }

    body = [f'<p class="crumb"><a href="{e(breadcrumb_url(sec))}">&larr; Back to {e(sec["name"])}</a></p>',
            '<div class="bk-in">',
            f'<div class="bk-fig"{"" if sq else " " + b3_attrs("inline", asin, title)}><div class="bk-cover"><img src="/assets/covers/{asin}.jpg" width="{w}" height="{h}" '
            f'alt="Cover of {e(title)}"></div></div>', '<div class="bk-txt">',
            f'<p class="eyebrow">{e(sec["shelf"])}</p>',
            f'<h1>{e(title)}</h1>',
            f'<p class="by">{e(author)}</p>']
    if sec["kind"] == "series" and b.get("n"):
        body.append(f'<p class="ser">Book {b["n"]} of <a href="{e(shelf_url(sec))}">{e(sec["name"])}</a></p>')
    elif b.get("omnibus"):
        body.append(f'<p class="ser">Every book of <a href="{e(shelf_url(sec))}">{e(sec["name"])}</a> in one volume</p>')
    if sec.get("id") in SERIES_ORDER:
        body.append('<p class="ser"><a href="%s">Series and reading order</a></p>' % e(SERIES_ORDER[sec["id"]]))
    if sec.get("id") in SERIES_ORDER and not b.get("omnibus") and b.get("n"):
        ordered = sorted((x for x in sec["books"] if x.get("n")), key=lambda x: x["n"])
        here = next(i for i, x in enumerate(ordered) if x["a"] == asin)
        bits = []
        if here:
            prev = ordered[here - 1]
            bits.append(f'<a href="/books/{slugify(display_title(prev, sec))}/">Previous: {e(prev["t"])}</a>')
        if here + 1 < len(ordered):
            nxt = ordered[here + 1]
            bits.append(f'<a href="/books/{slugify(display_title(nxt, sec))}/">Next in the series: {e(nxt["t"])}</a>')
        if bits:
            body.append('<p class="ser">' + " &middot; ".join(bits) + "</p>")
    if not b.get("by"):
        body.append('<p class="ser"><a href="/author/">About the author</a></p>')
    note = (b.get("note") or "").strip()
    if note and note.lower() not in FORMAT_ONLY:
        body.append(f'<p class="fmt">{e(note)}</p>')
    if sec.get("ages") and "ages" not in note.lower():
        body.append(f'<p class="fmt">Ages {e(sec["ages"])}</p>')
    if line:
        body.append(f'<p class="blurb">{e(line)}</p>')
    if about:
        body.append('<div class="about-bk">' + f'<p>{e(about[0])}</p>')
        if about[1:]:
            body.append('<details><summary>Read more</summary>'
                        + "".join(f'<p>{e(x)}</p>' for x in about[1:]) + '</details>')
        body.append('</div>')
    r = b.get("rating") or {}
    if r.get("stars") and r.get("count"):
        body.append(f'<p class="rating"><span class="stars" aria-hidden="true">&#9733;</span>'
                    f'{e(r["stars"])} on {e(r["count"])} Amazon ratings</p>')
    q = b.get("quote") or {}
    if q.get("approved") and q.get("text") and q.get("by"):
        body.append(f'<blockquote class="quote"><p>&ldquo;{e(q["text"])}&rdquo;</p>'
                    f'<footer>{e(q["by"])}, advance reader. The reviewer received a free copy.'
                    f'</footer></blockquote>')
    # What a restored classic adds to the free public domain text (ChatGPT site
    # review 2026-10-31, #4). `adds` is filled per title in catalog.json ONLY from
    # what was seen in that edition's final interior; no entry, no section.
    adds = [a for a in (b.get("adds") or []) if str(a).strip()]
    if adds:
        # The Reader's Guide as its own page, when guides_src/ has it (make_guides.py).
        guide = (f'<p><a href="/guides/{slug}/">Read the discussion questions</a></p>'
                 if os.path.exists(os.path.join("guides_src", slug + ".md")) else "")
        # The King in Yellow answer pages (make_kiy_pages.py, 2026-11-27).
        guide += {"the-king-in-yellow": '<p><a href="/weird-fiction/the-king-in-yellow/">The King in Yellow, '
                                        'explained: the play, the reading order, the Yellow Sign</a></p>',
                  "carcosa": '<p><a href="/weird-fiction/the-king-in-yellow/carcosa/">Carcosa, Hastur and Hali: '
                             'where the names come from</a></p>',
                  # The Christmas journal post (2026-11-12), linked from both M. R. James volumes (2026-11-28).
                  "ghost-stories-of-an-antiquary": '<p><a href="/blog/m-r-james-ghost-stories-for-christmas.html">'
                                                   'M. R. James and the ghost story at Christmas</a></p>',
                  "more-ghost-stories-of-an-antiquary": '<p><a href="/blog/m-r-james-ghost-stories-for-christmas.html">'
                                                        'M. R. James and the ghost story at Christmas</a></p>',
                  # The winter Blackwood journal post (2026-11-28), paired with the James post.
                  "the-willows": '<p><a href="/blog/the-willows-for-the-longest-nights.html">'
                                 'The Willows, a summer story for the longest nights</a></p>',
                  # The Boxing Day Father Brown post (written 2026-11-29 for 2026-12-05); shows once it is live.
                  "father-brown": ('<p><a href="/blog/the-flying-stars-a-christmas-crime.html">'
                                   'The Flying Stars, a Christmas crime for Boxing Day</a></p>'
                                   if _post_live("the-flying-stars-a-christmas-crime") else "")}.get(slug, "")
        guide += _journal_ahead_link(slug)
        body.append('<div class="adds"><h2>What this edition adds</h2><ul>'
                    + "".join(f'<li>{e(a)}</li>' for a in adds) + '</ul>' + guide + '</div>')
    fmts = _formats_html(asin, title)
    buy = "" if b.get("soon") else _buy_link(asin, title)
    if b.get("soon"):
        body += ['<p class="avail">Coming soon from Carrier Press.</p>', '</div>',
                 '' if sq else '<div class="bk-3d"></div>', '</div>']
    else:
        if fmts:
            lead = fmts
        elif buy:
            lead = '<p class="avail">Available on Amazon.</p>'
        elif asin == GREEK_ENGLISH_KINDLE_ASIN:
            lead = f'<p class="avail">{e(CORRECTED_EDITION_LINE)}</p>'
        else:
            lead = ""
        body += [lead,
             '<p class="acts">'
             + buy +
             f'<a class="rev" href="{REVIEW.format(asin)}" target="_blank" rel="noopener" '
             f'aria-label="Leave a review of {e(title)} on Amazon">Leave a review</a>'
             '</p>' + other_formats_html(asin, title), '</div>',
             # The 3D controls come after Buy in reading order; CSS sets them under the cover.
             '' if sq else '<div class="bk-3d"></div>', '</div>']
    body += listen.book_block(asin, title)
    # "From this book": its posters, cards and tees on the Quick Store (merch.py, 2026-11-27).
    strip = merch.book_strip(slug)
    if strip:
        body.append(strip)
    if asin in CORRECTIONS:
        body.append(CORRECTIONS[asin])
    # "What readers say" and a feature panel, for the titles book_extras.json
    # names (author 2026-12-09). Under Listen, above the publisher's pictures.
    body += book_extras.block(slug, _post_live, _post_title)
    # "From the publisher": the title's Amazon A+ pictures, headlines and, for a
    # series, the reading-order chart (aplus.py; author approved 2026-12-05).
    body += aplus.block(slug, {sl: (display_title(rb, rs), rb["a"]) for rb, rs, sl in records(D)}, _buy_link)
    if (sec.get("blurb") or "").strip():
        body += ['<aside class="shelf-note">', f'<h2>About the shelf: {e(sec["name"])}</h2>',
                 f'<p>{e(sec["blurb"])}</p>',
                 f'<p><a href="{e(shelf_url(sec))}">See the whole shelf</a></p>', '</aside>']
    body += _weird_next(D, asin)
    if siblings:
        body += ['<section class="more" aria-labelledby="h-more">',
                 f'<h2 id="h-more">More from {e(sec["name"])}</h2>', '<ul>']
        for sb, ssec, sslug in siblings:
            sqc = 'class="sq" ' if sb.get("square") else ""
            body.append(f'<li><a href="/books/{sslug}/"><img src="/assets/covers/{sb["a"]}.jpg" '
                        f'{sqc}alt="" loading="lazy" '
                        f'decoding="async" width="110" height="176"><span>{e(display_title(sb, ssec))}'
                        f'</span></a></li>')
        body += ['</ul>', '</section>']

    # THE EMAIL ASK (author 2026-11-24, "Yes, move it"). These 93 pages take
    # most of what search sends the site, and until today not one of them
    # asked for an address. The nav has carried "Free Sample" to /free/ all
    # along, but a nav link is not an ask. This is the Sprout block, which is
    # the one list that fits every shelf: the reader magnet pitches The King in
    # Yellow by name and would read as a mistake on a cozy mystery, and the
    # waitlist asks about an unreleased app. One block per page; see
    # make_sprout.signup_html.
    body.append(make_sprout.signup_html())

    # Google cuts titles near 60-65 characters. Drop the brand, then the
    # author, before letting the book's own name be cut.
    # A restored classic whose edition really adds notes, headnotes or a
    # glossary says "Annotated Edition": it is what sets this page apart from
    # the free text in results for "<title> <author>" searches, where the
    # classics sat at positions 45-60 (Search Console, 28 days to 2026-11-18).
    # The edition label outranks the brand; neither outranks the author.
    ed = ", Annotated Edition" if _annotated(b) else ""
    page_title = next(c for c in (
        f"{title} by {author}{ed} | Carrier Press",
        f"{title} by {author}{ed}",
        f"{title} by {author} | Carrier Press",
        f"{title} by {author}",
        title,
    ) if len(c) <= 65 or c == title)
    # Head overrides. The on-page blurb is not replaced.
    ov = seo_overrides().get(slug) or {}
    meta_desc = (ov.get("meta_description") or "").strip() or desc
    og_title = (ov.get("og_title") or "").strip() or f"{title} by {author}"
    og_desc = (ov.get("og_description") or "").strip() or meta_desc
    if (ov.get("seo_title") or "").strip():
        page_title = ov["seo_title"].strip()
    if (ov.get("og_image") or "").strip():
        og_img = ov["og_image"].strip()
        if og_img.startswith("/"):
            og_img = f"https://{dom}{og_img}"
    warn_length(slug, page_title, meta_desc)
    if og_title != page_title:
        warn_length(slug + " og:title", og_title, "")
    if og_desc != meta_desc:
        warn_length(slug + " og:description", "", og_desc)
    return f"""<!doctype html>
<html lang="en">
<head>
{MARK}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(page_title)}</title>
<meta name="description" content="{e(meta_desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="book">
<meta property="og:site_name" content="Carrier Press">
<meta property="og:title" content="{e(og_title)}">
<meta property="og:description" content="{e(og_desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="{og_w}">
<meta property="og:image:height" content="{og_h}">
<meta name="twitter:card" content="{tw}">
<meta name="twitter:title" content="{e(og_title)}">
<meta name="twitter:description" content="{e(og_desc)}">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/styles.css?v={CSS_V}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<script type="application/ld+json">{json.dumps(crumbs)}</script>
{CSS}
<style>{listen.CSS}</style>{aplus.CSS if slug in aplus.PAGES else ''}{book_extras.CSS if slug in book_extras.PAGES else ''}
{'' if sq else BOOK3D}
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
{nav.block().lstrip(chr(10))}
      <a class="nav-cta" href="/free/">Free Sample</a>
    </nav>
  </div>
</header>
<main id="main" class="bk">
<div class="wrap">
{chr(10).join(body)}
</div>
</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="colophon">
      <span>Carrier Press LLC is an independent publisher in Diamondhead, Mississippi.</span>
      <span><a href="/">All {title_count(D)} titles</a></span>
    </div>
  </div>
</footer>
</body>
</html>
"""


BANNED = [("—", "em dash"), ("–", "en dash"), ("&mdash;", "em dash"),
          ("&ndash;", "en dash"), ("best sell", "best seller claim"),
          ("bestsell", "best seller claim"), ("best-sell", "best seller claim")]


def _guard(path, s):
    low = s.lower()
    for needle, what in BANNED:
        if needle in low:
            raise SystemExit(f"books.py: {path} contains an {what} ({needle!r}). House rule.")


def _titled_sentence(text, title):
    """The sentence in `text` that names `title`, copied whole. "" if none."""
    for part in re.split(r"(?<=\.)\s+", text or ""):
        if title in part:
            return part.strip()
    return ""


# Phrases the series page must not use. Book 1 opens with the three Atherton
# siblings; the other four join later. The shelf blurb in catalog.json is the
# cast line. The A+ JSON stays word for word with the KDP field file, and its
# site_body still has the second phrase.
SERIES_CAST_BANNED = ("seven siblings", "the same seven children all the way through")


def _series_page(D, S, sec, slug):
    """One series home: the three books in order, and the reading-order chart.
    The cast line is the shelf blurb. Each book's short line is the sentence of
    the A+ site_body that already names that title. The A+ JSON itself is not edited."""
    dom = S["domain"]
    author = S["author"]
    name = sec["name"]
    canon = f"https://{dom}/books/{slug}/"
    blurb = (sec.get("blurb") or "").strip()
    for banned in SERIES_CAST_BANNED:
        if banned in blurb.lower():
            raise SystemExit(f"books.py: series page cast line contains {banned!r}")
    data = None
    for b in sec["books"]:
        bslug = slugify(display_title(b, sec))
        if bslug in aplus.PAGES:
            data = aplus.PAGES[bslug]
            break
    if data is None or not data.get("columns"):
        raise SystemExit(f"books.py: {sec['id']} has a series page but no reading-order chart")
    pages = {sl: (display_title(rb, rs), rb["a"]) for rb, rs, sl in records(D)}
    books = sorted(sec["books"], key=lambda b: b.get("n") or 0)
    cards, items = [], []
    for i, b in enumerate(books, start=1):
        title = display_title(b, sec)
        bslug = slugify(title)
        sentence = _titled_sentence(data.get("site_body") or "", title)
        if not sentence:
            raise SystemExit(f"books.py: series page has no existing sentence for {title}")
        for banned in SERIES_CAST_BANNED:
            if banned in sentence.lower():
                raise SystemExit(f"books.py: series page line for {title} contains {banned!r}")
        asin = b["a"]
        fmt, buy_a, _ = print_edition(asin)
        label = buy_label(fmt)
        page = f"/books/{bslug}/"
        note = (b.get("note") or "").strip()
        cards.append(
            '<article class="book">'
            f'<a class="cover" href="{page}"><img src="/assets/covers/{asin}.jpg" loading="lazy" '
            f'decoding="async" width="313" height="500" alt="Cover of {e(title)}"></a>'
            '<div class="meta">'
            + (f'<span class="num">Book {b["n"]}</span>' if b.get("n") else "")
            + f'<h3><a href="{page}">{e(title)}</a></h3>'
            + (f'<p class="fmt">{e(note)}</p>' if note else "")
            + f'<p class="hook">{e(sentence)}</p>'
            + f'<p class="actions"><a class="buy" href="{AMZ.format(buy_a)}" target="_blank" rel="noopener" '
            f'aria-label="{e(label)}, {e(title)}, on Amazon">{e(label)}</a>'
            f'<a class="rev" href="{REVIEW.format(asin)}" target="_blank" rel="noopener" '
            f'aria-label="Leave a review of {e(title)} on Amazon">Leave a review</a></p>'
            + other_formats_html(asin, title, page)
            + '</div></article>'
        )
        items.append({"@type": "ListItem", "position": b.get("n") or i, "name": title,
                      "url": f"https://{dom}{page}"})
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": name,
          "itemListOrder": "https://schema.org/ItemListOrderAscending",
          "numberOfItems": len(items), "itemListElement": items}
    crumbs = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Carrier Press", "item": f"https://{dom}/"},
            {"@type": "ListItem", "position": 2, "name": "Books for Young Readers",
             "item": f"https://{dom}/young-readers/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": canon},
        ],
    }
    # The share image is the first cover. The A+ banner is an AI picture and
    # is not shown on this page, so it is not the preview either.
    cover = books[0]["a"]
    og_img = f"https://{dom}/assets/covers/{cover}.jpg"
    body = [
        '<p class="crumb"><a href="/young-readers/">&larr; Back to Books for Young Readers</a></p>',
        f'<p class="eyebrow">{e(sec.get("shelf") or "")}</p>',
        f'<h1>{e(name)}</h1>',
        f'<p class="by">{e(author)}</p>',
        f'<p class="blurb">{e(blurb)}</p>' if blurb else "",
        f'<h2 class="ap-bh">{e(data["hl_headline"])}</h2>',
        f'<p class="ap-sub">{e(data["hl_sub"])}</p>',
        '<div class="shelf">' + "".join(cards) + '</div>',
    ]
    body += aplus.chart_rows(data, pages, _buy_link)
    body.append(make_sprout.signup_html())
    desc = blurb or name
    return f"""<!doctype html>
<html lang="en">
<head>
{MARK}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(name)} | Carrier Press</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Carrier Press">
<meta property="og:title" content="{e(name)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="313">
<meta property="og:image:height" content="500">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{e(name)}">
<meta name="twitter:description" content="{e(desc)}">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/styles.css?v={CSS_V}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<script type="application/ld+json">{json.dumps(crumbs)}</script>
{CSS}
{aplus.CSS}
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
{nav.block().lstrip(chr(10))}
      <a class="nav-cta" href="/free/">Free Sample</a>
    </nav>
  </div>
</header>
<main id="main" class="bk">
<div class="wrap">
{chr(10).join(x for x in body if x)}
</div>
</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="colophon">
      <span>Carrier Press LLC is an independent publisher in Diamondhead, Mississippi.</span>
      <span><a href="/">All {title_count(D)} titles</a></span>
    </div>
  </div>
</footer>
</body>
</html>
"""


def build(D, S, root="books"):
    """Write every book page; remove pages for titles no longer in the catalogue.
    Returns the list of url paths written, for the sitemap."""
    recs = records(D)
    book_extras.check({slug for _, _, slug in recs})
    missing = sorted(set(aplus.PAGES) - {slug for _, _, slug in recs})
    if missing:
        raise SystemExit(f"aplus: no book page for {missing}")
    if aplus.check():
        print("aplus: site copy matches its KDP source")
    os.makedirs(root, exist_ok=True)
    by_id = {sec["id"]: sec for sec in D["sections"]}
    series = []
    for sid, sslug in SERIES_PAGES.items():
        if sid not in by_id:
            raise SystemExit(f"books.py: series page {sslug} names unknown section {sid}")
        if sslug in {slug for _, _, slug in recs}:
            raise SystemExit(f"books.py: series page {sslug} collides with a book slug")
        series.append((by_id[sid], sslug))
    keep = {slug for _, _, slug in recs} | {sslug for _, sslug in series}
    for d in os.listdir(root):
        p = os.path.join(root, d, "index.html")
        # Only a directory this module made is removed, never anything hand-placed.
        if d not in keep and os.path.isfile(p) and MARK in open(p, encoding="utf-8").read():
            shutil.rmtree(os.path.join(root, d))
    by_sec = {}
    for r in recs:
        by_sec.setdefault(r[1]["id"], []).append(r)
    paths = []
    for b, sec, slug in recs:
        path = os.path.join(root, slug, "index.html")
        if slug in UNTOUCHED and os.path.isfile(path):
            paths.append(f"/{root}/{slug}/")
            continue
        shelf = by_sec[sec["id"]]
        i = next(k for k, r in enumerate(shelf) if r[0]["a"] == b["a"])
        # The titles that follow this one on its shelf, wrapping, at most twelve:
        # every page links onward, and no page links to all thirty classics.
        siblings = [shelf[(i + k) % len(shelf)] for k in range(1, min(len(shelf), 13))]
        s = _page(D, S, b, sec, slug, siblings)
        _guard(path, s)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(s)
        nav.patch(path)
        paths.append(f"/{root}/{slug}/")
    for sec, sslug in series:
        s = _series_page(D, S, sec, sslug)
        path = os.path.join(root, sslug, "index.html")
        _guard(path, s)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(s)
        nav.patch(path)
        paths.append(f"/{root}/{sslug}/")
    return paths
