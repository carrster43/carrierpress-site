#!/usr/bin/env python3
"""
The product sections in the site nav, in ONE place.

    python3 nav.py            # re-sync the nav into every page on disk

WHY THIS EXISTS. The nav has been edited three times in two days and each time
it lived in more files than the last: build.py regenerates the homepage,
labs/index.html is hand written and never regenerated, and make_apps.py and
make_audio.py each carry their own <head> template. Adding "Apps" meant three
edits, "Audio" meant four, and the site memory already records the count being
wrong once. A list of four links does not deserve four copies.

HOW. Each generator writes its file as before, then calls patch() on it. patch()
finds the contiguous run of links inside <nav class="nav"> and replaces it with
the one list below. It never touches the Free Sample link after them, which
genuinely differs: on the homepage it is a same-page jump.

It asserts it found exactly one run. A nav it cannot recognise is a nav that has
been restructured, and silently leaving it alone is how this drifted in the
first place.

>>> THE PLAY LINK IS CONDITIONAL, AND THAT IS THE POINT. <<<

/play/ is the game, which is sold on itch.io, and the itch project does not
exist yet. While play_data.ITCH_URL is None there is no Play link anywhere and
make_play.py refuses to emit the page at all, so the site cannot ship a nav item
pointing at a page advertising a game nobody can reach. Set that one constant
and everything turns on together.
"""
import pathlib, re, sys

import home_data
import play_data

# The whole long nav, in order (site review 2026-11-05, #5: Money was on no page,
# and book and app pages had dropped Young Readers and About). Only the Free
# Sample link stays in each template, because the homepage's is a same-page jump.
#
# 2026-11-08 (author, book fair brand review): the menu is the BOOKS. A stranger
# who scans in from a fair table should read a publisher, so the shelves and the
# two ways to listen stay, and the rest moves to a "More from Carrier Press" row
# in the footer of the same pages (MORE below, foot_more()).
SECTIONS = [
    ("/fiction/", "Fiction"),
    ("/young-readers/", "Young Readers"),
    ("/classics/", "Classics"),
    ("/money/", "Money"),
    ("/audio/", "Audio"),
    ("/podcast/", "Podcast"),
    ("/blog/", "Journal"),
    ("/sprout/", "Sprout"),           # the weekly magazine (author 2026-11-20, moved up from MORE)
    ("/publish/", "Publish With Us"),  # author inquiry page (author 2026-11-20)
    ("/#about", "About"),
]
# The season's own link leads the menu while it is on (home_data.SEASONS `nav`:
# Gifts in the gift seasons, Weird Fiction in October). The season ending drops
# it from every page on the next `python3 nav.py`; the page itself stays up.
if home_data.SEASON and home_data.SEASON.get("nav"):
    SECTIONS.insert(0, home_data.SEASON["nav"])
MORE = [
    ("/author/", "The author"),
    ("/shop/", "Shop"),               # merch, Printful Quick Store (author 2026-11-27)
    ("/guides/", "Reader's guides"),  # book club discussion questions (2026-11-27)
    ("/apps/", "Apps"),
    ("/labs/", "Labs"),
    ("/progress/", "Progress"),
    ("/reviews/", "Reviews"),
    ("/support/", "Support"),
    # The sister company that builds the apps (author 2026-11-15: each site
    # links the other; carrierlabs.org already links back here).
    ("https://carrierlabs.org/", "Cast"),
]
if play_data.ITCH_URL:
    MORE.append(("/play/", "Play"))

# Every page whose nav this module owns. A generated page is patched by its own
# generator as well; listing it here is what makes `python3 nav.py` a complete
# re-sync rather than a partial one.
PAGES = ["index.html", "labs/index.html", "apps/index.html",
         "audio/index.html", "podcast/index.html", "play/index.html",
         "progress/index.html", "support/index.html",
         "reviews/index.html", "publish/index.html",
         "privacy/index.html", "terms/index.html", "contact/index.html"]

# One or more consecutive product-section links, each on its own line. The
# alternation is closed on purpose: a run is only a run if every link in it is a
# section this module owns.
RUN = re.compile(
    r'(?:\n[ \t]*<a href="(?:/(?:gifts|weird-fiction|fiction|young-readers|classics|money|blog|labs|apps|audio|podcast|play|progress|reviews|support|publish|sprout)/|/?#about)">[^<]*</a>)+'
)
# A run only counts inside the main nav. Footers list the same pages.
MAIN_NAV = re.compile(r'<nav class="nav"[^>]*>.*?</nav>', re.S)


def block(indent="      "):
    return "".join('\n%s<a href="%s">%s</a>' % (indent, h, t) for h, t in SECTIONS)


# THE PHONE MENU. Every page this module owns carries the long nav, eight or
# nine links, and on a phone that was a sideways strip the links slid under the
# pinned Free Sample and got cut mid-word. Below 760px these pages now show the
# brand, Free Sample, and a Menu button that drops the full list down.
#
# The script is inline and self-contained so there is no shared JS file to go
# missing, and it adds `navjs` to <html> before anything is hidden: with
# scripting off, styles.css never collapses the nav and the old strip remains.
# Support, privacy and journal pages carry two to four links, fit a phone as
# they are, and never come through here.
TOGGLE = (
    '\n%s<button class="nav-toggle" type="button" aria-expanded="false" '
    'aria-controls="site-nav">Menu</button>'
    '\n%s<script>(function(){var d=document.documentElement,'
    'h=document.currentScript.closest(".site-head"),b=h.querySelector(".nav-toggle"),'
    'n=h.querySelector(".nav");d.classList.add("navjs");'
    'function set(o){h.classList.toggle("nav-open",o);b.setAttribute("aria-expanded",o)}'
    'b.addEventListener("click",function(){set(!h.classList.contains("nav-open"))});'
    'n.addEventListener("click",function(e){if(e.target.closest("a"))set(false)});'
    'd.addEventListener("keydown",function(e){if(e.key==="Escape")set(false)})})();</script>'
)
NAV_OPEN = '<nav class="nav" aria-label="Main">'


def add_toggle(s):
    """Insert the Menu button after the main nav, once. Idempotent."""
    if "nav-toggle" in s:
        return s
    if s.count(NAV_OPEN) != 1:
        raise SystemExit("nav.py: expected exactly one main nav, found %d" % s.count(NAV_OPEN))
    s = s.replace(NAV_OPEN, '<nav class="nav" id="site-nav" aria-label="Main">')
    start = s.index('<nav class="nav" id="site-nav"')
    close = s.index("</nav>", start) + len("</nav>")
    indent = re.search(r"\n([ \t]*)<nav class=\"nav\" id", s).group(1)
    return s[:close] + TOGGLE % (indent, indent) + s[close:]


# THE HOLOGRAPHIC LAYER. assets/xr/holo.js tilts covers and app cards toward the
# pointer under a foil sheen, and on a WebXR browser shows a "View in VR" button
# that goes to /immersive/ (make_immersive.py). It is one deferred tag before
# </head> on the pages this module owns, added here for the same reason the
# Menu button is: one place, not eight copies.
HOLO = '<script src="/assets/xr/holo.js" defer></script>'


def add_holo(s):
    """Insert the holographic layer's script before </head>, once. Idempotent."""
    if HOLO in s:
        return s
    if s.count("</head>") != 1:
        raise SystemExit("nav.py: expected exactly one </head>, found %d" % s.count("</head>"))
    return s.replace("</head>", HOLO + "\n</head>")


# Google Analytics 4. Consent defaults run before gtag.js. Google applies the
# region list. The banner is shown to everyone who has not chosen yet.
# Christie book, review, and guide pages are not tagged.
GA_ID = "G-7NC9NMW1P3"
CONSENT_KEY = "cp-consent"
GA_REGIONS = (
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR",
    "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK",
    "SI", "ES", "SE", "IS", "LI", "NO", "GB", "CH",
)
_GA_SKIP_DIRS = {"vendor", "assets", "support_bodies", ".git"}
_GA_SKIP_SLUGS = {"the-secret-of-chimneys", "the-murder-of-roger-ackroyd"}


def _ga_snippet():
    regions = ",".join("'%s'" % c for c in GA_REGIONS)
    return (
        "<script>\n"
        "window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}\n"
        "gtag('consent','default',{'ad_storage':'denied','analytics_storage':'denied',"
        "'ad_user_data':'denied','ad_personalization':'denied','region':[%s]});\n"
        "gtag('consent','default',{'ad_storage':'granted','analytics_storage':'granted',"
        "'ad_user_data':'granted','ad_personalization':'granted'});\n"
        "try{var cs=localStorage.getItem('%s');if(cs==='granted'||cs==='denied'){"
        "gtag('consent','update',{'ad_storage':cs,'analytics_storage':cs,"
        "'ad_user_data':cs,'ad_personalization':cs});}}catch(e){}\n"
        "gtag('js',new Date());\n"
        "gtag('config','%s',{allow_google_signals:false,allow_ad_personalization_signals:false});\n"
        "</script>\n"
        "<script async src=\"https://www.googletagmanager.com/gtag/js?id=%s\"></script>\n"
        "<script src=\"/assets/measure.js\" defer></script>\n"
    ) % (regions, CONSENT_KEY, GA_ID, GA_ID)


def skip_measure(path):
    p = pathlib.Path(path)
    if any(part in _GA_SKIP_DIRS for part in p.parts):
        return True
    # A classics buyer's own page: its address opens that order (classics_pay.py).
    if "classics" in p.parts and "your-book" in p.parts:
        return True
    if p.parts and p.parts[0] in {"books", "reviews", "guides"}:
        if any(slug in p.parts for slug in _GA_SKIP_SLUGS):
            return True
    return False


def add_measure(s, path):
    if skip_measure(path) or GA_ID in s:
        return s
    if "<head>" not in s:
        return s
    return s.replace("<head>", "<head>\n" + _ga_snippet(), 1)


def install_all(root="."):
    root = pathlib.Path(root)
    files = list(root.glob("**/index.html")) + list(root.glob("blog/**/*.html"))
    n = 0
    for f in files:
        if not f.is_file() or skip_measure(f):
            continue
        s = f.read_text(encoding="utf-8", errors="replace")
        out = add_measure(s, f)
        if out != s:
            f.write_text(out, encoding="utf-8")
            n += 1
    return n


# THE FOOTER ROW. The links that left the menu, just above the copyright line of
# every page this module patches. Rebuilt each time, so it cannot drift.
FOOT_MORE = re.compile(r'\n?[ \t]*<nav class="foot-more"[^>]*>.*?</nav>', re.S)
# Sitewide privacy, terms and contact. Inserted on every page this module
# patches, except Endorsed: another change owns that landing and its practice
# pages, and a footer edit there would collide with it.
LEGAL = (("/privacy/", "Privacy"), ("/terms/", "Terms"), ("/contact/", "Contact"))
FOOT_LEGAL = re.compile(r'\n?[ \t]*<nav class="foot-legal"[^>]*>.*?</nav>', re.S)


def foot_more(s, path=""):
    s = FOOT_MORE.sub("", s)
    i = s.find('<div class="colophon">', s.find('<footer class="site-foot">'))
    if s.find('<footer class="site-foot">') < 0 or i < 0:
        return s
    items = list(MORE)
    # Christie pages stay as they were: no new footer link.
    rel = pathlib.Path(path).as_posix()
    if any(slug in rel.split("/") for slug in ("the-secret-of-chimneys", "the-murder-of-roger-ackroyd")):
        items = [pair for pair in items if pair[0] != "/author/"]
    links = "".join('<a href="%s">%s</a>' % (h, t) for h, t in items)
    line_start = s.rfind("\n", 0, i) + 1
    indent = s[line_start:i]
    return (s[:line_start] + '%s<nav class="foot-more" aria-label="More from Carrier Press">'
            '<span>More from Carrier Press</span>%s</nav>\n' % (indent, links) + s[line_start:])


def foot_legal(s, path):
    """Privacy, terms and contact, in the site footer. Skips Endorsed pages."""
    s = FOOT_LEGAL.sub("", s)
    if "endorsed" in pathlib.Path(path).as_posix().split("/"):
        return s
    i = s.find('<div class="colophon">', s.find('<footer class="site-foot">'))
    if s.find('<footer class="site-foot">') < 0 or i < 0:
        return s
    links = "".join('<a href="%s">%s</a>' % pair for pair in LEGAL)
    line_start = s.rfind("\n", 0, i) + 1
    indent = s[line_start:i]
    return (s[:line_start] + '%s<nav class="foot-legal" aria-label="Privacy, terms and contact">%s</nav>\n'
            % (indent, links) + s[line_start:])


# THE SEASON. While a season is on (home_data.SEASON_KEY, from the date), every
# page this module owns gets <body data-season="<key>"> (styles.css keys each
# season's look off it) and the season's ribbon bar above the header. Both are
# rebuilt on every run and removed between seasons, so a season cannot linger.
SEASON_BAR = re.compile(r'<a class="season-bar"[^>]*>.*?</a>\n', re.S)


# Pages that never carry the season (author 2026-11-22: no holiday bar on the Plan
# Finder page, which is licensed to Medicare agencies and must carry no general
# marketing). Any bar already there is stripped on the next run.
NO_SEASON = {"apps/planfinder/index.html", "apps/gedcompletion/index.html", "apps/waitlist/index.html"}


def season(s, path):
    s = SEASON_BAR.sub("", s)
    s = re.sub(r'<body data-season="[a-z]+">', "<body>", s, count=1)
    if pathlib.Path(path).as_posix().lstrip("./") in NO_SEASON:
        return s
    if not home_data.SEASON or s.count("<body>") != 1:
        return s
    s = s.replace("<body>", '<body data-season="%s">' % home_data.SEASON_KEY, 1)
    short, long_, go, href = home_data.SEASON["bar"]
    if pathlib.Path(path).as_posix().strip("/").startswith(href.strip("/") + "/"):
        return s                        # no bar pointing a page at itself
    i = s.find('<header class="site-head">')
    if i < 0:
        return s
    bar = ('<a class="season-bar" href="%s"><span class="sb-star" aria-hidden="true">&#10022;</span>'
           '<span>%s<span class="sb-long">%s</span></span><span class="sb-go">%s'
           '<span aria-hidden="true"> &#8594;</span></span></a>\n' % (href, short, long_, go))
    return s[:i] + bar + s[i:]


def patch(path):
    """Rewrite the section links in one rendered page. Returns True if changed."""
    p = pathlib.Path(path)
    if not p.exists():
        return False
    s = p.read_text(encoding="utf-8")
    main = MAIN_NAV.search(s)
    hits = RUN.findall(main.group(0)) if main else []
    if len(hits) != 1:
        raise SystemExit(
            "nav.py: expected exactly one run of section links in %s, found %d. "
            "The nav has been restructured; fix RUN rather than letting this "
            "page drift." % (path, len(hits)))
    indent = re.search(r'\n([ \t]*)<a ', hits[0]).group(1)
    new_nav = RUN.sub(lambda m: block(indent), main.group(0), count=1)
    out = s[:main.start()] + new_nav + s[main.end():]
    out = add_toggle(out)
    out = add_holo(out)
    out = add_measure(out, path)
    out = foot_more(out, path)
    out = foot_legal(out, path)
    out = season(out, path)
    if out != s:
        p.write_text(out, encoding="utf-8")
        return True
    return False


if __name__ == "__main__":
    names = [t for _, t in SECTIONS]
    changed = [p for p in PAGES if patch(p)]
    print("nav: %s" % " | ".join(names))
    print("changed: %s" % (", ".join(changed) if changed else "nothing, already in sync"))
    if not play_data.ITCH_URL:
        print("play: OFF (play_data.ITCH_URL is None)")
