#!/usr/bin/env python3
"""
One landing page per app, at /apps/<slug>/.

    python3 make_app_pages.py

WHY NOT /<slug>/. That URL is the SUPPORT URL inside every App Store Connect
record, and App Review opens it. A sales page with Gumroad buttons there would
put a purchase route outside the App Store on the page Apple reads, which is a
3.1.1 conversation nobody needs. So support stays at /<slug>/, and the page a
stranger lands on to see, try, pre-order or tip lives here.

WHAT A PAGE SHOWS, ALL OF IT FROM DATA:
    apps_data.py  name, blurb, status, price, what the trial gives, what pays
    commerce.py   the web app path and every Gumroad URL
    apps/shots/   whatever make_app_shots.py captured

A button appears only when its URL exists. An app with nothing to sell yet gets
"Tell me when it is out", which is a mailto and needs no form service, no
tracking script and no privacy claim this site cannot back.
"""
import datetime, html, json, pathlib, re, sys

import apps_data
import make_app_og
import who_for
import app_search
import app_proofs
import commerce
import folds
import make_licensing
import nav

DOMAIN = "carrierpress.com"
SUPPORT = "support@carrierpress.com"
OUT = pathlib.Path("apps")
SHOTS = OUT / "shots"
ICONS = OUT / "icons"
# slug -> hero colour, written by make_app_shots.py from each app's own icon.
LOOKS = (json.loads((ICONS / "accents.json").read_text())
         if (ICONS / "accents.json").exists() else {})


def e(x):
    return html.escape(str(x), quote=True)


# Pages the 2026-11-21 copy pass leaves exactly as they were. Plan Finder is
# Medicare copy (CMS marketing rules), so its shared blocks keep the old words.
UNTOUCHED = {"planfinder"}
# No tip ask anywhere on these pages (author 2026-11-22, "remove the holiday bar
# and tip from the Plan Finder page"): it is licensed to Medicare agencies, and a
# tip ask is general marketing on a page that must stay inside the CMS rules.
# The season bar is kept off the same page in nav.py NO_SEASON.
# GED Completion and Waitlist joined the same day (author: "remove them from GED
# Completion and Waitlist too"): all three are sold to organisations.
NO_TIP = {"planfinder", "gedcompletion", "waitlist"}
# And no waiting list (author 2026-11-22, "remove the waiting list from those
# three pages too"): a buyer is sent to /licensing/<slug>/ instead.
NO_WAITLIST = NO_TIP

# The closing thread, and no double gap when the waiting list opens the section.
NEXT_CSS = """.lp>.lp-wait:first-child{margin-top:0}
.lp-next{margin:32px 0 0;max-width:70ch;font-family:var(--sans);font-size:15px;line-height:1.6;color:var(--ink-soft)}
.lp-next a{color:var(--ink);text-underline-offset:3px}
"""


HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | Carrier Press</title>
<meta name="description" content="{blurb}">
<link rel="canonical" href="https://{domain}/apps/{slug}/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Carrier Press">
<meta property="og:title" content="{name}">
<meta property="og:description" content="{blurb}">
<meta property="og:url" content="https://{domain}/apps/{slug}/">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="stylesheet" href="/styles.css">
<style>
/* Scoped here for the same reason as /apps/ and /labs/: styles.css belongs to
   the book side. Every colour is an existing token, so dark mode follows. */
.lp{{padding-top:44px}}  /* top only: .wrap owns the side gutter */
/* THE HERO. One colour per app, taken from its own icon by make_app_shots.py
   and darkened there until white text clears 7:1, so it is fixed in both
   themes on purpose: it is the app's colour, not the site's. */
.lp-hero{{--accent:var(--navy);background-color:var(--accent);
  background-image:radial-gradient(120% 110% at 15% 0%,rgba(255,255,255,.16),rgba(255,255,255,0) 60%),
  linear-gradient(180deg,rgba(0,0,0,0),rgba(0,0,0,.28));color:#fff;padding:56px 0 64px}}
.lp-hero-in{{display:grid;grid-template-columns:minmax(0,1fr) 290px;gap:56px;align-items:center}}
.lp-id{{display:flex;gap:16px;align-items:center}}
.lp-icon{{width:72px;height:72px;border-radius:17px;box-shadow:0 10px 26px rgba(0,0,0,.35);flex:0 0 auto}}
.lp-name{{display:block;font-family:var(--sans);font-size:13px;font-weight:700;letter-spacing:.16em;
  text-transform:uppercase;color:rgba(255,255,255,.86)}}
.lp-status{{display:inline-block;margin-top:6px;font-family:var(--sans);font-size:12px;font-weight:600;
  border:1px solid rgba(255,255,255,.45);border-radius:99px;padding:3px 10px;color:#fff}}
.lp-hero h1{{font-family:var(--sans);font-size:clamp(2.2rem,6vw,3.5rem);font-weight:800;line-height:1.04;
  letter-spacing:-.03em;margin:26px 0 16px;color:#fff;text-wrap:balance}}
.lp-blurb{{font-size:1.08rem;line-height:1.6;color:rgba(255,255,255,.9);max-width:56ch;margin:0}}
.lp-cta{{margin:30px 0 0}}
.lp-btn{{font-family:var(--sans);font-size:15px;font-weight:600;text-decoration:none;
  border-radius:6px;padding:13px 20px;border:1.5px solid var(--gold);color:var(--ink);
  display:inline-flex;flex-direction:column;line-height:1.25}}
.lp-btn small{{font-weight:400;font-size:12px;color:var(--muted);margin-top:3px}}
.lp-btn:hover{{border-color:var(--ink)}}
.lp-btn.hero{{background:#fff;color:var(--accent);border:0;font-size:17px;font-weight:700;
  padding:16px 28px;border-radius:10px;box-shadow:0 10px 24px rgba(0,0,0,.25)}}
.lp-btn.hero small{{color:var(--accent);opacity:.75;font-weight:500}}
.lp-btn.hero:hover{{transform:translateY(-1px)}}
.lp-price{{font-family:var(--sans);font-size:15px;font-weight:600;margin:20px 0 0;color:#fff}}
.lp-price span{{display:block;font-weight:400;font-size:13px;color:rgba(255,255,255,.8);margin-top:3px}}
.lp-more{{margin:16px 0 0;font-family:var(--sans);font-size:14px;display:flex;flex-wrap:wrap;gap:6px 22px}}
.lp-more a{{color:#fff;text-underline-offset:3px}}
.lp-more small{{color:rgba(255,255,255,.75)}}
.lp-hero-shot{{line-height:0}}
.lp-hero-shot img{{width:100%;height:auto;aspect-ratio:1290/2796;border-radius:22px;
  box-shadow:0 30px 60px rgba(0,0,0,.4)}}
.lp-h2{{font-family:var(--sans);font-size:11px;font-weight:700;letter-spacing:.16em;
  text-transform:uppercase;color:var(--gold);margin:0 0 14px}}
@media(max-width:820px){{.lp-hero-in{{grid-template-columns:1fr;gap:40px}}
  .lp-hero-shot{{max-width:250px;margin:0 auto}}.lp-hero{{padding:40px 0 48px}}}}
.lp-shots{{display:flex;gap:14px;overflow-x:auto;scroll-snap-type:x mandatory;
  margin:0;padding:0 0 10px;scrollbar-width:thin}}
.lp-shots a{{flex:0 0 auto;scroll-snap-align:start;line-height:0;border-radius:12px;
  border:1px solid var(--line);overflow:hidden}}
.lp-shots img{{width:240px;height:auto;aspect-ratio:1290/2796;display:block}}
.lp-shots figure{{flex:0 0 auto;width:240px;margin:0;scroll-snap-align:start}}
.lp-shots figure a{{display:block}}
.lp-shots figcaption{{font-family:var(--sans);font-size:13px;line-height:1.4;color:var(--muted);margin:8px 2px 0}}
.lp-hero-cap{{font-family:var(--sans);font-size:13px;line-height:1.4;color:rgba(255,255,255,.85);margin:12px 4px 0;text-align:center}}
.lp-fine{{font-family:var(--sans);font-size:12px;color:var(--muted);margin:10px 0 0}}
.lp-who{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin:0 0 8px}}
.lp-who-card{{border:1px solid var(--line);border-radius:10px;padding:16px 18px}}
.lp-who-card h3{{font-family:var(--sans);font-size:15px;margin:0 0 6px}}
.lp-who-card p{{margin:0;font-size:.95rem;color:var(--muted)}}
.lp-soon{{margin:40px 0 0;border:1px dashed var(--line);border-radius:8px;padding:26px;
  color:var(--muted);font-size:.95rem;max-width:62ch}}
.lp-split{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px;margin:40px 0 0}}
.lp-box{{background:var(--paper-2);border:1px solid var(--line);border-radius:5px;padding:20px 22px}}
.lp-box h2{{font-family:var(--sans);font-size:11px;font-weight:700;letter-spacing:.16em;
  text-transform:uppercase;color:var(--gold);margin:0 0 9px}}
.lp-box p{{margin:0;line-height:1.6;font-size:.97rem;color:var(--ink-soft)}}
.lp-tip{{margin:44px 0 0;padding:22px 24px;border-left:3px solid var(--gold);
  background:var(--paper-2);border-radius:4px;max-width:70ch}}
.lp-tip p{{margin:0 0 12px;line-height:1.6}}
.lp-tip p:last-child{{margin:0}}
.lp-tip .fine{{font-size:.86rem;color:var(--muted)}}
.lp-wait{{margin:44px 0 0;padding:24px 26px;border:1px solid var(--line);border-radius:8px;max-width:70ch;
  background:var(--paper-2)}}
.lp-wait p{{margin:0 0 12px;line-height:1.6}}
.lp-wait .fine{{font-size:.86rem;color:var(--muted);margin:14px 0 0}}
.lp-wait label{{display:block;font-family:var(--sans);font-size:13px;font-weight:600;margin:0 0 6px}}
.lp-wait-row{{display:flex;gap:10px;flex-wrap:wrap}}
.lp-wait-row input[type=email]{{flex:1 1 220px;min-width:0;font:inherit;font-size:16px;padding:11px 12px;
  border:1.5px solid var(--line);border-radius:6px;background:var(--paper);color:var(--ink)}}
.lp-wait-row button{{font-family:var(--sans);font-size:15px;font-weight:600;padding:11px 18px;border-radius:6px;
  border:1.5px solid var(--gold);background:var(--gold);color:var(--paper);cursor:pointer}}
.lp-wait-row button:disabled{{opacity:.6;cursor:default}}
.lp-wait-msg{{font-family:var(--sans);font-size:14px;min-height:1.2em;margin:10px 0 0 !important}}
.lp-wait-pre{{font-size:.95rem}}
.lp-foot{{margin:48px 0 0;padding-top:22px;border-top:1px solid var(--line);
  font-family:var(--sans);font-size:13px;display:flex;flex-wrap:wrap;gap:8px 18px}}
.lp-foot a{{color:var(--ink-soft)}}
@media(max-width:520px){{.lp-shots img,.lp-shots figure{{width:190px}}.lp-btn.hero{{width:100%}}}}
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

FOOT = """</section>
</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="colophon">
      <span>&copy; {year} Carrier Labs LLC. All rights reserved.</span>
      <span><a href="/">Carrier Press LLC</a>, Diamondhead, Mississippi.</span>
    </div>
  </div>
</footer>
</body>
</html>
"""


def shot_names(slug):
    folder = SHOTS / slug
    if not folder.is_dir():
        return []
    names = sorted(p.name[:-len("-sm.webp")] for p in folder.glob("*-sm.webp"))
    return [n for n in names if n not in apps_data.HIDDEN_SHOTS.get(slug, ())]


def button(url, label, sub="", primary=False):
    """A button only ever exists with a real URL behind it."""
    if not url:
        return ""
    external = url.startswith("http")
    return ('<a class="lp-btn%s" href="%s"%s>%s%s</a>'
            % (" primary" if primary else "", e(url),
               ' target="_blank" rel="noopener"' if external else "",
               e(label), "<small>%s</small>" % e(sub) if sub else ""))


# Paid web beta notice for the Endorsed hero only (approved 2026-12-07).
# The words are the approved notice, verbatim. No em or en dash.
ENDORSED_BETA_PARAS = (
    "Endorsed is a paid web beta. It is study help for transport licenses, not the official exam, and it does not guarantee a pass.",
    "What works today: 19 study packs and 828 practice questions, each with its source named under the answer, plus a pre-trip practice checklist. We are still expanding and checking the questions. Rules change, so read the source and, where the answer is a state figure, your own state's manual.",
    "Found a problem? Write to support@carrierpress.com and name the pack and the question.",
)
ENDORSED_BETA_CSS = """.lp-beta{margin:0 0 8px;max-width:66ch}
.lp-beta h2{font-family:var(--sans);font-size:1.15rem;font-weight:700;line-height:1.3;margin:0 0 8px;color:#fff}
.lp-beta p{margin:0 0 10px;font-size:15px;line-height:1.55;color:rgba(255,255,255,.92);max-width:66ch}
.lp-beta p:last-child{margin:0}
.lp-beta a{color:#fff;text-underline-offset:3px}
"""


def endorsed_beta():
    for para in ENDORSED_BETA_PARAS:
        for bad in ("—", "–", "&mdash;", "&ndash;"):
            if bad in para:
                raise SystemExit("endorsed beta notice has a dash")
    body = "".join("<p>%s</p>" % e(p) for p in ENDORSED_BETA_PARAS)
    body = body.replace(
        e("support@carrierpress.com"),
        '<a href="mailto:support@carrierpress.com">support@carrierpress.com</a>',
        1)
    return '<div class="lp-beta"><h2>Paid web beta</h2>%s</div>' % body


def hero_button(url, label, sub=""):
    """The single white button in the hero."""
    external = url.startswith("http")
    return ('<a class="lp-btn hero" href="%s"%s>%s%s</a>'
            % (e(url), ' target="_blank" rel="noopener"' if external else "",
               e(label), "<small>%s</small>" % e(sub) if sub else ""))


def gate_form(slug):
    """The paywall itself: assets/appgate.js sends the key to the server gate."""
    if slug == "conceptionzodiac":
        # Held copy: the new web build does not check or send a pasted key.
        # The paste field is gone so this page does not keep sending keys.
        # Remove my key stays. It clears this app's cookie and unlock notes, and
        # leaves the shared carrierPressLicense record, which may belong to another app.
        return ('<style>.gate-bought{color:#fff;font-size:14px;font-weight:600;margin:0 0 8px}'
                '.gate-bought-note{color:rgba(255,255,255,.9);font-size:14px;line-height:1.5;margin:10px 0 0}</style>'
                '<div class="gate" id="gate" data-slug="conceptionzodiac" data-forget-only="1">'
                '<p class="gate-bought">Already bought a key?</p>'
                '<div class="gate-open"><a href="/conceptionzodiac/app/">Open the app</a>'
                '<button type="button" class="gate-forget">Remove my key from this browser</button></div>'
                '<p class="gate-bought-note">A key from an earlier purchase is not needed. '
                'The app shows every result without it. Pasting a key does not change what you can see, '
                'and the app does not check it or send it.</p>'
                '<p class="gate-note" role="status"></p></div>'
                '<script src="/assets/appgate.js" defer></script>')
    return ('<div class="gate" id="gate" data-slug="%s">'
            '<form novalidate><label for="gate-key">Already have a key?</label>'
            '<div class="gate-row"><input id="gate-key" name="key" autocomplete="off" spellcheck="false" '
            'placeholder="Paste your license key"><button type="submit">Open the app</button></div>'
            '<small>It is on your Gumroad receipt email.</small></form>'
            '<div class="gate-open" hidden><a href="/%s/app/">Open the app</a>'
            '<button type="button" class="gate-forget">Remove my key from this browser</button></div>'
            '<p class="gate-note" role="status"></p></div>'
            '<script src="/assets/appgate.js" defer></script>' % (e(slug), e(slug)))


# Handoff (2026-11-20): the invited parent's way in, and the way back in from
# another browser. Neither needs a key (author "A, creator covers"): the gate
# answers POST /__gate/handoff/join {code, name} and /__gate/handoff/recover
# {recoveryCode} with {ok, recoveryCode?, reason, message} and sets an
# HttpOnly party cookie (Handoff docs/WEB_API.md). assets/handoff-join.js does
# the posting; with scripts off the join panel stays hidden and the page says
# so. Loaded on /apps/handoff/ only.
PARTY_CSS = """<style>
.hj{margin:22px 0 0;max-width:460px;font-family:var(--sans);color:#fff}
.hj-join{padding:16px 16px 14px;border:1px solid rgba(255,255,255,.7);border-radius:10px;margin:22px 0 0}
.hj h2{font-family:var(--sans);font-size:19px;font-weight:700;line-height:1.3;margin:0 0 6px;color:#fff}
.hj p{margin:0 0 10px;font-size:14px;line-height:1.5;color:rgba(255,255,255,.92)}
.hj label{display:block;font-size:14px;font-weight:600;margin:0 0 6px}
.hj-row{display:flex;gap:8px;flex-wrap:wrap}
.hj input{flex:1 1 200px;min-width:0;padding:11px 12px;border:1px solid rgba(255,255,255,.7);border-radius:8px;font-size:15px;background:#fff;color:#111}
.hj button,.hj a.hj-go{padding:11px 16px;border-radius:8px;border:1px solid #fff;background:transparent;color:#fff;font:inherit;font-size:15px;font-weight:600;cursor:pointer;text-decoration:none;display:inline-block}
.hj a.hj-go{background:#fff;color:var(--accent)}
.hj button:disabled{opacity:.6;cursor:wait}
.hj-note{min-height:1.3em;margin:8px 0 0!important;font-size:14px}
.hj-note.bad{font-weight:600}
.hj-code{display:block;margin:8px 0 10px;padding:10px 12px;border-radius:8px;background:#fff;color:#111;font:15px/1.4 ui-monospace,Menlo,Consolas,monospace;overflow-wrap:anywhere;user-select:all}
.hj-done .hj-row{margin-top:10px}
.hj-back{margin-top:18px;padding-top:14px;border-top:1px solid rgba(255,255,255,.35)}
.hj-back label{font-weight:400}
</style>"""


def party_join():
    """The join panel (shown only with ?join=CODE) goes above the buy button;
    the recovery form sits under the key form, always."""
    return ('<div class="hj hj-join" id="hj-join" hidden aria-labelledby="hj-title">'
            '<h2 id="hj-title" tabindex="-1">You have been invited to a Handoff record</h2>'
            '<p>The other parent started it and their key covers it. You pay nothing to read it and add to it, '
            'and you need no account and no email address. A key of your own is needed only to export the record.</p>'
            '<form id="hj-join-form" novalidate><label for="hj-name">Your name, as the other parent will see it</label>'
            '<div class="hj-row"><input id="hj-name" name="name" autocomplete="name" maxlength="60" required>'
            '<button type="submit">Join</button></div>'
            '<p class="hj-note" role="status"></p></form>'
            '<div class="hj-done" hidden><p><strong>Your recovery code.</strong> Save this, it is the only way back '
            'into the record from another browser. It is shown once, and nobody can show it to you again. '
            'Anyone holding it can write in the record as you, so keep it private.</p>'
            '<code class="hj-code"></code>'
            '<div class="hj-row"><button type="button" class="hj-save">Download it as a .txt file</button>'
            '<a class="hj-go" href="/handoff/app/">Open Handoff</a></div></div>'
            '</div>')


def party_back():
    return ('<div class="hj hj-back" id="hj-back">'
            '<form id="hj-back-form" novalidate><label for="hj-recovery">Coming back in a new browser? '
            'Enter your recovery code</label>'
            '<div class="hj-row"><input id="hj-recovery" name="recoveryCode" autocomplete="off" spellcheck="false">'
            '<button type="submit">Come back in</button></div>'
            '<p class="hj-note" role="status"></p></form>'
            '<p class="hj-open" hidden><a class="hj-go" href="/handoff/app/">Open Handoff</a></p>'
            '<noscript><p>Joining and coming back need JavaScript on in this browser.</p></noscript>'
            '</div><script src="/assets/handoff-join.js" defer></script>')


def text_link(url, label, sub=""):
    """Everything that did not win the hero button: present, but quiet."""
    external = url.startswith("http")
    return ('<span><a href="%s"%s>%s</a>%s</span>'
            % (e(url), ' target="_blank" rel="noopener"' if external else "",
               e(label), " <small>%s</small>" % e(sub) if sub else ""))


def price_line(app):
    if not app.get("price"):
        if app["status"] == "design":
            return ("Not priced yet", "It is not built, so naming a number would be guessing.")
        return ("Not priced yet", "The price is set when it reaches the App Store.")
    if app.get("tag"):
        return (app["price"], app["tag"])
    tag = {"sub": "In the App Store app: a free trial, then the subscription.",
           "once": "One payment. Never a subscription.",
           "b2b": "Free to the person using it. The organisation pays."}.get(app["shape"], "")
    return (app["price"], tag)


# Permit Path's checklists are in the Who Serves web app (the published bundle
# shows them after a lookup). One status, not "Coming soon".
MOVED_INTO = {"permitpath": ("/apps/whoserves/", "Moved into Who Serves")}

# Books for One beta line, fixed wording (2026-12-07). The address is linked;
# the visible words are this sentence.
BETA_BANNER = (
    '<style>.beta-banner{background:#fff8e6;color:#151a33;border:2px solid #c9992a;'
    'border-radius:8px;padding:14px 16px;margin:18px 0 0;font-family:var(--sans);'
    'font-size:15px;line-height:1.55;max-width:68ch}.beta-banner a{color:#151a33;font-weight:700}</style>'
    '<p class="beta-banner" role="note">Early access. Books for One is in beta on the web. '
    'It gives estimates to help you plan, not tax advice, so check the figures with a tax '
    'professional before you file. We are still checking and improving it. Found a problem? '
    'Write to <a href="mailto:support@carrierpress.com">support@carrierpress.com</a>.</p>'
)


def wants_waitlist(app, c):
    """Every app not yet out gets the list. Web-only Downpour is out already.
    A folded app (Perimeter) has nothing of its own left to launch.
    Permit Path has moved; there is no launch left to wait for."""
    return (app["status"] != "live" and not c.get("web_only")
            and app["slug"] not in folds.FOLDED and app["slug"] not in NO_WAITLIST
            and app["slug"] not in MOVED_INTO)


def founding_terms(app, pre):
    """The one sentence that says what founding access costs and what comes back."""
    if app["slug"] in folds.FOLDED:
        # Perimeter (author 2026-11-17): its founding access stays on sale and
        # opens the host, Flare, including the section Perimeter became. The
        # year runs from the day that section opens (AppGate yearFrom), and the
        # refund promise is kept for that section.
        return ('<a href="%s" target="_blank" rel="noopener">Founding access</a> is %s once, paid now. '
                'It opens %s, including its Perimenopause section, for its first year from the day '
                'that section launches, and if it never launches you get the %s back in full.'
                % (e(pre), e(commerce.PRESALE_PRICE), e(folds.host_name(app["slug"])),
                   e(commerce.PRESALE_PRICE)))
    return ('<a href="%s" target="_blank" rel="noopener">Founding access</a> is %s once, paid now. '
            'It unlocks the web version%s the day %s launches, and if %s never launches '
            'you get the %s back in full.'
            % (e(pre), e(commerce.PRESALE_PRICE),
               " for its first year" if app["shape"] == "sub" else "",
               e(app["name"]), e(app["name"]), e(commerce.PRESALE_PRICE)))


def waitlist_block(app, pre):
    """
    The MailerLite form. Plain HTML that works with scripts off (MailerLite
    answers with its own page); with scripts on it stays on this page and says
    what happened. The email and the app's slug are all it sends.
    """
    founding = ""
    if pre:
        founding = '<p class="lp-wait-pre">Want it the day it opens? %s</p>' % founding_terms(app, pre)
    # An app already open in a browser is waiting only on its iPhone app, so
    # "the day Cleared launches" would read as if nothing could be used today.
    # Same test as the "Tell me when the iPhone app is out" button in page().
    # Copy pass 2026-11-21 (author "Yes"): what the reader has today, then "on
    # its way" said once. The one-message promise is unchanged. Plan Finder
    # (Medicare, out of scope) keeps its old wording byte for byte.
    if app["slug"] in UNTOUCHED:
        heading = "Waiting list"
        lede = "Leave an email and you get one message: the day %s launches. Nothing before it." % e(app["name"])
        help_ask = "Rather help it get finished?"
    elif commerce.for_app(app["slug"]).get("web"):
        heading = "iPhone app waiting list"
        lede = ("Use %s in your browser today. Want it on your iPhone too? Leave an email and "
                "you get one message, the day the iPhone app is out. Nothing before it." % e(app["name"]))
        help_ask = "Want to help it along?"
    else:
        heading = "On the way"
        lede = ("%s is on its way. Leave an email and you get one message, the day it opens. "
                "Nothing before it." % e(app["name"]))
        help_ask = "Want to help it along?"
    out = WAITLIST.format(heading=heading, lede=lede, slug=e(app["slug"]),
                           action=e(commerce.WAITLIST_ACTION), founding=founding,
                           tip=('<p class="lp-wait-pre">%s '
                                '<a href="%s">Support the build</a> '
                                'by Gumroad, PayPal or Ethereum.</p>' % (help_ask, e(commerce.TIP_URL)))
                           if commerce.TIP_URL and app["slug"] not in NO_TIP else "")
    # House style: no ellipsis in the status line the reader sees on submit.
    if app["slug"] not in UNTOUCHED:
        out = out.replace("'Adding you...'", "'Adding you to the list.'")
    return out


WAITLIST = """<section id="waitlist" class="lp-wait" aria-labelledby="h-wait">
<h2 class="lp-h2" id="h-wait">{heading}</h2>
<p>{lede}</p>
<form class="lp-wait-form" action="{action}" method="post">
<label for="wl-email">Email address</label>
<div class="lp-wait-row"><input id="wl-email" type="email" name="fields[email]" required autocomplete="email" placeholder="you@example.com">
<input type="hidden" name="fields[app]" value="{slug}">
<input type="hidden" name="ml-submit" value="1"><input type="hidden" name="anticsrf" value="true">
<button type="submit">Join the waiting list</button></div>
<p class="lp-wait-msg" role="status" aria-live="polite"></p>
</form>
{founding}
{tip}
<p class="fine">The list is kept by MailerLite, the mailing service Carrier Press uses. It holds your
email and the name of this app, nothing else. One click unsubscribes you.</p>
</section>
<script>
(function(){{var f=document.querySelector('.lp-wait-form');if(!f||!window.fetch)return;
f.addEventListener('submit',function(ev){{ev.preventDefault();var m=f.querySelector('.lp-wait-msg'),b=f.querySelector('button');
b.disabled=true;m.textContent='Adding you...';
fetch(f.action,{{method:'POST',body:new FormData(f)}}).then(function(r){{return r.json()}}).then(function(j){{
if(j&&j.success){{m.textContent='You are on the list. Check your inbox to confirm.';f.querySelector('input[type=email]').value='';}}
else{{m.textContent='That did not go through. Check the address and try again.';b.disabled=false;}}
}}).catch(function(){{m.textContent='That did not go through. Please try again in a moment.';b.disabled=false;}});}});}})();
</script>
"""


SUB_BTN_CSS = """.lp-cta{display:flex;flex-wrap:wrap;gap:12px;align-items:stretch}
.lp-btn.sub{background:transparent;color:#fff;border:1.5px solid rgba(255,255,255,.85);font-size:17px;
  font-weight:700;padding:16px 28px;border-radius:10px}
.lp-btn.sub small{color:rgba(255,255,255,.85);font-weight:500}
.lp-btn.sub:hover{background:rgba(255,255,255,.12);border-color:#fff}
.lp-faq{margin:44px 0 0;max-width:70ch}
.lp-faq h3{font-family:var(--sans);font-size:1.02rem;font-weight:700;margin:22px 0 6px;color:var(--ink)}
.lp-faq p{margin:0;line-height:1.62;color:var(--ink-soft)}
@media(max-width:520px){.lp-btn.sub{width:100%}}
"""


# Search copy length guard (2026-11-25). Four different things can write the
# <title> and the meta description of an app page, and until today only ONE of
# them checked the length:
#   1. app_gate_copy.COPY[slug]["seo_desc"] overwrites seo["desc"] (line ~341
#      of that file). Unchecked: Boat Ready 168, Endorsed 184, Who Serves 169.
#   2. apps_data `seo=` title and desc, via seo_head. Unchecked: Who Serves 75.
#   3. app_search.SEARCH with desc None, which keeps the blurb. The comment
#      said "already short enough"; Handoff's blurb was 387 characters.
#   4. No entry at all, which also keeps the blurb. Plan Finder, 184.
# Only path 3 with an explicit desc was asserted, which is why it was the only
# one with nothing wrong in it. This checks the rendered head instead, so it
# does not matter which path wrote it. Lengths are measured after unescaping,
# because Google counts the apostrophe in "Child&#x27;s", not the six
# characters that encode it.
SEO_TITLE_MAX, SEO_DESC_MAX = 65, 155

# The one documented exemption. Medicare copy is on hold (app_search.py), so
# Plan Finder keeps shipping its 184-character blurb as its snippet until the
# author shortens it. Remove this the day that copy is cleared.
SEO_LENGTH_EXEMPT = {"planfinder"}


def check_head_lengths(slug, head):
    """Fail the build on a title or description that search engines will cut."""
    import re, html as _html
    if slug in SEO_LENGTH_EXEMPT:
        return
    t = re.search(r"<title>([^<]*)</title>", head)
    d = re.search(r'<meta name="description" content="([^"]*)"', head)
    if t:
        n = len(_html.unescape(t.group(1)))
        assert n <= SEO_TITLE_MAX, "%s: title %d chars, over %d: %r" % (
            slug, n, SEO_TITLE_MAX, t.group(1))
    if d:
        n = len(_html.unescape(d.group(1)))
        assert n <= SEO_DESC_MAX, "%s: description %d chars, over %d: %r" % (
            slug, n, SEO_DESC_MAX, d.group(1))


def seo_head(head, seo):
    """Search copy for a landing page: its own title, description and og card
    title, an FAQPage block, and the CSS for the subscribe button and the FAQ.
    Pages without `seo` in apps_data are untouched."""
    import re
    t, d = e(seo["title"]), e(seo["desc"])
    head = re.sub(r"<title>[^<]*</title>", lambda m: "<title>%s</title>" % t, head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + d, head, count=1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*',
                  lambda m: m.group(1) + t.rsplit(" | ", 1)[0], head, count=1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + d, head, count=1)
    head = head.replace("</style>", SUB_BTN_CSS + "</style>", 1)
    if seo.get("faq"):
        ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": a}}
                             for q, a in seo["faq"]]}
        head = head.replace("</head>", '<script type="application/ld+json">%s</script>\n</head>'
                            % json.dumps(ld, ensure_ascii=False), 1)
    return head


def search_head(head, title, desc):
    """Search title and snippet from app_search.py: the <head> only, unlike
    seo_head, which also turns on the subscribe button CSS. desc None keeps the
    blurb. Lengths are asserted so an over-long entry fails the build."""
    import re
    assert len(title) <= 65, "app_search title over 65: %r" % title
    assert desc is None or len(desc) <= 155, "app_search desc over 155: %r" % desc
    t = e(title)
    head = re.sub(r"<title>[^<]*</title>", lambda m: "<title>%s</title>" % t, head, count=1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*',
                  lambda m: m.group(1) + t.rsplit(" | ", 1)[0], head, count=1)
    if desc:
        d = e(desc)
        head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + d, head, count=1)
        head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + d, head, count=1)
    return head


# schema.org applicationCategory per app (weekly Google review 2026-11-20).
# A best-fit label from the app's own blurb; unlisted apps fall back to Utilities.
APP_CATEGORY = {
    "boatready": "ReferenceApplication", "conceptionzodiac": "LifestyleApplication",
    "downpour": "GameApplication", "planfinder": "HealthApplication",
    "throughthegate": "BusinessApplication", "whoserves": "ReferenceApplication",
    "flare": "HealthApplication", "soleledger": "FinanceApplication",
    "papertrail": "FinanceApplication", "vetpocket": "LifestyleApplication",
    "threshold": "UtilitiesApplication", "firstday": "EducationalApplication",
    "pillproof": "HealthApplication", "thebinder": "UtilitiesApplication",
    "stuck": "EducationalApplication", "errand": "UtilitiesApplication",
    "quiet": "LifestyleApplication", "pantry": "LifestyleApplication",
    "potluck": "SocialNetworkingApplication", "fluenthour": "EducationalApplication",
    "handoff": "LifestyleApplication", "tradedesk": "BusinessApplication",
    "cancelled": "FinanceApplication", "homeroom": "EducationalApplication",
    "waitlist": "HealthApplication", "permitpath": "BusinessApplication",
    "gedcompletion": "EducationalApplication", "crosscheck": "FinanceApplication",
    "cast": "EntertainmentApplication", "endorsed": "EducationalApplication",
    "bench": "BusinessApplication", "spellbright": "GameApplication",
}


def offer_ld(slug, c):
    """The Offer for an app's landing page, or None.

    AUTHOR RULE 2026-11-20 (commit 9712008d) WAS: no Offer at all, because
    "Google would read it as a claim". That rule is kept, and this is the reason
    it now admits a narrow case: a claim is only a problem when it is false. An
    Offer goes out ONLY when commerce.WEB says the app is BOTH deployed (`web`)
    AND purchasable right now (`buy` + `buy_price`) -- 27 of 46 on 2026-11-23.
    An app that is `build` or `design`, or deployed with no way to pay, still
    gets no Offer, because for those the claim would be false.

    `status` is NOT the test and must never become it: it tracks the App Store,
    where nothing is live, while these apps have sold on the web since
    2026-10-28. Reading `status` here would suppress every true Offer.

    PRICE is the lowest figure in `buy_price`, which is the entry price: the
    monthly of a monthly-or-yearly pair, the one payment of a one-off. For an
    ad-supported app the app itself is free to open and the Gumroad product only
    removes the ads, so the price is 0 and the $2.99 is not the price of entry.
    """
    if slug == "conceptionzodiac" and c.get("web"):
        return {"@type": "Offer", "price": "0", "priceCurrency": "USD",
                "availability": "https://schema.org/InStock",
                "url": "https://%s/apps/%s/" % (DOMAIN, slug)}
    if not (c.get("web") and c.get("buy") and c.get("buy_price")):
        return None
    if slug in apps_data.AD_SUPPORTED:
        price = "0"
    else:
        figures = [float(x) for x in re.findall(r"\$(\d+(?:\.\d{2})?)", c["buy_price"])]
        if not figures:
            return None
        price = ("%.2f" % min(figures)).rstrip("0").rstrip(".")
    return {"@type": "Offer", "price": price, "priceCurrency": "USD",
            "availability": "https://schema.org/InStock",
            "url": "https://%s/apps/%s/" % (DOMAIN, slug)}


def app_ld(app, og, c):
    """SoftwareApplication JSON-LD for a landing page, built only from fields the
    page already shows. No rating, ever: there are none to report, and Google
    would read one as a claim. For Offer, see offer_ld.
    operatingSystem is "Web" only when the app really runs in a browser now."""
    ld = {"@context": "https://schema.org", "@type": "SoftwareApplication",
          "name": app["name"], "description": app["blurb"],
          "url": "https://%s/apps/%s/" % (DOMAIN, app["slug"]), "image": og,
          "applicationCategory": APP_CATEGORY.get(app["slug"], "UtilitiesApplication"),
          "publisher": {"@type": "Organization", "name": "Carrier Press",
                        "url": "https://%s/" % DOMAIN}}
    if c.get("web"):
        ld["operatingSystem"] = "Web"
    offer = offer_ld(app["slug"], c)
    if offer:
        ld["offers"] = offer
    return '<script type="application/ld+json">%s</script>\n</head>' % json.dumps(ld, ensure_ascii=False)


# An app that also has readable pages on this site, as slug -> (href, link text,
# one line of context). It exists so those pages are reachable from somewhere
# established: /officials/ is linked from its own 56 state pages and from the
# sitemap, and from nothing else, which is a section with no way in. Add a row
# only when the pages genuinely exist; a dead companion link is worse than none.
COMPANION = {
    "whoserves": ("/officials/", "Who represents you, state by state",
                  "Every statewide office, senator and House member, one page per state, "
                  "with the source behind each name. The app narrows the same thing to a "
                  "single address."),
}


def faq_block(faq):
    """The visible FAQ. FAQPage markup must match what the page shows, so the
    JSON-LD in the head and this block are both read from the same list."""
    out = ['<section class="lp-faq" aria-labelledby="h-faq"><h2 class="lp-h2" id="h-faq">Questions</h2>']
    for q, a in faq:
        out.append("<h3>%s</h3><p>%s</p>" % (e(q), e(a)))
    out.append("</section>")
    return "".join(out)


def page(app):
    slug = app["slug"]
    c = commerce.for_app(slug)
    # A folded app with a kept page (Perimeter): its own screenshots show an app
    # that no longer exists as such, so none are shown, and it points at its host.
    folded = slug in folds.FOLDED
    host = folds.host(slug) if folded else None
    # The chip says where the app IS. The hero button already says what to do,
    # so a chip reading "Open in your browser" beside it would be the same words twice.
    label, _ = apps_data.BADGE[app["status"]]
    if folded:
        label = "Now part of %s" % folds.host_name(slug)
    names = [] if folded else shot_names(slug)
    og = ("https://%s/apps/shots/%s/%s.webp" % (DOMAIN, slug, names[0]) if names
          else "https://%s/assets/og-image.png" % DOMAIN)
    # The share card is a 1200x630 card made by make_app_og.py (a portrait
    # screenshot crops to a strip in a link preview). `og` stays the first
    # screenshot for the structured data, where a picture of the app belongs.
    card = og if folded else make_app_og.card_url(slug, DOMAIN)
    if not names and not folded:
        og = card   # no screenshot: the card, not the books card, in the structured data too

    head = HEAD.format(name=e(app["name"]), blurb=e(app["blurb"]), slug=e(slug),
                       domain=DOMAIN, og=e(card))
    if slug not in UNTOUCHED:
        head = head.replace("</style>", NEXT_CSS + "</style>", 1)
    seo = app.get("seo")
    if seo:
        head = seo_head(head, seo)
    elif slug in app_search.SEARCH and not folded:
        head = search_head(head, *app_search.SEARCH[slug])
    check_head_lengths(slug, head)
    if not folded:
        head = head.replace("</head>", app_ld(app, og, c), 1)
    if slug == "endorsed":
        head = head.replace("</style>", ENDORSED_BETA_CSS + "</style>", 1)
    b = [head]
    look = LOOKS.get(slug)
    style = ' style="--accent:%s"' % look if look else ""
    icon = ICONS / ("%s.webp" % slug)

    # ---- The hero: who it is, what it does, ONE thing to do next. ----
    b.append('<section class="lp-hero"%s><div class="wrap lp-hero-in"><div>' % style)
    # Endorsed: the paid-beta notice is the first thing in the hero, above the
    # buy button. Other apps are unchanged.
    if slug == "endorsed":
        b.append(endorsed_beta())
    ident = ['<div class="lp-id">']
    if icon.exists():
        ident.append('<img class="lp-icon" src="/%s" alt="" width="72" height="72">' % e(icon.as_posix()))
    # "Coming soon" beside a live web version and a working Subscribe link reads as
    # paying for something unfinished. Say which half is out.
    # Copy pass 2026-11-21: the chip says what is out today; the iPhone list is
    # offered once, lower down. An app on the way reads "Coming soon", Bench too.
    if c.get("web") and app["status"] in ("soon", "build") and not folded:
        label = ("On sale now, in your browser"
                 if slug in apps_data.GATED_APPS and slug not in apps_data.FREE_TO_OPEN
                 else "Open now, in your browser")
    elif app["status"] == "design":
        label = apps_data.BADGE["build"][0]
    if slug in MOVED_INTO:
        href, label = MOVED_INTO[slug]
        ident.append('<div><span class="lp-name">%s</span>'
                     '<a class="lp-status" href="%s" style="color:#fff;text-decoration:underline">%s</a>'
                     '</div></div>' % (e(app["name"]), e(href), e(label)))
    else:
        ident.append('<div><span class="lp-name">%s</span><span class="lp-status">%s</span></div></div>'
                     % (e(app["name"]), e(label)))
    b.append("".join(ident))
    b.append("<h1>%s</h1>" % e((seo or {}).get("h1") or app.get("headline") or app["name"]))
    b.append('<p class="lp-blurb">%s</p>' % e(app["blurb"]))
    if slug == "soleledger":
        b.append(BETA_BANNER)
    # Handoff only: an invite link lands here with ?join=CODE, so the invited
    # parent sees how to join before anything that asks them to pay.
    if slug == "handoff":
        b.append(PARTY_CSS)
        b.append(party_join())

    # The one button. Whatever is most useful RIGHT NOW wins the slot, and
    # everything else drops to a quiet text link underneath. Three equal
    # buttons read as three equal asks, and a stranger acts on none of them.
    notify = None
    waiting = wants_waitlist(app, c)
    # Nothing to open or buy yet, only a waiting list (Errand, Bench and the rest).
    on_the_way = (waiting and not c.get("web") and not c.get("buy") and not app.get("link")
                  and slug not in UNTOUCHED)
    # A web-only app (Downpour) is out already: there is no store launch to wait for.
    if waiting:
        notify = (("#waitlist", "Tell me when the iPhone app is out" if c.get("web") else "Join the waiting list",
                   "One email when it launches")
                  if commerce.WAITLIST_ACTION else
                  ("mailto:%s?subject=%s" % (SUPPORT, app["name"].replace(" ", "%20")),
                   "Tell me when it is out", "One email, nothing else"))
    pre = "" if c.get("buy") else commerce.presale_url(slug)
    # An app whose web version lives off-site (Plan Finder's sample) names it in
    # apps_data `link`, not commerce `web`. It is out today, so it takes the hero
    # ahead of the waiting list instead of hiding below it.
    web = (c.get("web"), "Open it in your browser", "No download, no account")
    if not web[0] and app["status"] == "browser" and app.get("link"):
        web = (app["link"], app.get("link_label", "Open it"), "No download, no account")
    gated = slug in apps_data.GATED_APPS
    # Crosscheck (2026-11-21): the app opens with no key, so opening it wins the
    # hero, the key is bought from the line under it, and the key is pasted in
    # the app, on the case it is for, never on this page.
    free_open = gated and slug in apps_data.FREE_TO_OPEN
    if folded:
        # The host is where the folded app lives now, so it takes the hero.
        web = ("/apps/%s/" % host, "See %s" % folds.host_name(slug),
               "Where %s lives now" % app["name"])
    if gated:
        web = (c.get("buy"), c.get("buy_label") or ("Subscribe on the web" if c.get("sub") else "Buy the web version"),
               c.get("buy_note") or "%s%s, license key by email" % (c.get("buy_price", ""), "" if c.get("sub") else " once"))
    if free_open:
        web = (c.get("web"), c.get("open_label") or "Open %s" % app["name"],
               c.get("open_note") or "Free to open, no account")
    offers = [web,
              (pre, "Founding access",
               "%s once, refunded in full if it never launches" % commerce.PRESALE_PRICE),
              notify and notify]
    offers = [o for o in offers if o and o[0]]
    if slug in MOVED_INTO:
        href, moved_label = MOVED_INTO[slug]
        offers = [(href, moved_label, "Permit checklists live in Who Serves")]
    # The three apps an organisation licenses (author 2026-11-22, "Sales page +
    # inquiry"): the buyer's page takes the hero; the sample and the waiting
    # list drop to the quiet links under it. make_licensing.py writes the pages.
    if slug in make_licensing.HERO:
        offers.insert(0, make_licensing.HERO[slug])
    if offers:
        cta = hero_button(*offers[0])
        # A page with search copy puts the paid route beside the free one, above
        # the fold: the visitor who found it by searching is ready to subscribe.
        if not gated and seo and c.get("buy") and c.get("buy_price"):
            cta += ('<a class="lp-btn sub" href="%s" target="_blank" rel="noopener">'
                    '%s<small>%s</small></a>' % (e(c["buy"]), e(c.get("buy_label") or "Subscribe on the web"), e(c["buy_price"])))
        b.append('<div class="lp-cta">%s</div>' % cta)

    price, tag = price_line(app)
    if gated:
        # The App Store's price and trial have no place on a page selling the web key.
        # Spellbright (2026-11-22): the free game comes first in its own price line.
        price = c.get("page_price") or c.get("buy_price")
        tag = c.get("price_note") or ("Renews until you cancel." if c.get("sub") else "One payment, not a subscription.")
    elif c.get("buy") and c.get("buy_price") and not c.get("web_only"):
        # Two prices on one page must never read as a contradiction.
        price = "%s in the app" % price
        tag = "%s %s" % (tag, c.get("price_note") or "The web version is %s%s." % (
            c["buy_price"], "" if c.get("sub") else " once"))
    if slug not in MOVED_INTO:
        b.append('<p class="lp-price">%s<span>%s</span></p>' % (e(price), e(tag)))

    if gated:
        b.append(app_proofs.CSS)
        # Spellbright (2026-11-22): free to open, but its key (which only turns
        # the ads off) is entered here, as on the paid apps' pages.
        if not free_open or c.get("key_on_page"):
            b.append(gate_form(slug))
        if slug == "handoff":
            b.append(party_back())
    more = []
    if c.get("buy") and (not gated or free_open):
        more.append((c["buy"], c.get("buy_label") or ("Subscribe on the web" if c.get("sub") else "Buy the web version"),
                     c.get("buy_note") or "%s%s, license key by email" % (
                         c.get("buy_price", ""), "" if c.get("sub") else " once")))
    if free_open and c.get("key_hint"):
        more.append((c["web"], "Already have a key?", c["key_hint"]))
    more += c.get("extra", [])
    more += offers[1:]
    if commerce.ACCESS_URL and slug in commerce.ACCESS_APPS and slug != "conceptionzodiac":
        more.append((commerce.ACCESS_URL, "Carrier Press Access",
                     c.get("access_note") or "this and the other web apps with one key, %s" % commerce.ACCESS_PRICE))
    if commerce.TIP_URL and slug not in NO_TIP:
        # The tip, said quietly in the hero too (author, 2026-10-18: "at multiple
        # places"). Never "donate": an imprint, not a charity.
        more.append((commerce.TIP_URL, "Support the build", "Gumroad, PayPal or Ethereum"))
    if more:
        b.append('<div class="lp-more">%s</div>' % "".join(text_link(*m) for m in more))
    b.append("</div>")

    if names:
        first = "/apps/shots/%s/%s.webp" % (e(slug), e(names[0]))
        cap = apps_data.shot_caption(slug, names[0])
        b.append('<div class="lp-hero-shot"><img src="%s" alt="%s" '
                 'width="290" height="629" decoding="async">%s</div>'
                 % (first, e(apps_data.shot_alt(app, names[0], 1, len(names), "screen")),
                    '<p class="lp-hero-cap">%s</p>' % e(cap) if cap else ""))
    b.append("</div></section>")

    if gated:
        b.append(app_proofs.block(slug))

    # ---- Below the fold: the rest of the screens, then the terms. ----
    b.append('<section class="wrap lp">')
    if len(names) > 1:
        b.append('<h2 class="lp-h2">More screens</h2><div class="lp-shots">')
        for i, n in enumerate(names[1:], 2):
            base = "/apps/shots/%s/%s" % (e(slug), e(n))
            img = ('<a href="%s.webp"><img src="%s.webp" alt="%s" '
                   'width="240" height="520" loading="lazy" decoding="async"></a>'
                   % (base, base, e(apps_data.shot_alt(app, n, i, len(names), "screen"))))
            cap = apps_data.shot_caption(slug, n)
            b.append('<figure>%s<figcaption>%s</figcaption></figure>' % (img, e(cap)) if cap else img)
        b.append("</div>")
    # Web captures hold made-up example data (2026-11-21); say so once, small.
    if names and any(n.startswith("web-") for n in names):
        b.append('<p class="lp-fine">Screens show the web version. Names and entries typed into them are made up for the demonstration.</p>')
    # Who it's for (author 2026-11-21): kinds of buyer in the third person, never
    # reviews (who_for.py says why). A folded app's host page carries its own.
    who = [] if folded else who_for.cards(slug)
    if who:
        b.append('<h2 class="lp-h2" style="margin-top:36px">Who it\'s for</h2><div class="lp-who">%s</div>'
                 % "".join('<div class="lp-who-card"><h3>%s</h3><p>%s</p></div>' % (e(w), e(t)) for w, t in who))
    # No "Screens are coming" line (copy pass 2026-11-21): an app on sale shows
    # its own output under "See it working", and an app on the way goes
    # straight to its waiting list.

    # Free help pages built from this app's own content (make_app_help.py, 2026-11-27).
    import make_app_help
    if slug in make_app_help.HUBS:
        url, label = make_app_help.HUBS[slug]
        b.append('<h2 class="lp-h2" style="margin-top:36px">Free to read</h2><p><a href="%s">%s</a></p>'
                 % (e(url), e(label)))

    if slug in MOVED_INTO:
        href, moved_label = MOVED_INTO[slug]
        b.append('<section class="lp-wait" aria-labelledby="h-moved">'
                 '<h2 class="lp-h2" id="h-moved">%s</h2>'
                 '<p>Permit Path is not a separate app on the way. '
                 'Its permit checklists are in <a href="%s">Who Serves</a>.</p></section>'
                 % (e(moved_label), e(href)))
    elif waiting and commerce.WAITLIST_ACTION:
        b.append(waitlist_block(app, pre))

    boxes = []
    # A folded app has no trial or free tier of its own: its host's terms apply.
    free = "" if folded or slug in MOVED_INTO else apps_data.free_tier_rule(app)
    if free:
        boxes.append('<div class="lp-box"><h2>%s</h2><p>%s</p></div>'
                     % (e(apps_data.free_label(app)), e(free)))
    if app.get("note"):
        # Nothing is for sale on an app still in design, so its note is status.
        # An app on the way sells nothing yet, so its note is a promise.
        boxes.append('<div class="lp-box"><h2>%s</h2><p>%s</p></div>'
                     % ("Where it stands" if app["status"] == "design"
                        else "The section" if folded
                        else "The promise" if on_the_way
                        else "What the purchase buys", e(app["note"])))
    if pre:
        boxes.append('<div class="lp-box"><h2>Founding access</h2><p>%s</p></div>'
                     % founding_terms(app, pre))
    if app.get("limits"):
        # What it will not do, said before the purchase rather than after.
        boxes.append('<div class="lp-box"><h2>Good to know</h2><p>%s</p></div>' % e(app["limits"]))
    if boxes:
        b.append('<div class="lp-split">%s</div>' % "".join(boxes))

    # A group plan (Spellbright spelling groups, 2026-11-23): its own section,
    # at #groups because the app's grown-ups screen links straight to it.
    grp = app.get("groups")
    if grp:
        b.append('<section id="groups" class="lp-wait" aria-labelledby="h-groups">'
                 '<h2 class="lp-h2" id="h-groups">%s</h2><p><strong>%s</strong></p>%s<ul>%s</ul><p>%s %s</p>'
                 '<p class="fine">%s</p></section>'
                 % (e(grp["title"]), e(grp["lede"]),
                    "".join("<p>%s</p>" % e(p) for p in grp.get("paras", [])),
                    "".join("<li>%s</li>" % e(p) for p in grp.get("points", [])),
                    button(grp["buy"], grp["buy_label"], grp.get("buy_note", ""), primary=True),
                    button(grp["open"], grp["open_label"]),
                    e(grp.get("open_note", ""))))

    if slug in COMPANION:
        href, label, line = COMPANION[slug]
        b.append('<section class="lp-faq"><h2 class="lp-h2">Browse without the app</h2>'
                 '<p>%s</p><p><a href="%s">%s</a></p></section>' % (e(line), e(href), e(label)))

    if seo and seo.get("faq"):
        b.append(faq_block(seo["faq"]))

    if commerce.TIP_URL and slug not in NO_TIP:
        # Copy pass 2026-11-21: the ask no longer says "finished", which undersold
        # the apps on sale. The fine print under the button is unchanged.
        if slug in UNTOUCHED:
            ask = ("These apps are made by Carrier Labs LLC, with no advertising and no "
                   "investors. If you want to see this one finished, a tip helps pay for the time.")
        elif slug == "spellbright":
            # Spellbright (author 2026-11-22): the free game carries a slot, so its
            # page never says "no advertising". The slot became a promo for our own
            # books and apps (author 2026-11-25). NOTHING here may claim the promos
            # pay for the app: no purchase has been verified end to end on any app.
            ask = ("%s is made by Carrier Labs LLC, with no investors. The free game carries a short "
                   "promo for Carrier Press books and apps now and then. Turning the promos off is "
                   "the only thing sold in it. A tip says thank you and helps pay for the "
                   "time behind the next update, and the next app."
                   % e(app["name"]))
        elif slug == "conceptionzodiac":
            ask = ("%s is made by Carrier Labs LLC, with no investors. It is free to use. "
                   "A tip says thank you and helps pay for the time behind the next update, "
                   "and the next app."
                   % e(app["name"]))
        elif slug == "whoserves":
            # Who Serves (2026-11-30, HomeRule R17 H14): the app shows no promo and
            # ships no AdSense id, so nothing is on screen yet for a key to turn off.
            ask = ("%s is made by Carrier Labs LLC, with no investors. It is free to use. Ads "
                   "have not started, and a key bought now keeps them off from the day they do. "
                   "A tip says thank you and helps pay for the time behind the next update, "
                   "and the next app."
                   % e(app["name"]))
        elif slug in apps_data.AD_SUPPORTED:
            # Who Serves, Conception Zodiac (2026-11-24, sims R15 / R6 M4): not a
            # game and not for families. No third party ad ever ran here (no AdSense
            # id), and none will: the slot is a promo for our own books and apps.
            ask = ("%s is made by Carrier Labs LLC, with no investors. It is free to use, and a "
                   "promo for Carrier Press books and apps may show. Turning the promos off is the only "
                   "thing sold in it. A tip says thank you and helps pay for the time behind the "
                   "next update, and the next app."
                   % e(app["name"]))
        # "No advertising" came out 2026-11-22: Spellbright, a free game paid for by
        # ads (author), is one of the apps here, so "every app here" was no longer true.
        elif on_the_way:
            ask = ("Every app here is made by Carrier Labs LLC, with no investors. A tip helps "
                   "pay for the time that brings this one to you.")
        else:
            ask = ("Every app here is made by Carrier Labs LLC, with no investors. A tip says "
                   "thank you and helps pay for the time behind the next update, and the next app.")
        b.append('<div class="lp-tip"><p><strong>Support the build.</strong> %s</p><p>%s</p>'
                 '<p class="fine">A tip buys nothing and unlocks '
                 'nothing. It is a payment to Jeffrey L. Carrier, not a donation to a '
                 'charity, and it is not tax-deductible.</p></div>'
                 % (ask, button(commerce.TIP_URL, "Leave a tip", "Gumroad, PayPal or Ethereum, from $3")))

    # Where the reader goes next (copy pass 2026-11-21): no dead ends.
    if slug not in UNTOUCHED and not folded:
        sprout = 'Every Friday, <a href="/sprout/">Sprout</a> brings what is new.'
        if slug == "cast":
            nxt = ('Not sure which book first? <a href="/pick/">Find your next book in two '
                   'questions</a>. ' + sprout)
        elif on_the_way:
            nxt = ('While you wait, <a href="/apps/">see the apps ready in your browser today</a>, '
                   'or hear the opening of any book in <a href="/cast/app/">Cast</a>. ' + sprout)
        else:
            nxt = ('More to open: <a href="/apps/">every app and price</a>, and in '
                   '<a href="/cast/app/">Cast</a>, the opening of any book before you buy. ' + sprout)
        b.append('<p class="lp-next">%s</p>' % nxt)

    foot = ['<a href="/apps/">All apps and prices</a>']
    if slug not in NO_TIP:
        foot.append('<a href="/support/">Support the build</a>')
    # A folded app's support and privacy pages redirect to its host's, so link those directly.
    home = host or slug
    if pathlib.Path(home, "index.html").exists():
        foot.append('<a href="/%s/">Support</a>' % e(home))
    if pathlib.Path(home, "privacy", "index.html").exists():
        foot.append('<a href="/%s/privacy/">Privacy</a>' % e(home))
    b.append('<div class="lp-foot">%s</div>' % "".join(foot))
    b.append(FOOT.format(year=datetime.date.today().year))

    out = OUT / slug / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(b), encoding="utf-8")
    nav.patch(out)
    return out


REDIRECT = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{name}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<link rel="canonical" href="https://carrierpress.com/apps/{slug}/">
<meta http-equiv="refresh" content="0; url=/apps/{slug}/">
<script>location.replace("/apps/{slug}/" + location.search + location.hash);</script>
</head><body style="font-family:system-ui,sans-serif;padding:24px">
<p>{name} lives at <a href="/apps/{slug}/">carrierpress.com/apps/{slug}/</a>.</p>
</body></html>
"""


def redirects():
    """/apps/boat-ready/ -> /apps/boatready/. People type an app's name with
    hyphens; the slug has none, and that spelling 404'd (ChatGPT site review 2,
    #5). Pages has no server redirects, so each is a noindex stub whose canonical
    names the real page, which also keeps it out of the sitemap."""
    import re
    n = 0
    for a in apps_data.APPS:
        slug = a.get("slug")
        hy = re.sub(r"[^a-z0-9]+", "-", a["name"].lower()).strip("-")
        if not slug or hy == slug or "-" not in hy:
            continue
        out = pathlib.Path("apps", hy, "index.html")
        # Never overwrite a real page that happens to sit at the hyphenated
        # name; a stub (noindex) is ours to rewrite.
        if out.parent.exists() and not (out.exists() and 'name="robots" content="noindex"' in out.read_text(encoding="utf-8")):
            continue
        # A folded app's spelling goes straight to its host, not through a second stub.
        if slug in folds.FOLDED and slug not in folds.KEEP_LANDING:
            page_ = folds.stub(slug, "/apps/%s/" % folds.host(slug))
        else:
            page_ = REDIRECT.format(name=html.escape(a["name"]), slug=slug)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page_, encoding="utf-8")
        n += 1
    return n


def fold_stubs():
    """/apps/relay/ -> /apps/pillproof/ and the rest of folds.FOLDED, except a
    folded app that keeps its own landing page (Perimeter)."""
    n = 0
    for slug in sorted(folds.FOLDED):
        if slug in folds.KEEP_LANDING:
            continue
        out = OUT / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(folds.stub(slug, "/apps/%s/" % folds.host(slug)), encoding="utf-8")
        n += 1
    return n


def check():
    """Refuse to build a page that links to a web app that is not on disk."""
    bad = []
    for slug, c in commerce.WEB.items():
        web = c.get("web")
        # A gated app is not in this repo: the worker in ~/Projects/AppGate serves it.
        if slug in apps_data.GATED_APPS:
            continue
        if web and not pathlib.Path(web.strip("/"), "index.html").exists():
            bad.append("%s: commerce.WEB says %s but nothing is there" % (slug, web))
    return bad


if __name__ == "__main__":
    problems = check()
    if problems:
        sys.exit("\n".join(problems))
    n = 0
    for a in apps_data.APPS:
        slug = a.get("slug")
        if slug and (slug not in folds.FOLDED or slug in folds.KEEP_LANDING):
            page(a)
            n += 1
    print("wrote %d landing pages under apps/<slug>/" % n)
    print("wrote %d folded-app redirects to their hosts" % fold_stubs())
    print("wrote %d spelled-out redirects" % redirects())
