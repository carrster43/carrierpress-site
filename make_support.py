#!/usr/bin/env python3
"""
Support pages for the apps, one per app, at /<slug>/.

WHY THIS EXISTS. App Store Connect requires a Support URL and the reviewer
opens it. On 2026-09-14 thirty-six of thirty-eight app repos had a privacy page
on this domain and no support page, so the URL a submission points at was a 404.
The pair looked half-present rather than absent, which is why it survived.

WHY THE CHROME IS NOT THE BOOK CHROME. These pages started life as copies of a
book page, so a landlord looking for help with Schedule E arrived at navigation
reading "Fiction, Classics, Journal, Free Sample". That is the whole of the
problem the author raised, and it is fixed here rather than by moving domains:
the URLs are already inside submitted App Store records, and the obvious move
target is unavailable (carrierventures.com and carrierapps.com both resolve to
Carrier Corporation's nameservers).

So an app page wears the APP as its brand and carries exactly two links, Support
and Privacy. The footer's copyright line names Carrier Labs LLC, the maker the
author chose for app pages on 2026-11-28 (until then it named Jeffrey L. Carrier,
the App Store SELLER NAME on these apps, which the Contact line's "published by"
still does), and the footer links to the imprint rather than leading with it.
The stylesheet is shared and unmodified: styles.css is hand-edited and belongs
to the book side, and a utility page is not a reason to add rules to it.

BODIES ARE NOT GENERATED. Each app's prose lives in support_bodies/<slug>.html
and is written from that app's own repo. A support page assembled from a
template would be an empty website under guideline 2.1, which is worse than no
page at all because it looks like an answer.

THE DATE IS PINNED, NOT DERIVED FROM TODAY. This script used to pass
`datetime.date.today()` into the template, so every run re-dated all thirty-eight
pages whether or not a word of their copy had changed. Running the generator is
not a review, and App Review opens these pages. make_privacy.py had already
written the rule down and obeyed it; this file had not, and nothing noticed
because a changed date looks like noise in a diff.

The consequence worth keeping: `python3 make_support.py` is now reproducible.
A clean checkout regenerates byte for byte, so `git diff --exit-code` after a
build is a check that can be run in CI and mean something.

    python3 make_support.py            # all bodies present
    python3 make_support.py doorstop   # one
"""
import html, pathlib, sys, datetime, re

import check_links
import folds
import make_app_og
import page_ld

DOMAIN = "carrierpress.com"
BODIES = pathlib.Path("support_bodies")

UPDATED = "15 September 2026"
# The day the batch of thirty-eight bodies was written. NOT today's date: a
# "last updated" line that moves because a script ran is a false statement about
# when a page was last reviewed, and these are the URLs App Review opens. Same
# rule, and the same reasoning, as make_privacy.py.
#
# ⚠️ WHEN A BODY CHANGES, BUMP ITS DATE HERE IN THE SAME COMMIT. That is the
# cost of pinning: the date is now a claim somebody has to make on purpose
# rather than one the clock makes for them. An unbumped date after a real
# rewrite is the opposite error to the one this replaced, and just as wrong.
UPDATED_OVERRIDE = {
    # The web paywall, 2026-11-05: the 7 web apps open only with a key. Later
    # entries of these keys in this dict are set to the same date below.
    # Boat Ready rewritten 2026-10-02 against the upgraded app (R2 H2): CFR
    # sources, 40 ft third band, over-65 tonnage, gear dates, no "always".
    # Boat Ready updated 2026-10-03 (upgrade R3 M2): an expiry date for each
    # extinguisher.
    # Endorsed support written 2026-11-01 from the Endorsed repo at 589e150.
    "endorsed": "18 November 2026",
    # Boat Ready rewritten 2026-11-04 for the web launch: the subscription, how
    # to cancel, what happens when it ends, the data in a browser, zones.
    "boatready": "5 November 2026",
    # Renamed from Ledger for One on 2026-09-18, which rewrote the body.
    # Beta notice added 2026-12-07. The body is unchanged; the banner is new.
    "soleledger": "7 December 2026",
    # Canceled rewritten and Cast added on 2026-09-24. Quiet rewritten the same
    # day to say what holds on iPhone and where the purchase starts.
    # Canceled updated 2026-10-02 (R2 M3): multi-file import, Seen once,
    # Not a subscription, Track as yearly, no "every recurring charge".
    # Canceled updated 2026-10-03 (upgrade R4 H1): counted regular payments
    # are stored and erased with the rest.
    # Canceled updated 2026-11-04: the web version said plainly (where a key and
    # a list live, how to test the promise, refunds not pointed only at Apple).
    "cancelled": "5 November 2026",
    # Cast updated 2026-10-02 (upgrade R1): no Stop, chapters, scrubbing, speed,
    # sleep timer, lock screen, PARTLY CAST, five stored items not two.
    # Cast rewritten 2026-10-05: natural voices and the narrator, adding your
    # own books, per-book purchases, the Your own books subscription, no music.
    "cast": "5 November 2026",
    # Home Rule updated 2026-10-03 (upgrade R1): real coverage, no trial, no
    # change notices, the subscription as the app sells it, in-app delete.
    # Home Rule 2026-10-03 again: superintendents named for Mississippi's
    # county school districts, matching the listing.
    # Who Serves updated 2026-11-04: who makes it, web subscription and cancelling,
    # city officers as the app now names them.
    # Who Serves 2026-11-22: free with ads on the web, the key turns them off.
    "whoserves": "22 November 2026",
    # Night Watch updated 2026-10-03 (R2 M1): four stored items, not one.
    "nightwatch": "3 October 2026",
    # Quiet updated 2026-10-03: backdating exists (compose date row, Change day).
    "quiet": "3 October 2026",
    # Downpour's support page rewritten 2026-11-04 for the web build: it is web
    # only since 2026-10-16, and the old page was all iPhone and App Store.
    "downpour": "5 November 2026",
    # Channel Marks rewritten 2026-09-29 to match the code: no "free, now and
    # always", Practice as it is now, restore offline and Ask to Buy.
    "channelmarks": "29 September 2026",
    # Conception Zodiac: the web version, its key and its data, 2026-11-04.
    # Conception Zodiac 2026-11-22: free with ads on the web, the key turns them off.
    "conceptionzodiac": "22 November 2026",
    # Spellbright: written 2026-11-22 from Spellbright 356216d for the web launch.
    "spellbright": "22 November 2026",
    # Vet Pocket 2026-11-24 (audience sim R1 H5): the web version first, bought on
    # Gumroad: key, no account, keep a copy, calendar reminders, cancelling and
    # refunds; the Apple subscription and email sign-in scoped to the iPhone app.
    "vetpocket": "24 November 2026",
    # The Binder and Books for One 2026-11-24 (audience sims R1): the web version
    # first, bought on Gumroad: key, no account, keep a copy (Safari's week),
    # restore, refunds; the Apple purchase and email sign-in scoped to the
    # iPhone app. 30 November 2026: ten sections, the Agreements section added.
    "thebinder": "30 November 2026",
    "soleledger": "24 November 2026",
    # FirstDay, Homeroom, Stuck, Pantry, Potluck, Through the Gate 2026-11-24
    # (audience sims R1): the web version first (Gumroad key, no account, keep a
    # copy, cancelling, refunds, Lock and Erase); Apple and email sign-in scoped
    # to the iPhone app. Stuck's tutor claims softened (R1 H1). Downpour: the
    # keyless "look somewhere else" line out, the six scenes named.
    "firstday": "24 November 2026",
    "homeroom": "24 November 2026",
    "stuck": "24 November 2026",
    # Handoff 2026-11-24 (R1 site item): the web version first (key, free invite,
    # recovery code, export needs a key of your own, cancel, Forget vs Leave, the
    # /handoff/verify/ page); the phone-only sign-in and Account check moved under
    # "In the iPhone app".
    "handoff": "30 December 2026",
    "pantry": "24 November 2026",
    "potluck": "24 November 2026",
    "throughthegate": "24 November 2026",
    "downpour": "24 November 2026",
    # Bench: written 2026-11-23 from Bench 1eda159 (Author and Errands desks).
    "bench": "23 November 2026",
    # 2026-11-28 (author decisions): visit counts on the web named where a page
    # said "no analytics"; Who Serves and Conception Zodiac ads "may show";
    # Vet Pocket "does not diagnose" rather than "does not name a condition".
    "channelmarks": "28 November 2026",
    "conceptionzodiac": "28 November 2026",
    "potluck": "28 November 2026",
    "quiet": "28 November 2026",
    "vetpocket": "28 November 2026",
    "whoserves": "28 November 2026",
    # Permit Path rewritten 2026-12-07: folded into Who Serves. These stay
    # written pages. It is not in folds.FOLDED, which would replace them with
    # redirect stubs.
    "permitpath": "7 December 2026",
}

# Flare's support page is copied from the Flare repo (site/flare/index.html at
# c2e27df, 8 December 2026) and is not assembled from support_bodies/flare.html.
# The published page points Privacy at /flare/privacy-ios/ and describes the
# iPhone app. Rebuilding it here would put the 15 September 2026 article back
# and link Privacy at /flare/privacy/. The body stays as the record of that
# older article. Same idea as make_privacy.py's PROTECTED set: a hand-published
# page is refused, even when this script is asked for that slug alone.
HAND_PUBLISHED = {"flare"}

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} support</title>
<meta name="description" content="{blurb}">
<link rel="canonical" href="https://{domain}/{slug}/">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{name}">
<meta property="og:title" content="{name} support">
<meta property="og:description" content="{blurb}">
<meta property="og:url" content="https://{domain}/{slug}/">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="stylesheet" href="/styles.css">
<style>
/* Scoped here. styles.css is hand edited, shared with the book side of the
   domain, and has no general prose rules; a utility page is not a reason to
   add global ones. */
.policy h2{{font-size:1.22rem;font-weight:600;letter-spacing:-.01em;margin:38px 0 12px}}
.policy h3{{font-size:1.02rem;font-weight:600;margin:24px 0 8px}}
.policy p{{margin:0 0 14px;line-height:1.62}}
.policy ul{{margin:0 0 14px;padding-left:1.1rem}}
.policy li{{margin:0 0 10px;line-height:1.62}}
.policy .updated{{color:var(--ink-soft);font-size:.95rem;margin-bottom:26px}}
.policy .lede{{font-size:1.06rem}}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-in">
    <a class="brand" href="/{slug}/">
      <img class="mark-dark" src="/assets/logo-mark-small.png" alt="" width="34" height="24">
      <img class="mark-light" src="/assets/logo-mark-light-small.png" alt="" width="34" height="24">
      <span>{name}</span>
    </a>
    <nav class="nav" aria-label="Main">
      <a class="nav-cta" href="/{slug}/">Support</a>{privacy_nav}{terms_nav}
    </nav>
  </div>
</header>
<main id="main">
<section><div class="wrap wrap-narrow">

<div class="sec-head">
  <p class="eyebrow">{name}</p>
  <h1>{name} support</h1>
</div>

<div class="policy">

<p class="updated">Last updated {updated}.</p>

"""

TAIL = """
<h2>Contact</h2>

<p><a href="mailto:support@{domain}">support@{domain}</a></p>

<p>Every message is read and answered, so a reply may take a few days.</p>

<p>{name} is published by Carrier Labs LLC.</p>

</div>

</div></section>
</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="colophon">
      <span>&copy; {year} Carrier Labs LLC. All rights reserved.</span>
      <span>{privacy_foot}{terms_foot}<a href="/">Carrier Press</a></span>
    </div>
  </div>
</footer>
</body>
</html>
"""


def build(slug):
    # A folded app (folds.py) is a section of its host now: its support URL,
    # which sits in App Store Connect records, becomes a noindex stub to the
    # host's support page. Its body stays in support_bodies/ as the record.
    if slug in HAND_PUBLISHED:
        out = pathlib.Path(slug) / "index.html"
        if not out.exists():
            return None, f"{slug}: hand-published support page is missing at {out}"
        return out, None
    if slug in folds.FOLDED:
        out = pathlib.Path(slug) / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(folds.stub(slug, f"/{folds.host(slug)}/", "support"), encoding="utf-8")
        return out, None
    src = BODIES / f"{slug}.html"
    if not src.exists():
        return None, f"no body at {src}"
    raw = src.read_text(encoding="utf-8")
    m = re.match(r"<!--\s*name:\s*(.+?)\s*\|\s*blurb:\s*(.+?)\s*-->\s*", raw, re.S)
    if not m:
        return None, f"{slug}: body must begin <!-- name: X | blurb: Y -->"
    name, blurb = m.group(1).strip(), m.group(2).strip()
    body = raw[m.end():].strip()
    if len(blurb) > 200:
        return None, f"{slug}: blurb is {len(blurb)} chars, keep it under 200"
    # Four apps have no privacy page on this domain yet. Linking one anyway
    # would put a 404 on a support page, which is the guideline 2.1 defect these
    # pages exist to close. The link appears only when the file does.
    has_privacy = (pathlib.Path(slug) / "privacy" / "index.html").exists()
    privacy_nav = f'\n      <a href="/{slug}/privacy/">Privacy</a>' if has_privacy else ""
    privacy_foot = f'<a href="/{slug}/privacy/">Privacy</a> &middot; ' if has_privacy else ""
    # Terms appear only when that app's terms page exists, same existence guard
    # as Privacy. A dead link on a support page App Review opens is the defect
    # these pages exist to close.
    # The support page describes the browser version when a web terms page
    # exists, so Terms points there. /<slug>/terms/ stays the iPhone URL the
    # app opens.
    terms_web = pathlib.Path(slug) / "terms" / "web" / "index.html"
    terms_page = pathlib.Path(slug) / "terms" / "index.html"
    if terms_web.exists():
        terms_href = f"/{slug}/terms/web/"
    elif terms_page.exists():
        terms_href = f"/{slug}/terms/"
    else:
        terms_href = ""
    terms_nav = f'\n      <a href="{terms_href}">Terms</a>' if terms_href else ""
    terms_foot = f'<a href="{terms_href}">Terms</a> &middot; ' if terms_href else ""
    # ⚠️ Check EVERY site-relative link the body contains, not just this app's
    # own privacy page. The first version of this guard asked only "does
    # /<slug>/privacy/ exist", and a body that hardcoded ANOTHER app's path
    # sailed through it: Sole Ledger's body still pointed at /ledgerforone/
    # after the rename deleted that directory, which is a 404 on a live support
    # page, the exact defect these pages exist to close. A guard that only
    # covers the case you were thinking of is how the second one ships.
    for href in re.findall(r'href="(/[^"#?]*)"', body):
        target = href.strip("/")
        if not target:
            continue
        # Web apps are served by the gate (AppGate), never by Pages, so a
        # /<slug>/app/ link is real even though no file sits here. That used
        # to exempt only this page's own app. Permit Path's page points at
        # Who Serves' app, the same kind of URL, and check_links.GATED already
        # allows every gated path. Use that list so the two checks agree.
        if (target.startswith(check_links.GATED)
                or target == f"{slug}/app" or target.startswith(f"{slug}/app/")):
            continue
        if not (pathlib.Path(target).exists() or pathlib.Path(target, "index.html").exists()):
            return None, f"{slug}: body links to {href}, which does not exist"
    # Books for One is on sale in the browser and still in beta (2026-12-07).
    # The sentence is fixed; the address is a link but the words stay exact.
    banner = ""
    if slug == "soleledger":
        banner = (
            '<style>.beta-banner{background:#fff8e6;color:#151a33;border:2px solid #c9992a;'
            'border-radius:8px;padding:14px 16px;margin:0 0 22px;font-family:var(--sans);'
            'font-size:15px;line-height:1.55;max-width:68ch}.beta-banner a{color:#151a33;font-weight:700}</style>\n'
            '<p class="beta-banner" role="note">Early access. Books for One is in beta on the web. '
            'It gives estimates to help you plan, not tax advice, so check the figures with a tax '
            'professional before you file. We are still checking and improving it. Found a problem? '
            'Write to <a href="mailto:support@carrierpress.com">support@carrierpress.com</a>.</p>\n'
        )
    page = (HEAD.format(name=html.escape(name), blurb=html.escape(blurb),
                        slug=slug, domain=DOMAIN, privacy_nav=privacy_nav,
                        terms_nav=terms_nav,
                        og=make_app_og.card_url(slug, DOMAIN),
                        updated=UPDATED_OVERRIDE.get(slug, UPDATED))
            + banner
            + body + "\n"
            + TAIL.format(name=html.escape(name), slug=slug, domain=DOMAIN,
                          privacy_foot=privacy_foot, terms_foot=terms_foot,
                          year=datetime.date.today().year))
    out = pathlib.Path(slug) / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return out, None


if __name__ == "__main__":
    slugs = sys.argv[1:] or sorted(p.stem for p in BODIES.glob("*.html"))
    ok, bad = 0, []
    for s in slugs:
        out, err = build(s)
        if err:
            bad.append(err)
        elif s in HAND_PUBLISHED:
            ok += 1
            print(f"  kept   {out} (hand-published; not regenerated)")
        else:
            ok += 1
            page_ld.patch(out)   # head-only search metadata (2026-11-20)
            print(f"  {out}")
    print(f"{ok} page(s) written")
    for b in bad:
        print(f"  SKIPPED  {b}")
    sys.exit(1 if bad and not ok else 0)
