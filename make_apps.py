#!/usr/bin/env python3
"""
/apps/ -- every app, opening on the same dark marquee as the home page, then
each card with its price, its trial and where it actually is.

    python3 make_apps.py

WHY THIS IS A SEPARATE PAGE FROM /labs/. /labs/ (hand-written) is the Carrier
Labs showcase: Cast first, then the apps ready today grouped by who they are
for (rewritten 2026-11-21, author approved; it is no longer a build log). This
page is the full catalogue with every price, trial and term next to its button.
They go stale at different rates, so they are different pages.

THE STYLESHEET IS SHARED AND UNMODIFIED. styles.css is hand-edited and belongs
to the book side. Everything this page needs is scoped into one block in its own
head, same reasoning as /labs/ and /planfinder/privacy/. Every colour is an
existing token, so dark mode follows automatically and there is nothing to
maintain in two places.

NOTHING HERE IS A BUY BUTTON. As of 2026-09-20 no app is on a store, so the only
action offered is "tell me when it is out", which is a mailto and needs no
third-party form service, no tracking script and no privacy claim this site
cannot back. When an app goes live, set status="live" and fill `store` in
apps_data.py and the card grows a real link.
"""
import html, pathlib, sys, datetime

import apps_data
import commerce
import nav

DOMAIN = "carrierpress.com"
OUT = pathlib.Path("apps")
SUPPORT = "support@carrierpress.com"

# Copy pass 2026-11-21 (author "Yes"): the maker is Carrier Labs, the name in
# the hero credit, and the page says what is ready rather than what is not.
BLURB = ("Small apps from Carrier Labs, each built to do one job well. "
         "Open them in your browser today, with more on the way.")

# The marquee fan, first entry in the middle, the next two beside it.
# Picked for screenshots with strong colour, so they read against the dark
# band. Any slug without shots on disk simply drops out of the fan.
FAN = ["boatready", "cancelled", "quiet", "cast", "downpour"]


def e(x):
    return html.escape(str(x), quote=True)


def count_words(n):
    """45 -> "Forty-five". Capitalised, because it opens a sentence."""
    ones = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
            "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
            "seventeen", "eighteen", "nineteen"]
    tens = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
    if n < 20:
        w = ones[n]
    elif n < 100:
        w = tens[n // 10] + ("-" + ones[n % 10] if n % 10 else "")
    else:
        w = str(n)
    return w[:1].upper() + w[1:]


HEAD = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Apps | Carrier Press</title>
<meta name="description" content="{e(BLURB)}">
<link rel="canonical" href="https://{DOMAIN}/apps/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Carrier Press">
<meta property="og:title" content="Apps from Carrier Labs">
<meta property="og:description" content="{e(BLURB)}">
<meta property="og:url" content="https://{DOMAIN}/apps/">
<meta property="og:image" content="https://{DOMAIN}/apps/og/index.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="stylesheet" href="/styles.css">
<style>
/* Scoped to this page on purpose. styles.css is hand edited and shared by the
   whole site, and a pricing page is not a reason to add rules to it. Same
   reasoning as /labs/. Every colour below is an existing token, so dark mode
   follows without a second block. */

/* The marquee is the home page's (styles.css .marquee, .fan). App
   screenshots are taller than book covers, so the fan runs narrower here. */
.marquee.apps-marquee .fan-book{{--w:clamp(104px,10.5vw,148px);border-radius:12px}}
.marquee.apps-marquee .fan-book img{{border-radius:12px}}
@media(min-width:821px) and (max-width:1180px){{
  .marquee.apps-marquee .fan-book{{--w:clamp(96px,9.6vw,124px)}}
}}
@media(max-width:820px){{
  .marquee.apps-marquee .fan{{height:clamp(250px,70vw,340px)}}
  .marquee.apps-marquee .fan-book{{--w:clamp(92px,23vw,132px)}}
}}
@media(max-width:460px){{
  .marquee.apps-marquee .fan{{height:58vw}}
  .marquee.apps-marquee .fan-book{{--w:20vw}}
}}

.ap-legend{{
  display:flex;flex-wrap:wrap;gap:10px 18px;margin:44px 0 30px;
  font-family:var(--sans);font-size:12.5px;color:var(--muted);align-items:center;
}}
.ap-legend .k{{display:inline-flex;align-items:center;gap:7px}}
.ap-legend .dot{{width:8px;height:8px;border-radius:50%;display:inline-block}}
.dot-browser{{background:var(--gold-bright);box-shadow:0 0 0 3px rgba(232,200,74,.22)}}
.dot-live{{background:var(--gold-bright);box-shadow:0 0 0 3px rgba(232,200,74,.22)}}
.dot-soon{{background:var(--ink-soft)}}
.dot-design{{background:none;box-shadow:inset 0 0 0 1.5px var(--muted)}}

.ap-group{{margin:52px 0 22px;padding-top:26px;border-top:1px solid var(--line)}}
.ap-group:first-of-type{{border-top:0;padding-top:0;margin-top:8px}}
.ap-group h2{{font-size:clamp(1.15rem,2.4vw,1.42rem);margin:0 0 7px;font-weight:400;letter-spacing:-.01em}}
.ap-group p{{margin:0;color:var(--ink-soft);font-size:.96rem;max-width:66ch}}
.ap-group .count{{
  font-family:var(--sans);font-size:11px;font-weight:700;letter-spacing:.14em;
  text-transform:uppercase;color:var(--gold);display:block;margin-bottom:6px;
}}

.ap-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:18px}}
.ap-card{{
  border:1px solid var(--line);border-radius:5px;padding:20px 21px 21px;
  display:flex;flex-direction:column;background:var(--paper);
}}
.ap-card.is-open{{border-color:var(--gold);background:var(--paper-2)}}
.ap-top{{display:flex;align-items:baseline;gap:9px;margin:0 0 8px}}
.ap-num{{font-family:var(--sans);font-size:11px;font-weight:700;color:var(--muted);letter-spacing:.08em}}
.ap-card h3{{margin:0;font-size:1.13rem;font-weight:400;letter-spacing:-.01em;flex:1}}
.ap-badge{{
  font-family:var(--sans);font-size:10px;font-weight:700;letter-spacing:.13em;
  text-transform:uppercase;color:var(--muted);white-space:nowrap;
  display:inline-flex;align-items:center;gap:6px;
}}
.ap-card.is-open .ap-badge{{color:var(--gold)}}
.ap-moved{{font-family:var(--sans);font-size:12px;font-weight:700;letter-spacing:0;text-transform:none;
  color:var(--ink);white-space:nowrap;text-decoration:underline;text-underline-offset:2px}}
/* The blurb takes the slack, not the price block. Bottom-anchoring the price
   with margin-top:auto made it land at a different height in every card,
   because everything below it (free tier, note, links) varies in length. This
   way one row of cards agrees on where the price line starts. */
.ap-blurb{{margin:0 0 15px;font-size:.96rem;line-height:1.58;color:var(--ink-soft);flex:1}}

.ap-price{{
  font-family:var(--sans);font-size:14px;font-weight:600;color:var(--ink);
  padding-top:14px;border-top:1px solid var(--line);margin:0;
}}
.ap-price .tag{{font-weight:400;color:var(--muted);font-size:12.5px;display:block;margin-top:2px}}
.ap-free{{margin:11px 0 0;font-size:.9rem;line-height:1.54;color:var(--ink-soft)}}
.ap-free b{{font-family:var(--sans);font-size:10px;font-weight:700;letter-spacing:.13em;
  text-transform:uppercase;color:var(--gold);display:block;margin-bottom:3px}}
.ap-note{{margin:11px 0 0;font-size:.86rem;line-height:1.52;color:var(--muted)}}
.ap-links{{
  margin:15px 0 0;font-family:var(--sans);font-size:13px;
  display:flex;flex-wrap:wrap;gap:6px 16px;
}}
.ap-links a{{color:var(--ink-soft);text-decoration:none;border-bottom:1px solid var(--line)}}
.ap-links a:hover{{color:var(--gold);border-bottom-color:var(--gold)}}
.ap-links a.go{{color:var(--ink);font-weight:600;border-bottom-color:var(--gold)}}

/* Screenshots. A strip that scrolls sideways inside the card, so a card with
   five shots is the same height as a card with one. Each thumbnail opens the
   larger image; there is no script on this page and a lightbox is not a reason
   to add one. */
.ap-shots{{
  display:flex;gap:9px;overflow-x:auto;scroll-snap-type:x mandatory;
  margin:0 0 15px;padding:0 0 6px;scrollbar-width:thin;
}}
.ap-shots a{{flex:0 0 auto;scroll-snap-align:start;line-height:0;border-radius:7px;
  border:1px solid var(--line);overflow:hidden}}
.ap-shots a:hover{{border-color:var(--gold)}}
.ap-shots img{{width:104px;height:auto;aspect-ratio:1290/2796;display:block}}

/* Apple's badge, unmodified, at the size their guidelines give as the floor.
   Black on a light page, white on a dark one, the same swap the logo makes. */
.ap-store{{display:inline-block;margin:15px 0 0;line-height:0}}
.ap-store img{{height:40px;width:auto}}
.ap-store .b-light{{display:none}}
@media (prefers-color-scheme:dark){{
  .ap-store .b-dark{{display:none}}
  .ap-store .b-light{{display:inline}}
}}

.ap-foot{{
  margin:56px 0 0;padding-top:26px;border-top:1px solid var(--line);
  font-size:.95rem;line-height:1.62;color:var(--muted);max-width:70ch;
}}
.ap-foot a{{color:var(--ink-soft)}}

/* Carrier Press Access, with every app the Apps tier opens listed underneath
   (author 2026-11-19). Same tokens as the cards, so dark mode follows. */
.ap-access{{
  margin:56px 0 0;padding:24px 24px 22px;border:1px solid var(--gold);
  border-radius:5px;background:var(--paper-2);max-width:70ch;
}}
.ap-access h2{{font-size:clamp(1.1rem,2.2vw,1.3rem);font-weight:400;margin:0 0 8px;letter-spacing:-.01em}}
.ap-access p{{margin:0;font-size:.95rem;line-height:1.6;color:var(--ink-soft)}}
.ap-access .ap-inc{{
  font-family:var(--sans);font-size:10px;font-weight:700;letter-spacing:.13em;
  text-transform:uppercase;color:var(--gold);margin:18px 0 8px;
}}
.ap-access ul{{
  list-style:none;margin:0;padding:0;columns:3 11em;column-gap:22px;
  font-family:var(--sans);font-size:14px;line-height:1.95;
}}
.ap-access li{{break-inside:avoid}}
.ap-access ul a{{color:var(--ink);text-decoration:none;border-bottom:1px solid var(--line)}}
.ap-access ul a:hover{{color:var(--gold);border-bottom-color:var(--gold)}}
.ap-access .ap-join{{margin-top:16px;font-family:var(--sans);font-size:14px}}
.ap-access .ap-join a{{color:var(--ink);font-weight:600;border-bottom:1px solid var(--gold);text-decoration:none}}

@media (max-width:640px){{
  .ap-top{{flex-wrap:wrap}}
  .ap-badge{{width:100%;margin-top:2px}}
}}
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
      <a href="/classics/">Classics</a>
      <a href="/blog/">Journal</a>
      <a href="/labs/">Labs</a>
      <a href="/apps/">Apps</a>
      <a class="nav-cta" href="/free/">Free Sample</a>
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


SHOTS = OUT / "shots"
# Apple's official artwork, self-hosted so the page still makes no third-party
# request. From https://developer.apple.com/app-store/marketing/guidelines/
BADGES = (pathlib.Path("assets/badges/app-store-black.svg"),
          pathlib.Path("assets/badges/app-store-white.svg"))


def shots(app):
    """The screenshot strip, from whatever make_app_shots.py put on disk."""
    if not app.get("slug"):
        return ""
    folder = SHOTS / app["slug"]
    if not folder.is_dir():
        return ""
    names = sorted(p.name[:-len("-sm.webp")] for p in folder.glob("*-sm.webp"))
    out = ['<div class="ap-shots">']
    for i, name in enumerate(names, 1):
        base = "/apps/shots/%s/%s" % (e(app["slug"]), e(name))
        out.append('<a href="%s.webp"><img src="%s-sm.webp" alt="%s" '
                   'width="104" height="225" loading="lazy" decoding="async"></a>'
                   % (base, base, e(apps_data.shot_alt(app, name, i, len(names)))))
    out.append("</div>")
    return "".join(out)


def store_badge(app):
    """The real badge, and only for an app that is really on the store."""
    if not app.get("store"):
        return ""
    # A live app with no badge file would ship a broken image on the one card
    # that matters most. Refuse the build instead of rendering it.
    missing = [str(p) for p in BADGES if not p.is_file()]
    if missing:
        sys.exit("%s has a store link but the badge art is missing: %s"
                 % (app["name"], ", ".join(missing)))
    return ('<a class="ap-store" href="%s">'
            '<img class="b-dark" src="/%s" alt="Download on the App Store" height="40">'
            '<img class="b-light" src="/%s" alt="Download on the App Store" height="40">'
            '</a>' % (e(app["store"]), BADGES[0], BADGES[1]))


def shown(app):
    """The status a visitor should see. An app still waiting on a store whose web
    version already runs (commerce.WEB) is open today, so it files under "Open
    right now" instead of sitting among the unfinished ones. apps_data keeps the
    store status, which still drives the waiting list for the phone version."""
    if app["status"] in ("soon", "build") and commerce.for_app(app.get("slug", "")).get("web"):
        return "browser"
    # Copy pass 2026-11-21 (author "Yes"): everything not open yet is one warm
    # "On the way" group, filed under "build" so /labs/'s #g-build link still
    # lands. No holds, no reasons, no "in design" tier.
    if app["status"] in ("soon", "build", "design"):
        return "build"
    return app["status"]


def card(app):
    """One app. The badge, the price and the free line all come from the row."""
    label, cls = apps_data.BADGE[shown(app)]
    open_now = shown(app) in ("live", "browser")
    free = apps_data.free_tier_rule(app)

    out = ['<article class="ap-card%s">' % (" is-open" if open_now else "")]
    out.append('<div class="ap-top">')
    out.append('<span class="ap-num">%02d</span>' % app["n"])
    out.append("<h3>%s</h3>" % e(app["name"]))
    if app.get("slug") == "permitpath":
        # One label. The checklist lives in Who Serves; "Coming soon" was wrong.
        out.append('<a class="ap-moved" href="/apps/whoserves/">Moved into Who Serves</a>')
    else:
        out.append('<span class="ap-badge"><span class="dot dot-%s"></span>%s</span>'
                   % (cls, e(label)))
    out.append("</div>")
    # Above the blurb, not below it: the blurb is what stretches to even out a
    # row, so anything under it lands at a different height in every card.
    out.append(shots(app))
    out.append('<p class="ap-blurb">%s</p>' % e(app["blurb"]))

    if app.get("slug") == "permitpath":
        # Not for sale on its own. The status link above is the whole offer.
        pass
    elif app.get("price"):
        out.append('<div class="ap-price">%s' % e(app["price"]))
        if app.get("tag"):
            # A row whose terms differ from the default for its shape (Home
            # Rule: free lookup, no trial) says so itself.
            out.append('<span class="tag">%s</span>' % e(app["tag"]))
        elif app["shape"] == "sub":
            out.append('<span class="tag">3-day free trial, then the subscription. '
                       'Cancel before it ends and nothing is charged.</span>')
        elif app["shape"] == "once":
            out.append('<span class="tag">One payment. Never a subscription.</span>')
        elif app["shape"] == "b2b":
            out.append('<span class="tag">Free to the person using it. The organisation pays.</span>')
        out.append("</div>")
    elif app["status"] == "design":
        out.append('<div class="ap-price">Not priced yet'
                   '<span class="tag">It is not built, so naming a number would be guessing.</span></div>')
    else:
        # A BUILT app with no price yet (Downpour, 2026-09-25): the price is set
        # when its in-app purchase is created. "It is not built" would be false.
        tag = " One payment, never a subscription." if app["shape"] == "once" else ""
        out.append('<div class="ap-price">Not priced yet'
                   '<span class="tag">The price is set when it reaches the App Store.%s</span></div>'
                   % tag)

    # The subscription trial is already the price tag's own line; printing it
    # twice on one card would read as two different offers.
    # A card that is not open yet shows what it is, its price line and its
    # waiting list; a trial nobody can start and a note about where it stands
    # are not shown (copy pass 2026-11-21).
    if open_now and free and free != apps_data.SUB_TRIAL:
        out.append('<p class="ap-free"><b>%s</b>%s</p>'
                   % (e(apps_data.free_label(app)), e(free)))
    if open_now and app.get("note"):
        out.append('<p class="ap-note">%s</p>' % e(app["note"]))

    links = []
    web = commerce.for_app(app.get("slug", "")).get("web")
    # A gated app that opens with no key (Crosscheck) is opened from its card too.
    if web and not app.get("link") and (app.get("slug") not in apps_data.GATED_APPS
                                        or app.get("slug") in apps_data.FREE_TO_OPEN):
        links.append('<a class="go" href="%s">Open it in your browser &rarr;</a>' % e(web))
    if app.get("link") and app.get("slug") not in apps_data.GATED_APPS:
        links.append('<a class="go" href="%s">%s &rarr;</a>'
                     % (e(app["link"]), e(app.get("link_label", "Open it"))))
    # A web-only app (Bench, 2026-11-22) has no iPhone version to wait for.
    if app.get("slug") != "permitpath" and app["status"] in ("soon", "build", "design") and not app.get("store") \
            and not commerce.WEB.get(app.get("slug") or "", {}).get("web_only"):
        if commerce.WAITLIST_ACTION and app.get("slug"):
            # An app already open on the web is waiting only on its iPhone version;
            # a bare "Join the waiting list" beside "Open it" read as a contradiction.
            links.append('<a href="/apps/%s/#waitlist">%s</a>' % (e(app["slug"]),
                         "Tell me when the iPhone app is out" if web else "Join the waiting list"))
        else:
            links.append('<a href="mailto:%s?subject=%s">Tell me when %s is out</a>'
                         % (SUPPORT,
                            e(app["name"].replace(" ", "%20")),
                            e(app["name"])))
    if app.get("slug"):
        # The landing page (make_app_pages.py): screens, the web version, and
        # every way to buy or pre-order. Support stays at /<slug>/.
        links.insert(0, '<a class="go" href="/apps/%s/" aria-label="See it: %s">See it &rarr;</a>'
                     % (e(app["slug"]), e(app["name"])))
        # Same rule as the landing page: link only what exists. A concept with a
        # waiting list (Bench) has no support or privacy page yet.
        if pathlib.Path(app["slug"], "index.html").exists():
            links.append('<a href="/%s/">Support</a>' % e(app["slug"]))
        if pathlib.Path(app["slug"], "privacy", "index.html").exists():
            links.append('<a href="/%s/privacy/">Privacy</a>' % e(app["slug"]))
        terms_web = pathlib.Path(app["slug"], "terms", "web", "index.html")
        terms_page = pathlib.Path(app["slug"], "terms", "index.html")
        if terms_web.exists():
            links.append('<a href="/%s/terms/web/">Terms</a>' % e(app["slug"]))
        elif terms_page.exists():
            links.append('<a href="/%s/terms/">Terms</a>' % e(app["slug"]))
    out.append(store_badge(app))
    if links:
        out.append('<div class="ap-links">%s</div>' % "".join(links))

    out.append("</article>")
    return "\n".join(out)


def fan_shot(slug):
    """The first screenshot make_app_shots.py put on disk for an app, or None."""
    folder = SHOTS / slug
    names = sorted(q.name[:-len("-sm.webp")] for q in folder.glob("*-sm.webp")) if folder.is_dir() else []
    return names[0] if names else None


def marquee(n_apps, n_open):
    """The first screen, the same dark band as the home page: headline, two
    calls to action, and five app screenshots fanned on the right.

    2026-10-27 (author): replaces the "What these cost" intro, the three plan
    boxes and the house rules list, which read strangely as the first thing on
    the tab. Prices and trials still sit on every card below.
    """
    byslug = {a["slug"]: a for a in apps_data.LISTED if a.get("slug")}
    picks = [(sl, fan_shot(sl)) for sl in FAN if sl in byslug]
    picks = [(sl, shot) for sl, shot in picks if shot][:5]
    slots = [3, 1, 0, 2, 4]
    fan = []
    for pos, k in enumerate(slots):
        if k >= len(picks):
            continue
        sl, shot = picks[k]
        a = byslug[sl]
        pri = ' fetchpriority="high"' if k == 0 else ''
        fan.append('<a class="fan-book" style="--p:%d;--d:%d" href="/apps/%s/">'
                   '<img src="/apps/shots/%s/%s-sm.webp" width="1290" height="2796" decoding="async"%s '
                   'alt="%s, screenshot"></a>'
                   % (pos - 2, k, e(sl), e(sl), e(shot), pri, e(a["name"])))
    fan_html = ('<div class="fan" role="group" aria-label="A few of the apps">'
                + "".join(fan) + '</div>') if fan else ''
    opens = "One is" if n_open == 1 else "%s are" % count_words(n_open)
    return f"""<section class="marquee apps-marquee{'' if fan else ' marquee-solo'}" aria-labelledby="h-hero">
  <div class="wrap marquee-in">
    <div class="marquee-copy">
      <p class="marquee-kicker"><img src="/assets/logo-mark-light-small.png" alt="" width="34" height="24">Carrier Labs &middot; {n_open} ready today</p>
      <h1 id="h-hero">Small apps that do <em>one job</em> well.</h1>
      <p>Rain for the game table, a clean way out of the subscriptions you forgot,
         a boat check before you leave the dock. {opens} ready in your browser today,
         and more are on the way. Built by
         <a href="https://carrierlabs.org/">Carrier Labs</a>.</p>
      <div class="hero-actions">
        <a class="btn btn-gold" href="#g-browser">See what is ready</a>
        <a class="btn btn-ghost" href="#all">See every app</a>
      </div>
    </div>
    {fan_html}
  </div>
  <a class="marquee-cue" href="#all">Every app<span aria-hidden="true">&#8595;</span></a>
</section>"""


def access_apps(apps):
    """Every app the Apps tier opens, for the list under Carrier Press Access.

    One source: commerce.ACCESS_APPS, the same list each /apps/<slug>/ page reads
    to say Access covers it, so this page and those pages cannot disagree. It
    mirrors the apps that take ACCESS in AppGate src/products.js (minus the
    unpublished ones). An app is listed only while it is on this page and its web
    version runs, so a slug added ahead of its launch stays off until it opens.
    """
    by = {a["slug"]: a for a in apps if a.get("slug")}
    rows = []
    for slug in commerce.ACCESS_APPS:
        a = by.get(slug)
        if not a or shown(a) not in ("live", "browser") or not commerce.for_app(slug).get("web"):
            print("  access list: %s left off (not listed or not open on the web)" % slug)
            continue
        rows.append(a)
    return sorted(rows, key=lambda a: a["name"].lower())


def access_box(apps):
    """Carrier Press Access with what it covers listed underneath (author 2026-11-19).
    The words only repeat what the Gumroad tiers already promise."""
    rows = access_apps(apps)
    items = "".join('<li><a href="/apps/%s/">%s</a></li>' % (e(a["slug"]), e(a["name"])) for a in rows)
    return ('<section class="ap-access" id="access" aria-labelledby="h-access">'
            '<h2 id="h-access">Carrier Press Access</h2>'
            '<p>One membership, %s. The Apps tier opens every app below on the web with one '
            'license key, plus every app added later. Books is the DRM-free ebooks and the '
            'members\' podcast. All Access is both. Cancel any time.</p>'
            '<p class="ap-inc">In the Apps tier &middot; %d apps</p>'
            '<ul>%s</ul>'
            '<p class="ap-join"><a href="%s" target="_blank" rel="noopener">Join on Gumroad</a></p>'
            '</section>'
            % (e(commerce.ACCESS_PRICE), len(rows), items, e(commerce.ACCESS_URL)))


def build():
    # Folded apps (folds.py) are sections of their hosts now, not apps of their own.
    # A concept with no page and no waiting list (slug None) is not listed here:
    # there is nothing to open, buy or join (copy pass 2026-11-21). Its row stays
    # in apps_data.py as the record.
    apps = [a for a in apps_data.LISTED if a.get("slug")]
    n_open = sum(1 for a in apps if shown(a) in ("live", "browser"))
    n_soon = sum(1 for a in apps if shown(a) == "build")

    b = [HEAD]
    b.append(marquee(len(apps), n_open))
    b.append('<section class="wrap" style="padding-top:8px">')

    b.append('<div class="ap-legend" id="all">')
    present = {shown(a) for a in apps}
    for key, (label, cls) in (("browser", apps_data.BADGE["browser"]),
                              ("live", apps_data.BADGE["live"]),
                              ("build", apps_data.BADGE["build"])):
        # Only the kinds on the page: no "On the App Store" key with nothing on it.
        if key not in present:
            continue
        b.append('<span class="k"><span class="dot dot-%s"></span>%s</span>' % (cls, e(label)))
    b.append("</div>")

    for status, title, desc in apps_data.GROUPS:
        rows = [a for a in apps if shown(a) == status]
        if not rows:
            continue
        count = "%d %s" % (len(rows), "app" if len(rows) == 1 else "apps")
        b.append('<div class="ap-group" id="g-%s"><span class="count">%s</span><h2>%s</h2><p>%s</p></div>'
                 % (status, e(count), e(title), e(desc)))
        b.append('<div class="ap-grid">')
        b.extend(card(a) for a in rows)
        b.append("</div>")

    opens = ("One app is ready in your browser today" if n_open == 1
             else "%d apps are ready in your browser today" % n_open)
    b.append('<p class="ap-foot">%s, and %d more are on the way. '
             '<a href="/labs/">Labs</a> tells the story behind them, starting with '
             '<a href="https://carrierlabs.org/">Cast</a>, which performs a book with a '
             'voice for every character. Every Friday, <a href="/sprout/">Sprout</a> '
             'brings what is new. Questions to '
             '<a href="mailto:%s">%s</a>.</p>' % (opens, n_soon, SUPPORT, SUPPORT))
    if commerce.ACCESS_URL:
        # Below the grid, never the first thing on the tab (author 2026-10-27).
        b.append(access_box(apps))
    if commerce.TIP_URL:
        # Author, 2026-10-18: the tip in more than one place. Never "donate".
        # "No advertising" came out 2026-11-22: Spellbright, listed here, is a
        # free game paid for by ads (author 2026-11-22).
        b.append('<p class="ap-foot"><strong>Support the build.</strong> Made by Carrier '
                 'Labs LLC, with no investors. '
                 '<a href="%s">Leave a tip</a> by Gumroad, PayPal or Ethereum. '
                 'A tip unlocks nothing and is not a tax-deductible donation.</p>'
                 % e(commerce.TIP_URL))
    b.append("</section>")
    b.append(FOOT.format(year=datetime.date.today().year))

    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text("\n".join(b), encoding="utf-8")
    nav.patch(OUT / "index.html")
    print("wrote apps/index.html  --  %d apps, %d open, %d coming soon"
          % (len(apps), n_open, n_soon))


if __name__ == "__main__":
    sys.exit(build())
