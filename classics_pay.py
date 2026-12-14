"""Pay first classics: the two pages a shopper meets (author 2026-12-11).

    import classics_pay
    classics_pay.build(_subpage)         # called by build.py

  classics/book/index.html       the page for ANY classic in search we have not
                                 made yet: what it is, the price, and Buy
  classics/your-book/index.html  a buyer's own page: watch the book being made,
                                 download it, see what else we make
  request/index.html             the old "leave your email" page (2026-11-23),
                                 now only a forward to classics/book/, so a link
                                 already out in the world still lands well

Each is ONE page for every book: which book comes in the link, and
assets/classics-buy.js fills it in. All three are noindex: one address per book
would be thin, duplicate content.

THERE IS NO EMAIL FORM ANYWHERE IN THIS PATH, ON PURPOSE (author 2026-12-11).
The checkout asks for the buyer's email; nothing before it does. test_classics_pay.py
fails the build if one comes back.

THE BUYER'S PAGE CARRIES NO ANALYTICS. Its address holds the secret that opens
that order, so every measuring script is taken out of it, and it sends no referrer.
"""
import pathlib
import re

import books as _books
import copy_rules

BANNED = ("—", "–", "&mdash;", "&ndash;", "best sell", "bestsell", "best-sell")

CSS = """<style>
.cp-x{padding:40px 0 72px}
.cp-x .crumb{font-family:var(--sans);font-size:14px;margin:0 0 26px}
.cp-x .crumb a{color:var(--ink-soft);text-decoration:none;border-bottom:1px solid var(--line)}
.cb-in{display:grid;grid-template-columns:minmax(0,270px) minmax(0,1fr);gap:44px;align-items:start}
.cb-cover{aspect-ratio:5/8;background:#f4eee2;color:#1c1a18;border-radius:3px;box-shadow:var(--shadow-lift);display:flex;flex-direction:column;
  border-top:34px solid #7a4a24;border-bottom:22px solid #7a4a24;padding:12px;box-sizing:border-box}
.cb-cover i{flex:1;border:1px solid #7a4a24;outline:1px solid #7a4a2466;outline-offset:-5px;display:flex;flex-direction:column;justify-content:center;
  align-items:center;text-align:center;padding:14px;font-style:normal;font-family:var(--serif);overflow:hidden}
.cb-cover b{font-weight:400;font-size:1.65rem;line-height:1.15;overflow-wrap:anywhere}
.cb-cover.long b{font-size:1.2rem}
.cb-cover u{display:block;width:44px;height:1px;background:#7a4a24;margin:14px 0;text-decoration:none}
.cb-cover small{font-size:.95rem;font-variant:small-caps;letter-spacing:.03em}
.cb-cover em{font-size:.82rem;color:#7a4a24;margin-top:8px}
.cp-x h1{font-family:var(--serif);font-size:clamp(1.9rem,4vw,2.7rem);line-height:1.15;margin:4px 0 8px;color:var(--ink)}
.cp-x .ser{font-family:var(--sans);font-size:14px;color:var(--ink-soft);margin:0}
.cp-x .by{font-style:italic;color:var(--muted);margin:0 0 14px;min-height:1.4em}
.cp-x .blurb{font-size:1.08rem;line-height:1.7;max-width:62ch;margin:0 0 18px;color:var(--ink)}
.cp-box{border:1px solid var(--line);border-left:3px solid var(--gold);border-radius:4px;background:var(--paper-2);padding:18px 20px;margin:22px 0;max-width:62ch}
.cp-box p{margin:0 0 10px}.cp-box p:last-child{margin:0}
.cp-price{font-family:var(--sans);display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px}
.cp-price strong{font-size:1.6rem;color:var(--ink)}.cp-price span{font-size:15px;color:var(--ink-soft)}
.cp-fine{font-family:var(--sans);font-size:14px;line-height:1.55;color:var(--ink-soft)}
.cp-x .go{display:inline-block;background:var(--gold);color:#151a33;padding:12px 22px;border-radius:6px;font-family:var(--sans);font-size:16px;font-weight:700;text-decoration:none}
.cp-x .go:hover{background:var(--gold-bright)}
.cp-list{max-width:62ch;margin:20px 0 6px}
.cp-list h2,.yb-more h2{font-family:var(--sans);font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-soft);margin:0 0 8px}
.cp-list ul{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.cp-list li{padding:9px 0;border-bottom:1px solid var(--line);font-family:var(--sans);font-size:15px;line-height:1.55}
.cp-list li a{font-weight:600;color:var(--ink);margin-right:12px}
.cp-ai{font-family:var(--sans);font-size:13px;color:var(--muted);margin:14px 0 0}
.yb{max-width:640px}
.yb-steps{list-style:none;margin:18px 0;padding:0;font-family:var(--sans)}
.yb-steps li{padding:9px 0 9px 34px;position:relative;color:var(--muted)}
.yb-steps li::before{content:"";position:absolute;left:4px;top:12px;width:14px;height:14px;border:2px solid var(--line);border-radius:50%;box-sizing:border-box}
.yb-steps li.ok{color:var(--ink-soft)}.yb-steps li.ok::before{background:var(--gold);border-color:var(--gold)}
.yb-steps li.now{color:var(--ink);font-weight:600}
.yb-steps li.now::before{border-color:var(--gold);border-top-color:transparent;animation:yb 1s linear infinite}
@keyframes yb{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){.yb-steps li.now::before{animation:none;border-top-color:var(--gold)}}
@media(max-width:700px){.cb-in{grid-template-columns:minmax(0,1fr);gap:22px}.cb-cover{max-width:116px;border-top-width:22px;border-bottom-width:14px;padding:8px}
  .cb-cover b{font-size:.9rem}.cb-cover.long b{font-size:.72rem}.cb-cover small{font-size:.64rem}.cb-cover em{display:none}.cb-cover i{padding:6px}.cb-cover u{margin:8px 0}.cp-x{padding-top:24px}.cp-x .crumb{margin-bottom:16px}.cp-x .go{display:block;text-align:center}}
</style>"""
JS = '<script src="/assets/classics-buy.js?v=%s" defer></script>'

AI = ("The introduction is written with the assistance of Claude (Anthropic), and says so in the book.")

BOOK = """<section class="cp-x" id="cb" aria-labelledby="cb-title"><div class="wrap">
<p class="crumb"><a href="/">Carrier Press</a> / <a href="/classics/">Classics</a> / <a href="/classics/#readers-editions">Reader's Editions</a></p>
<div class="cb-in">
<div class="cb-cover" id="cb-cover" aria-hidden="true"><i><b id="cb-cover-title"></b><u></u><small id="cb-cover-by"></small><em>Reader's Edition</em></i></div>
<div>
<p class="ser">Carrier Press Classics &middot; Reader's Edition</p>
<h1 id="cb-title">Your classic</h1>
<p class="by" id="cb-by"></p>
<p class="blurb">Read it tonight. This is the whole book, freshly laid out for your phone, tablet or e-reader, with a new
introduction to bring you in.<span id="cb-order"> We make it to order, starting the moment you buy.</span></p>
<p class="cp-box" id="cb-have" hidden>You already have this one. <a id="cb-have-link" href="/classics/your-book/">Open your book</a>.</p>
<div class="cp-box" id="cb-wait"><p class="cp-fine" role="status">Checking that we can make this one beautifully&hellip;</p></div>
<div class="cp-box" id="cb-yes" hidden>
<p class="cp-price"><strong id="cb-price">$7.99</strong> <span id="cb-when">EPUB, DRM free</span></p>
<p><a class="go" id="cb-buy" href="/classics/" rel="nofollow">Buy the ebook</a></p>
<p class="cp-fine">Pay at Gumroad, then watch your book being made. We email it to you as well.</p>
<p class="cp-fine">If we cannot make this one well, your money comes straight back, all of it, without your asking.</p>
</div>
<div class="cp-box" id="cb-cast" hidden>
<p class="cp-price"><strong id="cb-cast-price">$14.99</strong> <span>Cast edition: every character has a voice</span></p>
<p><a class="go" id="cb-cast-buy" href="/classics/" rel="nofollow">Buy the Cast edition</a></p>
<p class="cp-fine">Hear the whole book performed, a different voice for each character, right in your browser in Cast. The EPUB comes with it.</p>
</div>
<div class="cp-box" id="cb-print" hidden>
<p class="cp-price"><strong>A copy for your shelf</strong> <span id="cb-print-what">Paperback or hardcover</span></p>
<p class="cp-fine">This edition exists only for the reader who orders it. Nothing sits in a warehouse: your copy is printed for you, with your book's own cover, and mailed to your door.</p>
<p><a class="go" id="cb-hc-buy" href="/classics/" rel="nofollow">Buy the hardcover</a></p>
<p><a class="go" id="cb-pb-buy" href="/classics/" rel="nofollow">Buy the paperback</a></p>
<ul class="cp-fine">
<li>Set in EB Garamond, a classic book face, on cream paper that is easy on the eyes.</li>
<li>The new introduction, then the complete book, nothing shortened, with a contents page that carries real page numbers.</li>
<li>A matte cover in the Carrier Press Reader's Edition design. On the hardcover it is printed right onto the boards, so there is no jacket to tear.</li>
<li id="cb-print-ship">Shipping is added at checkout, at the speed you choose. Standard mail arrives in about two to three weeks.</li>
</ul>
</div>
<div class="cp-box" id="cb-country" hidden><p>This book is not for sale where you are yet. Copyright runs longer in some countries than others, and we keep to yours.</p>
<p><a href="/classics/">See the classics you can read today</a>.</p></div>
<div class="cp-box" id="cb-no" hidden><p>This is not one we can offer, but there are thousands more we can. <a href="/">Search for another book</a>.</p></div>
<div class="cp-box" id="cb-closed" hidden><p>The press is resting for a moment. Please come back shortly. <a href="/classics/">Browse the classics we print</a>.</p></div>
<div class="cp-list"><h2>What you get</h2><ul>
<li>The complete text, nothing shortened. Pictures from old printings are left out, so the words come first.</li>
<li>A new introduction, written for this edition, with no spoilers.</li>
<li>A linked contents page and a Carrier Press cover.</li>
<li>One EPUB file with no DRM. It opens in Apple Books, Kobo, Google Play Books and other EPUB readers. For a Kindle, send it with Amazon's Send to Kindle.</li>
</ul></div>
<p class="cp-fine">Looking for something else? <a href="/">Search every classic</a>.</p>
<p class="cp-ai">%s</p>
<noscript><p class="cp-box">This page needs JavaScript to look up your book.</p></noscript>
</div></div></div></section>
""" % AI

YOURS = """<section class="cp-x" id="yb" aria-labelledby="yb-h"><div class="wrap"><div class="yb">
<p class="crumb"><a href="/">Carrier Press</a> / <a href="/classics/">Classics</a></p>
<p class="ser" id="yb-book"></p>
<div role="status" aria-live="polite"><h1 id="yb-h">Your book</h1><p class="blurb" id="yb-sub"></p></div>
<div id="yb-none" hidden><p>There is no order on this device yet. If you have bought a book, open the link in your Carrier Press email.</p>
<p><a class="go" href="/">Find a classic</a></p></div>
<div id="yb-pay" hidden><p>Finish paying in the other tab. The moment it goes through, we start on your book and this page shows it coming together.</p>
<p class="cp-fine">Closed the other tab? <a id="yb-again" href="/classics/" rel="nofollow">Open the checkout again</a>.</p>
<p class="cp-fine" id="yb-slow" hidden>Paid already and still seeing this? Your book is also sent to the email you paid with. If it has not come, write to <a href="/contact/">Carrier Press</a> and we will put it right.</p></div>
<div id="yb-make" hidden><ol class="yb-steps" id="yb-steps"><li>Fetching the text</li><li>Setting the pages</li><li>Writing your introduction</li><li>Drawing the cover</li><li>Checking every page</li></ol>
<p class="cp-fine">Most books take a minute or two. <span id="yb-clock"></span></p></div>
<div id="yb-print" hidden>
<p id="yb-print-at">Your copy is at the printer, made just for you. Printing takes about three to five business days, then it is posted at the speed you chose, and we will email you the moment it ships.</p>
<p id="yb-print-sent" hidden>It has been printed and posted. <a id="yb-track" href="/" target="_blank" rel="noopener">Follow your parcel</a><span id="yb-track-no"></span></p>
<p class="cp-fine">Something wrong with your copy when it comes? Write to <a href="/contact/">Carrier Press</a> and we will put it right.</p>
<div class="cp-list"><h2>What to read next</h2><ul>
<li><a href="/">Find another classic</a>Thousands of books, made for you to order.</li>
<li><a href="/classics/">Our annotated classics</a>In paperback and hardcover, with notes and new introductions.</li>
</ul></div></div>
<div id="yb-ready" hidden>
<p id="yb-cast" hidden><a class="go" id="yb-cast-go" href="/cast/app/">Hear it in Cast</a></p>
<p class="cp-fine" id="yb-cast-note" hidden>Every character has a voice of their own. The voices are made in your browser, so the first time takes a minute while they download.</p>
<p><a class="go" id="yb-get" href="/classics/">Download your book</a></p>
<p class="cp-fine">It is one EPUB file. Open it in Apple Books, Kobo or Google Play Books, or send it to your Kindle with Amazon's Send to Kindle. We have emailed it to you too. Keep this page: it gives you a fresh download whenever you want one.</p>
<div class="cp-list yb-more" id="yb-more" hidden><h2>This book, in further editions</h2><ul id="yb-more-list"></ul></div>
<div class="cp-list"><h2>What to read next</h2><ul>
<li><a href="/">Find another classic</a>Thousands of books, $7.99 each, made for you while you wait.</li>
<li><a href="/classics/">Our annotated classics</a>In paperback and hardcover, with notes and new introductions.</li>
</ul></div></div>
<div id="yb-back" hidden>
<p id="yb-why-build">We are sorry. We could not make this book well enough to put our name on it, so we have sent your money back, all of it.</p>
<p id="yb-why-country" hidden>We are sorry. This book is still in copyright where you are, so we cannot sell it there yet. We have sent your money back, all of it.</p>
<p id="yb-why-book" hidden>We are sorry. This book is no longer one we can offer, so we have sent your money back, all of it.</p>
<p id="yb-why-print" hidden>We are sorry. We could not get this book printed for you, so we have sent your money back, all of it.</p>
<p id="yb-why-address" hidden>We are sorry. We could not read a United States address on your order, and we post printed copies within the United States only, so we have sent your money back, all of it.</p>
<p class="cp-fine">It goes back the way you paid. How soon it shows depends on your bank or card. There is nothing you need to do.</p>
<p><a class="go" href="/">Find another classic</a></p></div>
<div id="yb-lost" hidden><p>We cannot reach the press just now. Your order is safe, and this page keeps trying. Your book is also sent to the email you paid with.</p></div>
<noscript><p class="cp-box">This page needs JavaScript. Your book is also sent to the email you paid with.</p></noscript>
</div></div></section>
"""

# Forwards an old /request/ link, keeping the book it names.
FORWARD = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="robots" content="noindex">\n'
           '<title>Classics | Carrier Press</title>\n'
           "<script>location.replace(/[?&]b=\\d/.test(location.search)?'/classics/book/'+location.search:'/classics/#readers-editions')</script>\n"
           '<meta http-equiv="refresh" content="2;url=/classics/">\n</head>\n'
           '<body><p><a href="/classics/">Carrier Press Classics</a></p></body>\n</html>\n')


def _guard(name, page):
    low = page.lower()
    for w in BANNED:
        if w in low:
            raise SystemExit("classics_pay: %s contains %r. House rule." % (name, w))
    if copy_rules.names_source(page):
        raise SystemExit("classics_pay: %s names the public domain source" % name)


def version():
    import hashlib
    return hashlib.sha256(pathlib.Path("assets/classics-buy.js").read_bytes()).hexdigest()[:10]


def build(subpage):
    js = JS % version()
    made = []
    for slug, body, title, desc in (
            ("classics/book", BOOK, "A Classic, Made for You | Carrier Press",
             "The complete text of a classic with a new introduction, as a DRM free ebook, made to order the moment you buy."),
            ("classics/your-book", YOURS, "Your Book | Carrier Press", "Your Carrier Press classic.")):
        _guard(slug, body)
        out = subpage(slug, body, title, desc)
        page = out.read_text(encoding="utf-8")
        page = page.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
        # The home page's own extras have no place here: 3D books, the catalogue in JSON.
        page = re.sub(r'<script type="module" src="/assets/xr/book3d\.js[^"]*"></script>\n?|<script src="/assets/xr/holo\.js[^"]*" defer></script>\n?', "", page)
        page = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", page, flags=re.S)
        if slug.endswith("your-book"):
            page = re.sub(r"<script>\s*window\.dataLayer.*?</script>\s*", "", page, flags=re.S)
            page = re.sub(r'<script async src="https://www\.googletagmanager\.com[^>]*></script>\s*', "", page)
            page = re.sub(r'<script src="/?assets/measure\.js[^"]*" defer></script>\s*', "", page)
            page = page.replace("<head>", '<head>\n<meta name="referrer" content="no-referrer">', 1)
        page = page.replace("</head>", CSS + "\n" + js + "\n</head>", 1)
        out.write_text(page, encoding="utf-8")
        made.append(str(out))
    _guard("request", FORWARD)
    p = pathlib.Path("request/index.html")
    p.parent.mkdir(exist_ok=True)
    p.write_text(FORWARD, encoding="utf-8")
    made.append(str(p))
    return made
