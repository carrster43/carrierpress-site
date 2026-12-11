#!/usr/bin/env python3
"""
/progress/ and /support/, generated.

    python3 make_progress.py

/progress/  every book, app and project with its state, what the work earns,
            how it is funded and how it is growing. Data: progress_data.json
            (public: this repo is served, so it carries no IDs or sources).
            The money figures are in FIGURES below, each with its date.
/support/   membership, one time support, Ethereum, early access.
            Rails: support_data.py. An empty url is no button.
/links/     the link-in-bio page for Instagram and TikTok: one column of buttons,
            no nav. An empty url is no button, same rule as /support/.
/reviews/   the grassroots review campaign: why, how, and a Write a review
            link for every book in catalog.json. Support sits on its own,
            never tied to a review (Amazon forbids any reward for one).

House rules that bind this page: no em or en dashes, never "best seller",
never "donate", never present an illustration as a forecast, never ask for a
particular star rating and never connect support or any reward to a review.
"""
import html, json, pathlib

import nav
import support_data as SD
import commerce
import apps_data
import books
import folds

e = html.escape
ROOT = pathlib.Path(__file__).parent
D = json.loads((ROOT / "progress_data.json").read_text(encoding="utf-8"))
AS_OF = "November 21, 2026"
# The app pipeline (progress_data.json "apps") was last checked on this date.
# Each figure in FIGURES carries its own date too.
APPS_AS_OF = "October 5, 2026"
# Apps a visitor can buy on the web today: published Gumroad product in commerce.WEB.
WEB_SELLING = [a["name"] for a in apps_data.LISTED
               if commerce.for_app(a.get("slug", "")).get("buy")]

# Documented figures, each with its date. Update by hand from the dashboards.
FIGURES = dict(
    kdp_sep_units=26, kdp_sep_print=22, kdp_sep_royalty=124.33, kdp_sep_date="September 1 to 28, 2026",
    ingram_30d_units=33, ingram_date="30 days to September 22, 2026",
    kdp_payout=21.42, kdp_payout_note="paid September 29 for July sales",
    titles_aug=78, print_units_jul=13,
    streams=3846, streams_date="12 months to July 27, 2026",
)

# Just shipped on /progress/ (copy pass 2026-11-21). One row per thing a reader
# can use, dated by the commit that put it live; a link target that is a
# catalog.json title resolves to its book page. Add each month's rows on top.
SHIPPED = [
    ("November 2026", "Spellbright",
     "A word game for children aged 4 to 12, free in your browser, set to each child's age, "
     "with a membership that turns the promos off.",
     [("See Spellbright", "/apps/spellbright/")]),
    ("November 2026", "Crosscheck",
     "See where a medical bill and your insurer's Explanation of Benefits disagree, free in "
     "your browser, with the letters for each case a key away.",
     [("See Crosscheck", "/apps/crosscheck/")]),
    ("November 2026", "Cast, in natural voices",
     "Every book on the shelf performed with a voice for each character, now in natural "
     "voices made right in your browser. Every opening plays before you buy.",
     [("Hear an opening", "/cast/app/")]),
    ("November 2026", "Sprout, every Friday",
     "A weekly magazine: new books, new apps, and what is on the bench.",
     [("Read Sprout", "/sprout/")]),
    ("November 2026", "Two restored classics",
     "The Call of Cthulhu and Other Mythos Tales, by H. P. Lovecraft, and Can Such Things "
     "Be?, by Ambrose Bierce.",
     [("The Call of Cthulhu", "The Call of Cthulhu and Other Mythos Tales"),
      ("Can Such Things Be?", "Can Such Things Be?")]),
    ("November 2026", "PillProof",
     "A medication log for the person you look after, in your browser.",
     [("See PillProof", "/apps/pillproof/")]),
    ("November 2026", "Your next book in two questions",
     "The reader picker matches you to three books.",
     [("Find your next book", "/pick/")]),
    ("November 2026", "Publish With Us",
     "Writers can now ask about publishing a book with Carrier Press.",
     [("Tell us about your book", "/publish/")]),
]

STATUS_ORDER = [
    ("in App Review", "With Apple for review", "Submitted and waiting for Apple's decision."),
    ("TestFlight", "In beta", "Running on test phones, final checks before submission."),
    ("built", "Built", "The app works; store listing and launch work remain."),
    ("in development", "In development", "Core features are being built."),
    ("planned", "Planned", "Specified on paper, not yet started."),
]
STAGE = {"planned": "Planned", "drafting": "Drafting", "revising": "Revising",
         "production": "In production", "awaiting proof": "Awaiting proof",
         "submitted": "Submitted to stores"}


def money(x):
    return "${:,.2f}".format(x) if x < 100 else "${:,.0f}".format(x)


# ---------------------------------------------------------------- chrome ----
CSS = """
.pg{padding:48px 0 72px}
.pg h1{font-family:var(--serif);font-size:clamp(2rem,4vw,2.8rem);margin:0 0 12px;color:var(--ink)}
.pg h2{font-family:var(--serif);font-size:1.6rem;margin:56px 0 8px;color:var(--ink)}
.pg h3{font-family:var(--sans);font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:30px 0 10px}
.pg p{line-height:1.65;max-width:70ch;color:var(--ink-soft);margin:0 0 14px}
.pg .lede{font-size:1.12rem;color:var(--ink)}
.asof{font-family:var(--sans);font-size:13px;color:var(--muted)}
.jump{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 0;font-family:var(--sans);font-size:14px}
.jump a{border:1px solid var(--line);border-radius:999px;padding:6px 14px;color:var(--ink);text-decoration:none;background:var(--card)}
.jump a:hover{border-color:var(--gold)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:30px 0 0}
.stat{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:16px 18px}
.stat b{display:block;font-family:var(--serif);font-size:2rem;color:var(--ink);line-height:1.1}
.stat span{font-family:var(--sans);font-size:13px;color:var(--muted)}
.rows{list-style:none;padding:0;margin:0;border-top:1px solid var(--line)}
.rows li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 16px;padding:14px 2px;border-bottom:1px solid var(--line)}
.rows .t{font-weight:600;color:var(--ink)}
.rows .d{grid-column:1/-1;font-size:.95rem;color:var(--ink-soft);line-height:1.5}
.rows .m{grid-column:1/-1;font-family:var(--sans);font-size:12.5px;color:var(--muted)}
.chip{font-family:var(--sans);font-size:12px;white-space:nowrap;border:1px solid var(--line);border-radius:999px;padding:2px 10px;color:var(--ink-soft);align-self:start}
.chip.go{border-color:var(--gold);color:var(--ink)}
table.n{border-collapse:collapse;width:100%;margin:8px 0 6px;font-size:.96rem}
table.n th,table.n td{text-align:left;padding:10px 8px;border-bottom:1px solid var(--line);vertical-align:top;color:var(--ink-soft)}
table.n th{font-family:var(--sans);font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);font-weight:600}
table.n td.r,table.n th.r{text-align:right;white-space:nowrap}
.tw{overflow-x:auto}
.note{background:var(--paper-2);border:1px solid var(--line);border-left:3px solid var(--gold);border-radius:4px;padding:16px 20px;margin:18px 0}
.note p{margin:0 0 8px}.note p:last-child{margin:0}
details{border-bottom:1px solid var(--line);padding:10px 0}
summary{cursor:pointer;font-weight:600;color:var(--ink)}
details ul{columns:2 260px;padding-left:18px;margin:12px 0 4px;color:var(--ink-soft);line-height:1.6}
.tiers{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin:20px 0 0}
.tier{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:22px;display:flex;flex-direction:column}
.tier h3{margin:0 0 6px;color:var(--ink);font-size:.85rem}
.tier .pr{font-family:var(--serif);font-size:2rem;color:var(--ink)}
.tier .pr small{font-size:1rem;color:var(--muted)}
.tier ul{padding-left:18px;margin:14px 0 18px;line-height:1.55;color:var(--ink-soft);flex:1}
.btns{display:flex;flex-wrap:wrap;gap:10px}
.btn{display:inline-block;font-family:var(--sans);font-size:14px;font-weight:600;padding:10px 16px;border-radius:6px;text-decoration:none;border:1px solid var(--gold);color:var(--ink);background:transparent;cursor:pointer}
.btn.p{background:var(--gold);color:#151a33}
.btn:hover{background:var(--gold-bright);color:#151a33}
.soon{font-family:var(--sans);font-size:13px;color:var(--muted)}
.eth code{display:block;word-break:break-all;background:var(--paper-2);border:1px solid var(--line);border-radius:4px;padding:10px 12px;margin:10px 0;font-size:.92rem;color:var(--ink)}
@media (max-width:560px){.rows li{grid-template-columns:minmax(0,1fr)}.chip{justify-self:start;white-space:normal}}
.rows li>*{min-width:0}.chip{max-width:22em;white-space:normal}
.books{list-style:none;padding:0;margin:0;border-top:1px solid var(--line)}
.books li{display:grid;grid-template-columns:48px minmax(0,1fr);gap:4px 14px;padding:12px 2px;border-bottom:1px solid var(--line);align-items:center}
.books img{width:48px;height:auto;border-radius:2px;grid-row:span 2;box-shadow:0 1px 3px rgba(0,0,0,.25)}
.books .t{font-weight:600;color:var(--ink);line-height:1.3}
.books .t small{display:block;font-weight:400;font-family:var(--sans);font-size:12.5px;color:var(--muted)}
.books .btns{gap:8px}.books .btn{font-size:13px;padding:7px 12px}
.steps{counter-reset:s;list-style:none;padding:0;margin:18px 0 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.steps li{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:16px 18px 16px 52px;position:relative;color:var(--ink-soft);line-height:1.5}
.steps li:before{counter-increment:s;content:counter(s);position:absolute;left:16px;top:14px;font-family:var(--serif);font-size:1.6rem;color:var(--gold)}
.steps b{color:var(--ink)}
#q{width:100%;max-width:420px;font:inherit;font-family:var(--sans);font-size:15px;padding:10px 12px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);margin:6px 0 14px}
.shelf-h{font-family:var(--sans);font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:26px 0 6px}
"""


# Only /progress/ uses these (copy pass 2026-11-21), so they ride on that page
# alone and /support/, /reviews/ and /links/ stay byte for byte.
PROGRESS_CSS = """.sell{list-style:none;padding:0;margin:18px 0 8px;display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:16px}
.sell a{display:block;text-decoration:none;color:var(--ink);font-size:.92rem;line-height:1.35}
.sell img{width:100%;height:auto;border-radius:3px;box-shadow:0 2px 8px rgba(0,0,0,.25);display:block;margin:0 0 8px}
.sell a:hover span{color:var(--gold)}
.rows .m a{color:var(--ink-soft)}
"""


def page(path, title, desc, body, css="", ld=None, robots=""):
    # Google shows about 65 characters of a title: a long one drops the press
    # name, as the book pages do. ld is one optional JSON-LD dict for the head.
    # robots is empty on the hub pages. Per-book review pages pass noindex.
    full = f"{title} | Carrier Press"
    if len(full) > 65:
        full = title
    robots_tag = (f'<meta name="robots" content="{e(robots)}">\n' if robots else "")
    ld_tag = ('\n<script type="application/ld+json">'
              + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>") if ld else ""
    head = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
{robots_tag}<link rel="canonical" href="https://carrierpress.com/{path}/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Carrier Press">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="https://carrierpress.com/{path}/">
<meta property="og:image" content="https://carrierpress.com/assets/og-image.png">
<meta name="twitter:card" content="summary_large_image">{ld_tag}
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="stylesheet" href="/styles.css">
<style>{CSS}{css}</style>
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
      <a href="/classics/">Classics</a>
      <a href="/blog/">Journal</a>
      <a href="/labs/">Labs</a>
      <a class="nav-cta" href="/#free">Free Sample</a>
    </nav>
  </div>
</header>

<main id="main" class="pg">
<div class="wrap">
{body}
</div>
</main>

<footer class="site-foot">
  <div class="wrap">
    <div class="colophon">
      <span>&copy; 2026 Jeffrey L. Carrier. All rights reserved.</span>
      <span><a href="/">Carrier Press LLC</a>, Diamondhead, Mississippi.</span>
    </div>
  </div>
</footer>
</body>
</html>
"""
    out = ROOT / path / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(head, encoding="utf-8")
    nav.patch(out)
    return out


def rows(items):
    return '<ul class="rows">\n' + "\n".join(items) + "\n</ul>"


def row(t, chip, d="", m="", go=False):
    return (f'<li><span class="t">{t}</span><span class="chip{" go" if go else ""}">{e(chip)}</span>'
            + (f'<span class="d">{e(d)}</span>' if d else "")
            + (f'<span class="m">{e(m)}</span>' if m else "") + "</li>")


def app_price(a):
    """Today's web price when the app sells on the web; otherwise the planned App
    Store price, labelled as planned. The October snapshot showed old prices as
    if current, below what the apps page charges (ChatGPT site review 2, #2)."""
    live = commerce.for_app(a.get("slug", "")).get("buy_price")
    if live:
        return "On the web now: " + live
    return ("Planned: " + a["price"]) if a["price"] else "Price not set"


# -------------------------------------------------------------- progress ----
def progress():
    """/progress/ as momentum (copy pass 2026-11-21, author "Yes"): what just
    shipped, what readers are picking up, the shelf, the apps, what is coming,
    then funding and the Support button, last, as before. The October app
    pipeline, the income tables and the earnings illustrations are no longer
    shown; FIGURES still feeds the growth rows."""
    F = FIGURES
    pub, wip, proj = D["published"], D["in_progress"], D["projects"]
    # The headline count comes from catalog.json, the same file the home page
    # counts, so the two pages can never disagree.
    cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    books_live = books.on_sale_count(cat)
    url = {a: u for a, u in books.url_for(cat).items() if (ROOT / u.strip("/") / "index.html").exists()}
    by_title = {bk["t"]: bk for s in cat["sections"] for bk in s["books"]}
    n_cast = len(json.loads((ROOT / "audio_data.json").read_text(encoding="utf-8"))["titles"])
    music = [p for p in proj if p["kind"] == "music" and p["name"] != "Velouryx"]
    web_apps = [a for a in apps_data.LISTED if commerce.for_app(a.get("slug", "")).get("buy")]
    soon_apps = [a for a in apps_data.LISTED
                 if a.get("slug") and a["slug"] != "permitpath"
                 and a["status"] in ("soon", "build", "design")
                 and not commerce.for_app(a["slug"]).get("web")
                 and (ROOT / "apps" / a["slug"] / "index.html").exists()]

    def book_link(title):
        bk = by_title.get(title)
        u = url.get(bk["a"]) if bk else None
        return f'<a href="{e(u)}">{e(title)}</a>' if u else e(title)

    b = [f"""<h1>Progress</h1>
<p class="asof">Updated {AS_OF}.</p>
<p class="lede">New books, new apps and new ways to hear them. Here is what just shipped,
what readers are picking up this month, and what is coming next.</p>
<nav class="jump" aria-label="On this page">
<a href="#shipped">Just shipped</a><a href="#selling">Selling now</a><a href="#books">Books</a><a href="#apps">Apps</a>
<a href="#coming">Coming next</a><a href="#funding">Funding</a><a href="/support/">Support the press</a>
</nav>
<div class="stats">
<div class="stat"><b>{books_live}</b><span>books in print and ebook</span></div>
<div class="stat"><b>{len(web_apps)}</b><span>apps ready in your browser</span></div>
<div class="stat"><b>{n_cast}</b><span>books performed in Cast</span></div>
<div class="stat"><b>{len(music)}</b><span>music artists, 4 albums out</span></div>
</div>"""]

    # Just shipped. Each item is dated by the commit that put it live.
    b.append('<h2 id="shipped">Just shipped</h2>')
    items = []
    for month, title, line, links in SHIPPED:
        ls = []
        for label, target in links:
            href = url.get(by_title[target]["a"]) if target in by_title else target
            if href:
                ls.append(f'<a href="{e(href)}">{e(label)}</a>')
        items.append(f'<li><span class="t">{e(title)}</span><span class="chip go">{e(month)}</span>'
                     f'<span class="d">{e(line)}</span>'
                     + (f'<span class="m">{" · ".join(ls)}</span>' if ls else "") + "</li>")
    b.append(rows(items))

    # Selling now: the same measured list that deals the home page hero.
    S = cat.get("selling_now") or {}
    picks = [it["a"] for it in S.get("items", []) if it["a"] in url
             and (ROOT / "assets" / "covers" / f'{it["a"]}.jpg').exists()][:6]
    if S.get("enabled") and picks:
        title_of = {bk["a"]: bk["t"] for s in cat["sections"] for bk in s["books"]}
        b.append(f'<h2 id="selling">{e(S.get("label", "Selling now this month"))}</h2>')
        b.append("<p>What readers are picking up right now.</p>")
        b.append('<ul class="sell">' + "".join(
            f'<li><a href="{e(url[a])}"><img src="/assets/covers/{e(a)}.jpg" alt="" width="120" '
            f'height="180" loading="lazy"><span>{e(title_of[a])}</span></a></li>' for a in picks) + "</ul>")
        if S.get("window"):
            b.append(f'<p class="asof">From sales, {e(S["window"])}.</p>')

    # Books
    b.append('<h2 id="books">Books</h2>')
    b.append(f"<p>{books_live} titles are on sale now, in paperback and Kindle and, for most, hardcover. "
             "Each title counts once, however many formats it comes in.</p>")
    # Same shelves and same test as build.py CATEGORIES, so these lists add up to
    # the headline number. Comics are counted apart.
    def shelf(sec):
        return ("Young readers" if sec.get("kids") else "Money and income" if sec.get("nonfic")
                else "Restored classics" if sec["id"] == "classics" else "Fiction")
    groups = {}
    for sec in cat["sections"]:
        groups.setdefault(shelf(sec), []).extend(bk for bk in sec["books"] if not bk.get("soon"))
    comics = sorted(p["title"] for p in pub if p["line"] == "comics")
    for label in ("Fiction", "Young readers", "Money and income", "Restored classics"):
        bks = sorted(groups.get(label, []), key=lambda bk: bk["t"])
        if bks:
            b.append(f"<details><summary>{e(label)} ({len(bks)})</summary><ul>"
                     + "".join(f'<li><a href="{e(url[bk["a"]])}">{e(bk["t"])}</a></li>' if bk["a"] in url
                               else f"<li>{e(bk['t'])}</li>" for bk in bks) + "</ul></details>")
    if comics:
        b.append(f"<details><summary>Comics (not in the count above) ({len(comics)})</summary><ul>"
                 + "".join(f"<li>{e(t)}</li>" for t in comics) + "</ul></details>")
    b.append('<p style="margin-top:14px">Not sure where to start? <a href="/pick/">Find your next book in '
             'two questions</a>, or <a href="/catalog/">browse every book with covers</a>.</p>')

    # Apps
    b.append('<h2 id="apps">Apps</h2>')
    b.append(f"<p>Small apps from Carrier Labs, each built to do one job well. {len(web_apps)} are ready "
             "in your browser today, each with a sample first: "
             + ", ".join(f'<a href="/apps/{e(a["slug"])}/">{e(a["name"])}</a>' for a in web_apps)
             + '.</p><p><a href="/apps/">See every app, with prices</a></p>')

    # Coming next: in production or further, said once, with no stage notes.
    b.append('<h2 id="coming">Coming next</h2>')
    coming = [w for w in wip if not w.get("hide") and w["stage"] != "planned"]
    if coming:
        b.append("<h3>Books</h3>")
        b.append(rows(row(book_link(w["title"]), "Coming", "", w.get("series", "")) for w in coming))
    if soon_apps:
        b.append("<h3>Apps</h3>")
        b.append("<p>On the way, each with a waiting list: "
                 + ", ".join(f'<a href="/apps/{e(a["slug"])}/#waitlist">{e(a["name"])}</a>' for a in soon_apps)
                 + ".</p>")
        b.append('<p>Permit Path is not on that list. It has '
                 '<a href="/apps/whoserves/">moved into Who Serves</a>.</p>')

    # Also from the studio. Velouryx goes last: its line carries the credit for
    # how the music is made (AI note last, author 2026-11-14).
    shown_proj = [p for p in proj if not p.get("hide")]
    shown_proj.sort(key=lambda p: p["name"] == "Velouryx")
    b.append('<h2 id="projects">Also from the studio</h2>')
    b.append(rows(row(e(p["name"]), p["status"].capitalize(), p["note"], p["kind"].capitalize(),
                      go=p["status"] == "live") for p in shown_proj))

    # Growth
    b.append('<h2 id="growth">How far it has come</h2>')
    b.append(rows([
        row("Catalogue", f"{F['titles_aug']} to {books_live} titles",
            "Books on sale when this site opened on August 29, against today."),
        row("Print sales pace", f"~{F['print_units_jul']} to ~{F['kdp_sep_print'] + F['ingram_30d_units']} a month",
            f"About {F['print_units_jul']} print copies a month in July. In September, {F['kdp_sep_print']} print copies on Amazon (plus {F['kdp_sep_units'] - F['kdp_sep_print']} ebooks) and {F['ingram_30d_units']} through bookstore distribution.",
            go=True),
        row("Hardcovers", "First sales in September",
            "The first five hardcover sales came in September, all The King in Yellow."),
        row("Apps", f"{len(web_apps)} in your browser",
            f"{len(web_apps)} apps sell in your browser today.", go=True),
        row("Music", "4 albums",
            "Two artists on the Velouryx label, each with two albums out, the latest in September."),
    ]))

    # The return visit, then funding, then the Support button, last, as before.
    b.append('<div class="note"><p><strong>Follow along.</strong> <a href="/sprout/">Sprout</a> comes every '
             'Friday with the new books, the new apps and what is on the bench.</p></div>')
    b.append('<h2 id="funding">Funding</h2>')
    # 2026-11-22: Spellbright is a free game with an ad slot (author), so "no ads in
    # any app" became "no ads in any paid app". 2026-11-25: the slot is now a promo
    # for our own books and apps, and all three free apps are named. The paragraph
    # must NOT say the promos pay for anything (no verified purchase on any app) and
    # must NOT yet claim no outside advertising anywhere: the three shipped bundles
    # still load Google's script until the app repos are rebuilt.
    # 2026-11-30 (HomeRule R17 H14): Who Serves shows no promo and ships no AdSense
    # id, so it is named apart: ads have not started there.
    b.append("""<p>Every book and app here is paid for by the people who use them. No investors,
no grants and no publisher advances: just people who buy the work and, now and then, choose to support it.
Two apps are free to use and carry a promo for Carrier Press books and apps: Spellbright, the word game for
children, between games, and Conception Zodiac below a result. Turning the promos off is the
only thing sold in them. Who Serves is free to use too; ads have not started there, and a key bought now
keeps them off from the day they do.</p>
<h3>What support pays for</h3>
<ul class="rows">
<li><span class="t">Getting apps into the App Store</span><span class="d">Apple's developer membership and the build service that turns code into an app.</span></li>
<li><span class="t">Getting books onto shelves</span><span class="d">ISBNs, printed proofs, and bookstore distribution fees for every format.</span></li>
<li><span class="t">Getting books read</span><span class="d">Advance reader copies, reviews outreach and audiobook editions.</span></li>
<li><span class="t">Time</span><span class="d">More months spent on the next book and the next app.</span></li>
</ul>
<p style="margin-top:22px"><a class="btn p" href="/support/">Support the press</a></p>""")

    return page("progress", "Progress",
                "What is new at Carrier Press: the books and apps just out, what readers are picking up "
                "this month, and what is coming next.",
                "\n".join(b), PROGRESS_CSS)


# --------------------------------------------------------------- support ----
def btn(label, url, primary=False):
    return f'<a class="btn{" p" if primary else ""}" href="{e(url)}" target="_blank" rel="noopener">{e(label)}</a>' if url else ""


def support():
    b = ["""<h1>Support the press</h1>
<p class="lede">Carrier Press is one person. Buying a book is the best support there is, and a review is the
next best. If you want to back the work directly, you can give once or every month. Support is a thank you,
not a purchase: nothing is promised in return.</p>
<p class="lede">Not ready to give? <a href="/#free">Join the free reader list</a>. It costs nothing,
and it brings free chapters and a note when each new book is out.</p>
<p class="asof">Support is a payment to a small for profit press, not a charitable gift, and is not tax deductible.</p>
<nav class="jump" aria-label="On this page"><a href="#buy">Buy a book or app</a><a href="#once">Give once</a><a href="#monthly">Give monthly</a>
<a href="#crypto">Ethereum</a><a href="#updates">Free updates</a><a href="/progress/">See the progress</a></nav>"""]

    # Buying comes first and stays apart from giving: a purchase gets you something,
    # support does not, and one list mixing the two blurred that line.
    b.append('<h2 id="buy">Buy a book or an app</h2>')
    b.append("""<p>A purchase is the most direct support, and you get the thing you paid for.</p>
<ul class="rows">
<li><span class="t">Books</span><span class="chip">On Amazon</span><span class="d">Paperback, hardcover and Kindle, by shelf: fiction, young readers, money and income, and the restored classics.</span></li>
<li><span class="t">Web apps</span><span class="chip">In your browser</span><span class="d">Boat Ready, Canceled, Who Serves and more already run on the web while the phone versions wait on Apple. Each app page shows its price.</span></li>
</ul>
<div class="btns" style="margin-top:16px"><a class="btn p" href="/#shop">Shop books</a><a class="btn" href="/apps/">See the web apps</a></div>""")
    b.append('<h2 id="give">Give</h2><p>A gift, once or monthly. Nothing is promised in return.</p>')

    b.append('<h3 id="once">Give once</h3>')
    b.append(rows(f'<li><span class="t">{e(l)}</span><span class="chip">{e(n)}</span>'
                  f'<span class="d">{btn("Support with " + l if l in ("PayPal", "Venmo") else l, u, True)}</span></li>'
                  for l, u, n in SD.ONE_TIME if u))
    if SD.PAYPAL_QR:
        b.append(f"""<div class="eth" style="text-align:center"><p>Or scan with your phone camera to support with PayPal, Venmo or card.</p>
<a href="{e(SD.PAYPAL_URL)}" target="_blank" rel="noopener"><img src="{e(SD.PAYPAL_QR)}" alt="QR code for Support Carrier Press on PayPal" width="200" height="200" style="background:#fff;padding:8px;border-radius:6px"></a></div>""")

    b.append('<h3 id="monthly">Give monthly</h3>')
    b.append("<p>If you would like your support to repeat, pick an amount. PayPal bills it each month until you cancel, "
             "which you can do any time from your PayPal account.</p>")
    b.append(f'<div class="btns">{"".join(btn(a + " a month", u, True) for a, u in SD.MONTHLY)}</div>')

    b.append('<h3 id="crypto">Ethereum</h3>')
    b.append(f"""<div class="eth"><p>Send ETH or an ERC-20 token on <strong>Ethereum mainnet only</strong>. Tokens sent on
any other network, including layer 2 networks, cannot be recovered.</p>
<code id="eth">{SD.ETH_ADDRESS}</code>
<div class="btns"><a class="btn p" href="{e(SD.METAMASK_URL)}" target="_blank" rel="noopener">Send with MetaMask</a>
<button class="btn" type="button" onclick="navigator.clipboard&amp;&amp;navigator.clipboard.writeText(document.getElementById('eth').textContent).then(()=>{{this.textContent='Copied'}})">Copy address</button>
{btn("Pay with Spritz Finance", SD.SPRITZ_URL)}</div>
<p class="asof" style="margin-top:12px">Always check the address in your wallet matches the one above before you send.</p></div>""")

    b.append('<h2 id="updates">Free updates</h2>')
    b.append("""<ul class="rows">
<li><span class="t">The free reader list</span><span class="chip">Free</span><span class="d">The opening of The King in Yellow, and a note when each new book is out.</span></li>
</ul>
<div class="btns" style="margin-top:16px"><a class="btn" href="/free/">Get the free sample</a></div>""")

    return page("support", "Support the press",
                "Every way to support Carrier Press directly, once or every month.",
                "\n".join(b))


# --------------------------------------------------------------- reviews ----
# Amazon's own review composer, the same link every book card on the homepage uses.
REVIEW = "https://www.amazon.com/review/create-review?asin={}"
AMZ = commerce.AMZ_URL   # tag lives in commerce.AMZ_TAG; empty until approved
SHARE = ("I just left an honest review for a Carrier Press book. Small presses live on reviews, "
         "and one or two sentences is enough. Every title, with a one tap review link: "
         "https://carrierpress.com/reviews/")


def reviews():
    from urllib.parse import quote
    cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    seen, shelves, n = set(), [], 0
    for sec in cat["sections"]:
        items = []
        for bk in sec.get("books", []):
            a = bk["a"]
            if a in seen:
                continue
            seen.add(a)
            sub = f'Book {bk["n"]}, {sec["name"]}' if bk.get("n") else (bk.get("by") or "")
            items.append(
                f'<li data-q="{e((bk["t"] + " " + sec["name"] + " " + bk.get("by", "")).lower())}">'
                f'<img src="/assets/covers/{a}.jpg" alt="" loading="lazy" decoding="async" width="48" height="77">'
                f'<span class="t">{e(bk["t"])}' + (f'<small>{e(sub)}</small>' if sub else "") + '</span>'
                f'<span class="btns"><a class="btn p" href="{REVIEW.format(a)}" target="_blank" rel="noopener">Write a review</a>'
                f'<a class="btn" href="{AMZ.format(a)}" target="_blank" rel="noopener">See it on Amazon</a></span></li>')
        if items:
            n += len(items)
            shelves.append(f'<section data-shelf><h3 class="shelf-h">{e(sec["name"])}</h3>'
                           f'<ul class="books">\n' + "\n".join(items) + '\n</ul></section>')

    # The hub lists every catalogue title, including one that is not on sale yet.
    # That number is books.title_count, not the on-sale count and not the number
    # of /books/ URLs (those include the series landing page).
    if n != books.title_count(cat):
        raise SystemExit(f"reviews: listed {n} books, catalogue has {books.title_count(cat)}")
    mail = "mailto:?subject=" + quote("A small press that runs on reviews") + "&body=" + quote(SHARE)
    b = [f"""<h1>One honest review</h1>
<p class="lede">Carrier Press is one person and {n} books. No publicity department, no ad budget worth the
name. What moves a small press on Amazon is readers saying, in their own words, what they thought.
This is a grassroots campaign: if you have read one of these books, leave one honest review. Two
sentences is plenty.</p>
<nav class="jump" aria-label="On this page"><a href="#why">Why it matters</a><a href="#how">How</a>
<a href="#books">Every book</a><a href="#share">Pass it on</a><a href="#support">Support the press</a></nav>

<h2 id="why">Why one review matters</h2>
<p>Amazon decides which books to show, in search and under "customers also bought", partly on how
many readers have reviewed them. Most of these titles have none yet. A first review does more for a
book than its hundredth ever will, and a reader deciding whether to try an unknown author reads
reviews before anything else.</p>

<h2 id="how">How to take part</h2>
<ol class="steps">
<li><b>Pick a book you have read.</b> Find it below, or search by title.</li>
<li><b>Tap Write a review.</b> Amazon opens its own review form for that book. Sign in if it asks.</li>
<li><b>Say what you honestly thought.</b> Any rating, any length. What worked, what did not, who it is for.</li>
<li><b>Pass it on.</b> Send this page to one reader who might do the same.</li>
</ol>
<div class="note">
<p><strong>The ground rules.</strong> Every honest review is welcome, whatever the rating. We never
pay for, reward, or trade anything for a review, and nothing on this site is unlocked by leaving one.</p>
<p>Amazon only accepts reviews from accounts with a recent purchase, and its rules ask the author's
family and close friends not to review. If that is you, sharing this page helps just as much.</p>
</div>

<h2 id="books">Every book</h2>
<label class="asof" for="q">Find a title</label>
<input id="q" type="search" placeholder="Type a title, series or author" autocomplete="off">
<div id="shelves">
{chr(10).join(shelves)}
</div>
<p id="none" class="asof" hidden>No title matches that search.</p>

<h2 id="share">Pass it on</h2>
<p>Grassroots means reader to reader. Copy the message below into a text, an email or a book club
chat, or use the buttons.</p>
<div class="note"><p id="msg">{e(SHARE)}</p></div>
<div class="btns">
<button class="btn p" type="button" id="cp">Copy the message</button>
<button class="btn" type="button" id="sh" hidden>Share</button>
<a class="btn" href="{e(mail)}">Send by email</a>
</div>

<h2 id="support">Support the press</h2>
<p>Separately from reviews, and never in exchange for one: readers who want to back the work
directly can do so. It pays for covers, ISBNs and print proofs. Support is a payment to a small
for profit press, not a charitable gift, and is not tax deductible.</p>
<div class="btns">
<a class="btn p" href="/support/">Every way to support</a>
{"".join(btn(l if l not in ("PayPal", "Venmo") else "Support with " + l, u) for l, u, _ in SD.ONE_TIME if u)}
</div>

<script>(function(){{
var q=document.getElementById('q'),none=document.getElementById('none');
q.addEventListener('input',function(){{var v=q.value.trim().toLowerCase(),any=false;
document.querySelectorAll('[data-shelf]').forEach(function(s){{var hit=false;
s.querySelectorAll('li').forEach(function(li){{var ok=!v||li.dataset.q.indexOf(v)>-1;li.hidden=!ok;if(ok)hit=true}});
s.hidden=!hit;if(hit)any=true}});none.hidden=any}});
var m=document.getElementById('msg').textContent,cp=document.getElementById('cp'),sh=document.getElementById('sh');
cp.addEventListener('click',function(){{navigator.clipboard&&navigator.clipboard.writeText(m).then(function(){{cp.textContent='Copied'}})}});
if(navigator.share){{sh.hidden=false;sh.addEventListener('click',function(){{navigator.share({{text:m}}).catch(function(){{}})}})}}
}})();</script>"""]
    return page("reviews", "One honest review",
                f"A grassroots campaign for Carrier Press: leave one honest Amazon review for a book you have read. A one tap review link for all {n} books.",
                "\n".join(b))


# ------------------------------------------------------- one book review ----
# /reviews/<slug>/ : the page the QR code on every book's last printed page
# opens (author 2026-11-29). The QR is printed into thousands of copies, so a
# slug, once in reviews/slugs.json, NEVER changes: new books are appended, old
# entries are never renamed or removed. If an ASIN changes, edit catalog.json;
# the printed QR keeps working because it points here, not at Amazon.
SLUGS = ROOT / "reviews" / "slugs.json"
S_AUTHOR = "Jeffrey L. Carrier"
# Books that print a review page but are not on a catalog shelf yet.
EXTRA_REVIEW_BOOKS = [
    # "key" pins the slugs.json entry made before the ASIN was known (printed QR).
    {"t": "At the Mountains of Madness and Other Mythos Tales", "by": "H. P. Lovecraft",
     "a": "B0HRYH4RM3", "key": "at-the-mountains-of-madness-and-other-mythos-tales"},
    {"t": "The Adventures of Tom Sawyer", "by": "Mark Twain", "a": "B0HGBH3J7X"},
]
GENERIC_TITLES = {"The Complete Series"}


def _slugify(s):
    import re
    s = s.lower().replace("&", "and").replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def review_book_pages():
    from urllib.parse import quote
    cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    slugs = json.loads(SLUGS.read_text(encoding="utf-8")) if SLUGS.exists() else {}
    books_ = []
    for sec in cat["sections"]:
        for bk in sec.get("books", []):
            if not bk.get("a", "").startswith("B0"):
                continue
            books_.append(dict(bk, series=sec["name"] if sec.get("kind") == "series" else ""))
    books_ += [dict(x, series="") for x in EXTRA_REVIEW_BOOKS]
    taken = set(slugs.values())
    out = []
    for bk in books_:
        key = bk.get("key") or bk["a"] or _slugify(bk["t"])
        if key not in slugs:
            base = _slugify((bk["series"] + " " + bk["t"]) if bk["t"] in GENERIC_TITLES else bk["t"])
            s = base if base not in taken else base + "-" + key.lower()
            slugs[key] = s
            taken.add(s)
        slug = slugs[key]
        # a generic row title ("The Complete Series") reads as the series name on its own page
        t = bk["series"] if bk["t"] in GENERIC_TITLES and bk["series"] else bk["t"]
        by = bk.get("by") or S_AUTHOR
        amazon = (REVIEW.format(bk["a"]) if bk["a"]
                  else "https://www.amazon.com/s?k=" + quote(t + " " + by) + "&i=stripbooks")
        gr = "https://www.goodreads.com/search?q=" + quote(t + " " + by)
        bn = "https://www.barnesandnoble.com/s/" + quote(t)
        cover = (f'<img class="cv" src="/assets/covers/{bk["a"]}.jpg" alt="" width="120" height="192">'
                 if bk["a"] and (ROOT / "assets" / "covers" / f'{bk["a"]}.jpg').exists() else "")
        body = f"""<div class="one">{cover}
<div><p class="kick">Thank you for reading</p>
<h1>{e(t)}</h1>
<p class="by">{e(by)}</p></div></div>
<p class="lede">If you liked the book, please leave a review. A sentence or two is plenty. Honest
reviews help other readers find a book, and they matter more to a small press than anything else.</p>
<div class="btns big">
<a class="btn p" href="{e(amazon)}" rel="noopener">Review it on Amazon</a>
<a class="btn" href="{e(gr)}" rel="noopener">Review it on Goodreads</a>
<a class="btn" href="{e(bn)}" rel="noopener">Review it on Barnes &amp; Noble</a>
</div>
<p class="asof">Bought it somewhere else? A review on that store helps just as much.</p>
<div class="note"><p><strong>The ground rules.</strong> Every honest review is welcome, whatever the
rating. We never pay for, reward, or trade anything for a review. Amazon only accepts reviews from
accounts with a recent purchase, and asks the author's family and close friends not to review.</p></div>
<p><a href="/reviews/">Read another of our books? Every title is on one page.</a></p>"""
        css = (".one{display:flex;gap:22px;align-items:center;margin:8px 0 18px}"
               ".one .cv{border-radius:4px;box-shadow:0 6px 18px rgba(0,0,0,.18);flex:none}"
               ".kick{font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:0 0 6px}"
               ".one h1{margin:0 0 6px}.by{margin:0;color:var(--muted)}"
               ".btns.big{display:flex;flex-direction:column;gap:10px;max-width:420px;margin:22px 0 12px}"
               ".btns.big .btn{text-align:center;padding:14px 18px;font-size:1.05rem}")
        desc = f"Leave an honest review of {t} on Amazon, Goodreads or Barnes & Noble."
        # Christie review pages are not rewritten: they stay indexed and in the sitemap.
        # Every other per-book review page is noindex, follow, and the sitemap
        # drops a noindex page. The /reviews/ hub is a different call and stays.
        if slug in books.UNTOUCHED:
            continue
        # WebPage JSON-LD: only what the page shows. No rating, no review count.
        about = {"@type": "Book", "name": t, "author": {"@type": "Person", "name": by}}
        if cover:
            about["image"] = f'https://carrierpress.com/assets/covers/{bk["a"]}.jpg'
        ld = {"@context": "https://schema.org", "@type": "WebPage",
              "name": f"Review {t}", "url": f"https://carrierpress.com/reviews/{slug}/",
              "description": desc, "inLanguage": "en",
              "isPartOf": {"@type": "WebSite", "name": "Carrier Press", "url": "https://carrierpress.com/"},
              "about": about}
        out.append(page(f"reviews/{slug}", f"Review {t}", desc, body, css, ld=ld,
                        robots="noindex, follow"))
    SLUGS.write_text(json.dumps(slugs, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return out


# ----------------------------------------------------------------- links ----
# The link-in-bio page. Built here, not on Linktree: it lives on the press's own
# domain, costs nothing, needs no account, and every link comes from the same
# data as the rest of the site, so it cannot drift from it.
def links():
    cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    S = cat["site"]
    music = {i["title"]: i["url"] for i in cat.get("music", {}).get("items", []) if i.get("url")}
    comic = next((i["url"] for i in cat.get("comics", {}).get("items", []) if i.get("url")), "")
    # Copy pass 2026-11-21 (author "Yes"): what the reader gets first, gifts after.
    # The Cast count is read from audio_data.json (the /audio/ shelf), so it
    # follows the shelf. 30 of the 84 are one narrator, so no "full cast" claim.
    # The sample is The King in Yellow: the /free/ signup and the welcome email both send it (2026-11-21).
    cast_n = len(json.loads((ROOT / "audio_data.json").read_text(encoding="utf-8"))["titles"])
    groups = [
        ("", [
            ("Start The King in Yellow tonight", S["magnet_url"], "The opening stories, free by email", True),
            ("Find your next book", "/pick/", "Two questions, then three books to start with", False),
            ("Browse every book", "/", "Fiction, classics and books for young readers", False),
            ("Sprout, every Friday", "/sprout/", "New books, new apps and what is coming, each week", False),
        ]),
        ("Listen and read", [
            ("Hear any book in Cast", "/audio/",
             "%d books. Every opening plays before you buy, in the voices each book has." % cast_n, False),
            ("Captain Cubemelon comics", comic, "Digital editions", False),
            ("Neon Bounce Club", music.get("Bing Bong Circuit, Vol. 2: New Dimension", ""), "Bright, electronic", False),
            ("Velvet Frequency", music.get("Ballroom Blackout", ""), "The other end of the room", False),
        ]),
        ("Apps", [
            ("All apps", "/apps/", "Small apps that each do one job well, in your browser", False),
            ("Carrier Press Access", commerce.ACCESS_URL, "Every web app, the ebooks, or both, " + commerce.ACCESS_PRICE, False),
            ("Boat Ready", "/apps/boatready/", "Everything your boat must carry, in your browser", False),
        ]),
        ("Loved a book?", [
            ("Leave one honest review", "/reviews/", "One tap to Amazon's review form, every title", False),
        ]),
        ("Support the press", [
            ("Support every month", "/support/#monthly", "From $3 a month by PayPal, cancel any time", True),
            ("Support the build", "/support/", "Gumroad, PayPal, Venmo or Ethereum", False),
            ("Support with PayPal", next((u for l, u, _ in SD.ONE_TIME if l == "PayPal"), ""), "Any amount", False),
            ("Support with Ethereum", SD.METAMASK_URL, "Opens MetaMask; the address is on /support/", False),
        ]),
        ("Follow", [
            ("Amazon author page", S["amazon_author"], "", False),
            ("BookBub", S["bookbub_profile"], "New release alerts", False),
            ("TikTok", "https://www.tiktok.com/@carrierpress", "@carrierpress", False),
            ("The journal", "/blog/", "Notes from the press", False),
        ]),
    ]
    body = []
    for head, items in groups:
        live = [(t, u, d, p) for t, u, d, p in items if u]
        if not live:
            continue
        if head:
            body.append(f'<h2>{e(head)}</h2>')
        for t, u, d, p in live:
            ext = u.startswith("http")
            body.append(f'<a class="lk{" p" if p else ""}" href="{e(u)}"'
                        + (' target="_blank" rel="noopener"' if ext else '')
                        + f'><b>{e(t)}</b>' + (f'<span>{e(d)}</span>' if d else '') + '</a>')
    html_ = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Links | Carrier Press</title>
<meta name="description" content="Every Carrier Press link in one place: books, a five-chapter sample, the reader picker, Cast, apps, Sprout, comics and music.">
<link rel="canonical" href="https://carrierpress.com/links/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Carrier Press">
<meta property="og:title" content="Carrier Press links">
<meta property="og:description" content="Books, a five-chapter sample, Cast, apps, Sprout, comics and music.">
<meta property="og:url" content="https://carrierpress.com/links/">
<meta property="og:image" content="https://carrierpress.com/assets/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="stylesheet" href="/styles.css">
<style>
body{{background:var(--paper)}}
.lt{{max-width:520px;margin:0 auto;padding:40px 16px 56px;text-align:center}}
.lt .mark{{display:inline-block;margin-bottom:10px}}
.lt h1{{font-family:var(--serif);font-size:1.9rem;color:var(--ink);margin:0 0 6px}}
.lt .tag{{font-family:var(--sans);font-size:14px;color:var(--muted);line-height:1.5;margin:0 auto 26px;max-width:36ch}}
.lt h2{{font-family:var(--sans);font-size:12px;letter-spacing:.09em;text-transform:uppercase;color:var(--muted);margin:26px 0 10px;font-weight:600}}
.lk{{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:0 0 10px;text-decoration:none;color:var(--ink);transition:border-color .15s,transform .15s}}
.lk:hover{{border-color:var(--gold);transform:translateY(-1px)}}
.lk b{{display:block;font-family:var(--sans);font-size:16px;font-weight:600}}
.lk span{{display:block;font-family:var(--sans);font-size:13px;color:var(--muted);margin-top:3px}}
.lk.p{{background:var(--gold);border-color:var(--gold);color:#151a33}}
.lk.p span{{color:#151a33;opacity:.75}}
.lt .foot{{font-family:var(--sans);font-size:12.5px;color:var(--muted);margin-top:30px}}
.lt .foot a{{color:var(--muted)}}
.lt .mark img{{width:68px;height:auto}}
.lt .mark .mark-light{{display:none}}
@media (prefers-color-scheme:dark){{.lt .mark .mark-dark{{display:none}}.lt .mark .mark-light{{display:inline}}}}
</style>
</head>
<body>
<main class="lt">
<a class="mark" href="/" aria-label="Carrier Press home">
<img class="mark-dark" src="/assets/logo-mark.png" alt="" width="68" height="48">
<img class="mark-light" src="/assets/logo-mark-light.png" alt="" width="68" height="48">
</a>
<h1>Carrier Press</h1>
<p class="tag">Literary suspense, cozy mystery, books for young readers and restored classics, by {e(S["author"])}. Start reading, start listening, and come back Fridays for what is new.</p>
{chr(10).join(body)}
<p class="foot"><a href="/">carrierpress.com</a></p>
</main>
</body>
</html>
"""
    out = ROOT / "links" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html_, encoding="utf-8")
    return out


if __name__ == "__main__":
    for p in (progress(), support(), reviews(), links()):
        print("wrote", p.relative_to(ROOT))
    rp = review_book_pages()
    print("wrote", len(rp), "per-book review pages")
