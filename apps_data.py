#!/usr/bin/env python3
"""
One row per app. The single source of truth for /apps/.

WHY A DATA FILE AND NOT A HAND-WRITTEN PAGE. /labs/ is hand-written and that was
right for it: it is a build log, forty lines of prose, edited when the prose
changes. /apps/ is forty-four rows of the same six fields, and every one of those
fields goes stale on its own schedule -- a price, a store link, a status. Hand
written, the page drifts silently and nothing in the build says so. The support
and privacy pages already settled this argument the same way.

STATUS IS THE FIELD THAT MATTERS AND IT IS MEASURED, NOT ASPIRED TO.

    live     on the App Store, buyable today            -> store link
    browser  runs in a browser right now, no download   -> direct link
    soon     finished software, not yet on a store      -> "coming soon"
    build    real repo, a named thing still missing     -> "coming soon"
    design   specified in full, not started             -> "in design"

*** AS OF 2026-09-20 NOTHING IS `live`. ***  That is deliberate and it is the
honest state: the closest app, Home Rule, still needs an age rating, one paywall
screenshot per subscription, and Submit. A page that showed Buy buttons today
would be selling something nobody can buy. The moment an app ships, flip its
status to "live" and fill `store`, and the page changes with it.

PLAN SHAPES

    sub     3-day trial, then monthly or yearly
    once    3-day trial, then one payment (safety apps keep the answer free)
    b2b     sold to an institution; no self-serve price
    none    in design, no price yet

>>> THE FREE TIER CAPS BELOW ARE DEFAULTS, NOT DECISIONS. <<<
`free` is the single field that decides whether the free tier is a fair trial of
the product or a demo that annoys people into leaving. It is a judgment about
each app's own shape -- a symptom log needs weeks before it can show you
anything, a resume parser is useful on the first document -- and it is yours to
set. See free_tier_rule() at the foot of this file.
"""
import re

# number, slug, name, blurb, status, shape, price, free, note
# headline (optional): the landing page h1, and the store screenshot 1 caption.
#   Without one the page's h1 is the app name.
APPS = [

    # ---- No backend, no account, no running cost. The fastest to a store. ----
    dict(n=43, slug="boatready", headline="Everything your boat must carry.", name="Boat Ready",
         blurb="Federal carriage requirements for your exact boat, answered offline, with the CFR citation and the manual page behind every line.",
         status="soon", shape="sub", price="$4.99/mo or $49.99/yr",
         # No trial exists on either rail, so the sub-shape default line about
         # one must not print here (2026-11-04).
         tag="Renews each month or year until you cancel. Gear, Lights, Buoys, Sound signals and advisories are free, with no card.",
         limits="On the web, Gumroad takes the payment and you cancel in your Gumroad library. What you enter stays in the browser you enter it in, so it does not follow you to another one. Boat Ready covers federal rules only.",
         free="Checking a boat is free, now and always. Unlimited boats, unlimited checks, no account.",
         note="The subscription saves the boats you look after, lets you tick items off as you go, opens Practice for lights and marks, and adds forecasts, tides and currents. Checking a boat, reading lights and marks, and every safety advisory stay free.",
         # Search copy (2026-11-02). Every FAQ answer below is lifted from this
         # app's own landing and support page; nothing here is new fact.
         seo=dict(
             title="Boat Safety Checklist and Required Equipment | Boat Ready",
             desc="A boat safety checklist for your exact boat: the federal carriage requirements, with the CFR citation behind every line. Free to check, no account.",
             h1="Boat safety checklist: everything your boat must carry",
             faq=[
                 ("Is Boat Ready a boat safety checklist?",
                  "It answers one question about one boat: does it carry what federal law requires? You describe the boat, including its length overall, how many people are aboard, what drives it, whether you run inland or coastal, and a few toggles such as an enclosed engine or fuel space, a fixed fire system, an installed toilet and use after dark. You get the carriage list for that exact boat. The subscription adds a checklist you tick off as you go."),
                 ("What is free and what does the subscription cost?",
                  "Checking a boat is free, now and always: unlimited boats, unlimited checks, no account. Reading lights and marks and every safety advisory stay free too. On the web the subscription is $4.99 a month or $49.99 a year. It saves the boats you look after, lets you tick items off as you go, opens Practice for lights and marks, and adds forecasts, tides and currents."),
                 ("Where do the requirements come from?",
                  "Every line carries the section of the Code of Federal Regulations it comes from, in Titles 33 and 46. Where the federal boating safety manual, COMDTINST M16796.8A, still matches the current rule, its page is cited too, so you can check the source instead of taking the app's word."),
                 ("Does my boat need a fire extinguisher?",
                  "It depends on the boat. A boat with no engine at all, such as a kayak, a canoe or a sailboat with no motor, carries no federal extinguisher requirement. With an engine, the exemption needs all three of these at once: under 26 feet, outboard power, and no enclosed space where fuel or vapour can collect. Miss one and the requirement comes back, in the length bands of 33 CFR 175.320."),
                 ("Does it cover my state's boating rules?",
                  "No. Boat Ready covers federal carriage requirements only, and states often require more. Every result ends with a line telling you to check your state boating agency, so a short clean list is never read as a promise that you are compliant."),
                 ("Is it an inspection or legal advice?",
                  "No. It is a reference tool for recreational vessels. It cannot look at your gear, and it is not affiliated with, endorsed by, or connected to the United States Coast Guard or the Coast Guard Auxiliary."),
                 ("Do I need an account or a download?",
                  "No. It opens in your browser, and checking a boat needs no account and uploads nothing. It is built to answer offline, because the question gets asked at a dock or on the water."),
                 ("Who makes Boat Ready?",
                  "Carrier Labs LLC. Questions go to support@carrierpress.com, and every one is read and answered. It is not the Coast Guard's app and not NOAA's."),
                 ("Can I try it before paying?",
                  "Yes, the free parts, with no card and no account: Gear with every item and its rule, Lights, Buoys, Sound signals and NOAA advisories. There is no timed trial of the paid parts on the web. The paid screens list what they open before you can subscribe."),
                 ("What exactly am I charged, and does it renew?",
                  "On the web, $4.99 a month or $49.99 a year, whichever you pick on Gumroad's page. Gumroad takes the payment, so your card never reaches Boat Ready, and it renews each month or year until you cancel. Your license key comes on the receipt; you paste it once in each browser you use."),
                 ("How do I cancel, and what happens then?",
                  "Cancel in your Gumroad library, gumroad.com/library. What you paid for stays open until that month or year runs out. Then My boats, Practice and the paid part of Conditions lock in your browser. The free parts stay, and the boats you saved stay in that browser, where you can still see them."),
                 ("What if a renewal payment fails, or I am offshore?",
                  "The page asks Gumroad about your key about once a day. If a renewal has failed, the paid parts lock until you sort it out at Gumroad and paste your key again; your boats are not touched. With no signal, the paid parts stay open for up to 7 days after Gumroad last said yes."),
                 ("Where does my data go?",
                  "It stays in your browser. There is no account and no server of ours. Your license key is kept there too and goes only to Gumroad, to be checked. Conditions asks NOAA for the stations you chose and never sends your position. The privacy page, linked at the foot of this page, has the full list."),
             ]),
    ),

            dict(n=41, slug="conceptionzodiac", headline="The other sign.", name="Conception Zodiac",
         blurb="The sign overhead at conception rather than at birth. A pure calculation, with no account and no database, and the birthday you enter never leaves your device.",
         # Free with ads on the web since 2026-11-22 (author: "Who Serves and
         # Zodiac ... all free, but they got to watch the ad videos"). The
         # $7.99 key now only turns the ads off (commerce.py).
         status="build", shape="once", price="Free, or $7.99 once with no promos", free_label="Free to use",
         free="Everything, for as many birthdays as you like, with no sign up and no time limit: the birth sign, the conception sign, the others it could be, the weeks that settle it, a line to share, and people saved by name so a family is one tap each. A promo for Carrier Press books and apps may show below a result.",
         note="",
         limits="It names a sign, never a date, and it is for curiosity, not medical advice. On the web, the birthdays you type stay in that browser. Without a key, the page loads Google's ad script, and Google receives the usual ad request; the ads are not personalised, and no birthday goes with it. A key turns the ads off in any browser you paste it into, without paying again, though saved people stay in the browser that saved them. Jeffrey L. Carrier makes it, and support@carrierpress.com reaches him."),

    # Downpour, added 2026-09-25. WEB ONLY since 2026-10-16 (his call, after
    # the 10-14 App Store 4.3 rejection): sold on Gumroad at $14.99 once for
    # tabletop game masters. Facts from Downpour mobile/lib/access.ts,
    # lib/scenes.ts and RainWindow.web.tsx (2026-11-04). `limits` is printed on
    # the landing page.
    dict(n=36, slug="downpour", headline="Rain for the table.", name="Downpour",
         blurb="Rain for tabletop game masters: on the tavern roof, over a camp in the forest, rolling in as the boss fight starts. Every drop is made live in your browser, so there is no recording and no loop for the table to notice.",
         status="browser", shape="once", price="$14.99 once", free_label="Try it",
         tag="One payment, never a subscription. The license key comes by email from Gumroad, and you paste it into any browser you use.",
         free="Play the Tent for ten minutes at a time, as often as you like, with all four controls working on it. Rain Window shows one live camera for three minutes a visit. No account and no email address.",
         note="Nine surfaces, up to three layered at once, and six ready scenes. Night Arcs change the rain over time: Storm passing builds to a peak and eases off over 90 minutes, Wind down fades over an hour, Rolling showers comes and goes. Save your own rains, switch between them mid-session with a crossfade, and paste a rain's code into Discord for another table. A timer from 15 minutes to 2 hours fades it out. Rain Window puts a live public camera from somewhere it is raining now on your screen while your rain plays, with any camera on the list and no time limit.",
         limits="It plays while the browser tab stays open. Phones pause browser sound when the screen locks, so a laptop or tablet by the table works best. It is rain only: no music, no thunder, no tavern voices. Rain Window needs a connection, and a camera can go dark when its owner stops the stream. Your settings and saved rains stay in that browser and do not follow your key to another one, so copy a rain's code to move it. Downpour is made by Jeffrey L. Carrier, and support@carrierpress.com reaches him."),

    # ---- Runs in a browser today ----
    dict(n=31, slug="planfinder", name="Plan Finder",
         blurb="Guided Medicare Advantage comparison. Compares plan premiums, estimated drug costs, drug coverage and other details, including whether a plan covers the drugs somebody already takes. No enrollment, no commission. Carrier Labs licenses comparison software to agencies. We don't generate leads, sell plans or submit enrollments.",
         status="browser", shape="b2b", price="Licensed to agencies",
         tag="No cost to agents at a licensed agency. The agency pays the licence.",
         free="The sample comparison is open to anyone, with no account and no email address.",
         note="Sample data is invented on purpose. The sample uses invented carriers, plans and coverage.",
         link="https://carrster43.github.io/planfinder-web/sample", link_label="Open the sample comparison"),

    dict(n=14, slug="throughthegate", name="Through the Gate",
         blurb="Shows the structured record a resume parser actually keeps, and, more to the point, everything it threw away.",
         status="build", shape="sub", price="$19.99/mo, or $44.99 for 90 days",
         free="One resume, parsed in full, free. You see the whole record before you decide anything.",
         note="Priced by the month because a job search ends. Most people need it for about three."),

    # ---- Finished software, listing staged, not yet submitted ----
    dict(n=42, slug="whoserves", name="Who Serves",
         blurb="Everyone who governs your address, on one screen: the districts, the offices, the names, and when each of them is next up for election.",
         # Free with ads on the web since 2026-11-22 (author: "Who Serves and
         # Zodiac ... all free, but they got to watch the ad videos"). Every
         # subscriber tool opens free; the subscription now only turns the ads
         # off (commerce.py). The App Store build is unchanged.
         status="soon", shape="sub", price="Free, or $2.99/mo or $39.99/yr to keep ads off",
         # Matched to HomeRule HEAD 2026-10-03 (Paywall.tsx ALWAYS_FREE, docs/description.txt):
         # the lookup is free forever, there is NO trial, and the subscription
         # sends no change notices. `tag` replaces the generic subscription-trial
         # line on the card and the landing page, which would be false here.
         free_label="Free to use",
         free="Any US address, every government, every office and officeholder, every source and check date, and your election dates. Up to eight saved addresses, what changed since you last looked, recent votes and filings for your members of Congress, a letter addressed to any officeholder you pick, and the sourced record to share. No account. Ads have not started.",
         # Site fix 2026-11-30 (HomeRule R17 H14): no promo and no AdSense id ship.
         tag="Everything is free in your browser. Ads have not started; a key keeps them off once they do.",
         note="",
         # The cautious visitor's questions, answered before they pay. Each answer
         # is read from HomeRule (lib/webLicense.web.ts, lib/entitlement.ts,
         # components/Colophon.tsx) or the privacy page. No refund line: none is
         # published. 2026-11-04.
         seo=dict(
             title="Every Officeholder for Your US Address, Sourced | Who Serves",
             desc="Type a US address and see every government with authority there and who holds each office, with a source and check date on each name. Free, no account.",
             faq=[
                 ("Who makes Who Serves, and does it take a political side?",
                  "Carrier Labs LLC, with no advertising and no investors. It is not a government service and not affiliated with any agency, party or campaign. There is no rating, score, grade or endorsement of anyone, and none will be added. It shows the record and leaves the judging to you."),
                 ("Where does each fact come from, and how fresh is it?",
                  "Every name shows where it was read and when it was last checked. Districts come from the US Census Bureau, Congress from the Senate and the Clerk of the House, state legislators from Open States, which compiles them from the states, and county offices from the county or a statewide directory. Congress and the state legislatures are read again every week. When a check is too old, or an election has passed since, the app says so rather than vouching for the name."),
                 ("What is free?",
                  "Looking up any US address, every government, office and officeholder, every source and check date, and your election dates, with no account. That stays free with or without a subscription. There is no free trial of the subscription, because the record itself is what is free; open the app and try any address first."),
                 ("Exactly what is charged, and does it renew?",
                  "On the web, $4.99 a month or $39.99 a year, whichever you pick at Gumroad's checkout. Gumroad takes the payment. It renews automatically until you cancel. Your license key is on the Gumroad receipt, and you paste it into the app in any browser you use. A web subscription opens the subscriber tools in browsers, not in the iPhone app."),
                 ("How do I cancel, and what happens after?",
                  "Cancel any time from your Gumroad receipt or library. The subscriber tools stay open for the time you already paid for, then close once Gumroad reports the subscription ended, which the page checks about once a day. A failed renewal payment closes them the same way. Looking up addresses stays free, and addresses you saved stay readable."),
                 ("What happens to my address?",
                  "It goes to the US Census Bureau's geocoder to find your districts, and nowhere else. Nothing you look up is kept. If you subscribe and save an address, it stays in your own browser until you delete it. There is no account and no server of ours. The privacy policy has the details."),
                 ("How do I reach a person?",
                  "Write to support@carrierpress.com, for a correction or a question, before or after paying."),
             ])),

    # 2026-11-17: Flare hosts Perimeter (the Perimenopause section) and Titrate's
    # dose log (the Doses section), Flare b13c911. Titrate stays its own product.
    dict(n=1, slug="flare", name="Flare",
         blurb="A symptom log for PCOS, endometriosis, fibromyalgia, autoimmune conditions and perimenopause, with a Doses section for anyone on a GLP-1 medicine and a Record section that files visit summaries and lab reports into one dated timeline. Finds what tends to happen together and prints a summary for the doctor.",
         status="soon", shape="sub", price="$7.99/mo or $59.99/yr",
         free="Log freely for 30 days and keep logging after. One doctor summary, free.",
         note="Flare finds patterns across what you record. It does not diagnose, explain or treat anything, and it is not a medical device."),

    # 2026-11-17: Books for One hosts Doorstop as its Rentals section (SoleLedger
    # 03c1479), included in every key (author 2026-11-17). Doorstop stays its own product.
    dict(n=10, slug="soleledger", name="Books for One",
         blurb="A freelancer's books: income, deductions, quarterly estimates and 1099 reconciliation, with a Rentals section for a landlord's units and their Schedule E.",
         status="soon", shape="sub", price="$14.99/mo or $143.99/yr",
         free="Track income and expenses for one quarter, free. The ledger is yours either way.",
         note="It never applies a tax rule to you. You enter your own annual target and it does the arithmetic."),

    dict(n=39, slug="porchlight", name="Porchlight",
         blurb="The opt-in map of which houses are giving out candy on the night. Forked from Potluck, and the only thing here with a date it cannot negotiate.",
         status="build", shape="once", price="Free to trick-or-treat",
         free="The map is free for everyone walking the street. It always will be.",
         note="Targeted at Halloween 2027. The revenue is the organizer side, not the map: $14.99 per event, once."),

    # ---- Built, ranked by the demand model ----
    dict(n=2, slug="titrate", name="Titrate",
         # 2026-11-15: the old blurb promised "plateau interpretation", which the
         # app removes on purpose (Titrate README: no dose guidance, no plateau
         # interpretation, no triage).
         blurb="A GLP-1 companion. Side effects counted against each dose increase, protein and fibre targets sized to your weight, and a weight record worth taking to an appointment.",
         status="build", shape="sub", price="$14.99/mo or $143.99/yr",
         free="Log doses and side effects free, indefinitely. The chart that puts them together is the paid part.",
         note="It organises what you record against your own dose history. It does not advise on dosing."),

    dict(n=12, slug="doorstop", name="Doorstop",
         # 2026-11-16: the old blurb said "ending in a clean Schedule E"; the app
         # exports plain Schedule E working papers for a preparer and fills in no
         # form (Doorstop lib/ledger.ts buildExport).
         blurb="The one to six unit landlord's ledger, ending in Schedule E working papers for whoever files your return.",
         status="build", shape="sub", price="$14.99/mo for 1-3 units, $24.99/mo for 4-6",
         free="One unit, one full year, free. Enough to see whether the Schedule E comes out right.",
         note="It never applies a tax rule. It checks rather than assumes."),

    # 2026-11-17: hosts House Ledger as its Home section (PaperTrail 6defc57).
    # Price unchanged; House Ledger never sold anything.
    dict(n=29, slug="papertrail", name="Paper Trail",
         blurb="Receipts, warranties and policies photographed into structured facts, with a calendar reminder before something lapses, and a Home section for the house's equipment, its upkeep and the service record you hand over at sale.",
         status="build", shape="sub", price="$7.99/mo or $69.99/yr",
         free="Twenty documents, free, kept forever. Alerts on all of them.",
         note="The paid tier is unlimited documents and the search across them."),

    dict(n=4, slug="vetpocket", name="Vet Pocket",
         blurb="Pet records, plus an answer to whether this is an emergency visit or it can wait until Monday, with a cost range attached to each path.",
         status="build", shape="sub", price="$9.99/mo or $79.99/yr",
         free="One animal, complete records, free forever.",
         note="The triage answer is a range of what the visit tends to cost, not a diagnosis."),

    # 2026-11-17: Perimeter is Flare's Perimenopause section now (folds.py). Its
    # page stays because its founding access is still on sale (author
    # 2026-11-17), so this row says what the section is and what Flare costs.
    # The App Store era price was $14.99/mo or $143.99/yr.
    dict(n=3, slug="perimeter", name="Perimeter", headline="Perimeter is part of Flare now.",
         blurb="Thirty-six perimenopause symptoms in five groups, including the ones nobody connects to it, and a script for the appointment, as the Perimenopause section of Flare.",
         status="build", shape="sub", price="Flare: $7.99/mo or $59.99/yr",
         tag="The Perimenopause section comes with Flare, at Flare's price, on the web.",
         free="The full symptom list and one appointment script, free.",
         note="Choose Perimenopause when you start Flare. You log the symptoms that happened with a tap, so a symptom you did not tap did not happen, and you say what your cycle is doing. Flare looks across your days for what tends to happen together, and builds a script of what to say at the appointment beside its one-page report."),

    dict(n=23, slug="threshold", name="Threshold",
         # 2026-11-15: the old blurb said "ten apps"; the corpus covers six apps
         # (YouTube, Roblox, TikTok, Instagram, Discord, Snapchat) plus devices,
         # consoles and home internet (Threshold lib/types.ts PLATFORM_LABELS).
         # 2026-11-17: hosts Signal Check as the Agreement section (Threshold
         # a92f0df), web only, included in the price per child (author 2026-11-17).
         blurb="Every parental control that applies to one child's age, across phones, tablets, computers, consoles, six apps and home internet, in the order that matters. For a teenager, an agreement you both say yes to comes after the setup.",
         status="build", shape="once", price="$28.99 per child",
         free="See the whole checklist for your child's age before you pay for anything.",
         note="One payment per child, never a subscription. The job is done in an afternoon and should not bill monthly for the rest of the year."),

    dict(n=9, slug="firstday", name="FirstDay",
         blurb="Paste in the school emails and add the PDFs. Get back one calendar, one supply list and one form tracker.",
         status="build", shape="sub", price="$7.99/mo or $59.99/yr, or $49.99 for the school year",
         free="One child, one term, free.",
         note="Seasonal by nature. Most families need it in August and again in January."),

    dict(n=5, slug="pillproof", name="PillProof",
         # 2026-11-17: hosts the family Updates feed and Appointments (PillProof
         # 4035984). 2026-11-20: on the web as a log with no health claims
         # (author), PillProof ae178d7: every word below checked against it.
         blurb="A medication log for the person you look after: each dose marked taken or skipped, with the time and whose word it is, plus updates and appointments that say who is doing what. It records; it does not advise.",
         status="build", shape="sub", price="$7.99/mo or $69.99/yr",
         free="The sample on this page is a real summary from PillProof's own code, for an invented family.",
         note="Not a medical device. It does not check interactions or advise on doses, and the box and the pharmacist are always right."),

    dict(n=7, slug="thebinder", name="The Binder",
         blurb="The if-something-happens file: where the will is, which accounts exist, who to ring and what you want, encrypted with a passphrase only you know.",
         status="build", shape="once", price="$99 once",
         free="The whole vault and the whole checklist.",
         note="A vault and a checklist you keep. Nothing is released to anyone automatically: tell one person you trust where the Binder is and where the passphrase is written down."),

    dict(n=17, slug="stuck", name="Stuck",
         blurb="Homework help built to ask, not tell: the tutor is told never to give a step of your child's own problem. Parents can read every session.",
         status="build", shape="sub", price="$9.99/mo or $79.99/yr",
         free="The sample on this page shows exactly what is sent for a turn.",
         note="Each reply is meant to be a single question. It can slip, which is why every session is there for you to read."),

    dict(n=15, slug="scope", name="Scope",
         blurb="Quote to signed statement of work to change order, for solo service providers. Makes raising a change order unemotional.",
         status="build", shape="sub", price="$24.99/mo or $239.99/yr",
         free="Three documents a month, free, fully signable.",
         note=""),

    dict(n=28, slug="errand", name="Errand",
         blurb="Researches, drafts, fills the form, and stops at the confirm button. Assistive, not autonomous.",
         status="build", shape="sub", price="$24.99/mo or $239.99/yr",
         free="Five errands a month, free.",
         note="It stops at the confirm button. Every time, on purpose."),

    dict(n=30, slug="quiet", headline="Search the way you remember it.", name="Quiet",
         blurb="The personal record that never leaves the device. No account, no sync, and no code that sends what you write anywhere.",
         status="soon", shape="once", price="$49.99 once", free_label="Try it",
         free="Your first 10 entries. Search, export and delete keep working after that, so nothing you wrote is ever held back.",
         note="The purchase removes the limit for good. There is no server to pay for, so there is nothing to bill you monthly for: your journal lives in a database on your phone and nowhere else."),

    dict(n=26, slug="houseledger", name="House Ledger",
         blurb="The home's service record: systems, ages, warranties, contractors. Built so it hands over cleanly at sale.",
         status="build", shape="sub", price="$14.99/mo or $143.99/yr",
         free="Ten records, free, kept forever.",
         note=""),

    dict(n=27, slug="pantry", name="Pantry",
         blurb="Inverts the meal planner. Starts from what is already in the house and what expires first, rather than from a recipe you have to shop for.",
         status="build", shape="sub", price="$6.99/mo or $59.99/yr",
         free="The whole pantry and the expiry order, free. Always.",
         note=""),

    dict(n=20, slug="thirdplace", name="Third Place",
         blurb="Recurring low-commitment gatherings. One tap to say you are coming, and an honest count of who actually turns up regularly. Explicitly not dating.",
         status="build", shape="sub", price="$14.99/mo or $143.99/yr per host",
         free="Free for everyone attending, forever. Only the host pays.",
         note=""),

    # Potluck (author 2026-11-22: "Add a paid unlock", then "Yes, build it" to
    # Documents/POTLUCK_WEB_DESIGN_2026-11-22.md): one organiser's key opens a
    # street, $4.99 a month or $39.99 a year; every neighbour joins free with
    # the card through their door. Every claim checked against Potluck 4fc24f6
    # (lib/webStreet.ts, lib/gate.web.ts, the .web.tsx screens, docs/WEB_API.md)
    # and AppGate 43e0371 (src/potluck/). The October map is not on the web.
    dict(n=21, slug="potluck", name="Potluck", headline="Your street, organised. Your neighbours join free.",
         blurb="Your street's noticeboard for organising things and lending things. One organiser opens the street and puts a card through every door; each neighbour types the code and is on it, free. No address is asked for or kept.",
         status="build", shape="sub", price="$4.99 a month or $39.99 a year per street",
         free_label="Free to neighbours",
         free="Every neighbour joins free with the card through their door and uses the whole street free, for as long as it runs. Anyone can look round a sample street and plan a first happening in their browser before buying.",
         note=""),

    dict(n=19, slug="fluenthour", name="Fluent Hour",
         blurb="One spoken scenario a day, ten minutes. No lessons, no streaks, no gems, no owl.",
         status="build", shape="sub", price="$17.99/mo or $119.99/yr",
         free="Seven scenarios, free. One a day, same as the paid tier.",
         note=""),

    dict(n=6, slug="relay", name="Relay",
         blurb="A shared care record that replaces the seven-sibling group chat with a typed update feed, so nobody has to scroll to find out what happened.",
         status="build", shape="sub", price="$19.99/mo or $191.99/yr per household",
         free="Three people, free. Enough to find out whether the family will actually use it.",
         note=""),

    dict(n=8, slug="handoff", name="Handoff",
         # 2026-11-20: on the web (author "A, creator covers, ship at my risk"):
         # the shared record is held by the gate, one per arrangement; the
         # creator's key pays, the invited parent joins free and needs a key
         # only to export. The old "exports in a form a court will accept" is
         # gone: nobody qualified has reviewed the export's wording, so the
         # page says what it does and does not prove instead. Every word below
         # checked against Handoff 3bbd297 and AppGate f23bb86.
         blurb="One record of the arrangement between two parents, kept by neither of them: messages neither of you can edit or delete, expenses with the share asked of the other parent, and a calendar of which parent has each child on each day. It exports the whole record for a period, says plainly what that does and does not prove, and anyone can check an export at carrierpress.com/handoff/verify/.",
         status="build", shape="sub", price="$14.99/mo or $143.99/yr per parent",
         free="The sample on this page is a real export from Handoff's own code, for an invented family.",
         note="Not legal advice, and not a substitute for a lawyer or for anything a court has ordered you to use."),

    dict(n=16, slug="tradedesk", name="Trade Desk",
         # 2026-11-17: hosts Scope (TradeDesk f4d5f87): scope and change orders on a job.
         # 2026-11-19: the electrical code answers fold in as a Code section, and the
         # price is $19.99/mo or $191.99/yr (author 2026-11-19, lowered for the web
         # version, which has no card payment link).
         # 2026-11-23: the decision log folds in as the Decisions card on each job and
         # the weekly update (TradeDesk be7d0a4).
         blurb="Field service for one person with a van. Under sixty seconds of admin per job, usable with gloves on, with the scope, the change orders and a record of who decided what on each job, and electrical code answers that carry the article number.",
         status="build", shape="sub", price="$19.99/mo or $191.99/yr",
         free="Ten jobs, free, with invoicing.",
         note="Each job can carry its scope: what is included, what is not, and what the price assumes. A change the customer asks for becomes a change order, drafted for you when there is a signal, priced line by line, and signed by the customer typing their name. Once signed, it goes onto an invoice that has not gone out yet in one tap. Every decision on the job is logged with who made it, how and when, and the weekly update to the customer writes itself from that log."),

    dict(n=13, slug="cancelled", headline="Every charge, priced by the year.", name="Canceled",
         blurb="Finds every recurring charge in your bank statement, on your own device, ranks them by what they cost you a year, and shows you where to cancel. One payment, never a subscription, which would rather defeat the point.",
         status="build", shape="once", price="$38.99 once", free_label="Try it",
         free="Two invented examples show it working before you open anything of your own, and nothing from them is saved. Then open a statement and see every recurring charge and what each costs you a year, plus where to cancel the most expensive one it knows. The unlock shows where to cancel the rest.",
         note="Where to cancel every charge it knows, as many on your tracking list as you like, every way to cut your spending, how long an emergency fund takes, and your progress month to month. It works from your statement alone and never asks for your bank login.",
         limits="Your statement is read in your browser and never uploaded. You can test that: load the app, turn off your Wi-Fi and mobile data, then open a statement, and it reads the same. There is no account and no bank login. Your lists stay in that browser, so clearing its data loses them. Canceled is made by Carrier Labs LLC. Questions go to support@carrierpress.com."),

    dict(n=18, slug="homeroom", name="Homeroom",
         blurb="Homeschool compliance measured against the family's own state rules, assembling the portfolio as the year goes.",
         status="build", shape="sub", price="$8.99/mo or $79.99/yr, or $69.99 for the school year",
         free="A term in progress in Pennsylvania, run through the app's own rules, is shown on this page.",
         note=""),

    dict(n=24, slug="signalcheck", name="Signal Check",
         blurb="Teen wellbeing the teen agreed to. Consent-first, with autonomy earned back on a visible schedule.",
         status="build", shape="sub", price="$14.99/mo or $143.99/yr",
         free="The consent agreement and the schedule are free to set up and read.",
         note="Waiting on a COPPA review it is not going to skip."),

    dict(n=22, slug="waitlist", name="Waitlist",
         blurb="Structured self-guided CBT and a fortnightly symptom check, for the months between a referral and a first appointment.",
         status="build", shape="b2b", price="Licensed to clinics",
         free="Free to every person using it. The clinic or the university pays.",
         note=""),

    dict(n=25, slug="permitpath", name="Permit Path",
         blurb="Per-jurisdiction permit checklists, department by department tracking, and a timeline built from what actually happened rather than what was promised.",
         status="build", shape="b2b", price="$48.99 per application",
         free="The checklist for your jurisdiction is free to read before you file anything.",
         note=""),

    dict(n=33, slug="gedcompletion", name="GED Completion",
         blurb="A completion engine, not a question bank. Diagnostic-first, no streaks, with a caseworker dashboard. Aimed at the roughly forty percent who start testing and never finish.",
         status="build", shape="b2b", price="Contract-priced",
         free="Free to every student. The board, the facility or the employer pays.",
         note=""),

    # 2026-11-21: on the web (author, "One key = one case"): free to open, every
    # finding free, a key drafts the letters for one case. The user types the
    # figures (nothing is photographed on the web). Every word below checked
    # against Crosscheck lib/detect.ts, lib/letter.ts, lib/caseKey.ts and
    # lib/localStore.ts, and AppGate 2a027e8 (src/crosscheck.js). No
    # out-of-network or coding findings exist, so none are claimed.
    dict(n=11, slug="crosscheck", headline="See where your medical bill and your EOB disagree.", name="Crosscheck",
         blurb="Free to open: type in the figures from a medical bill and your insurer's statement. Crosscheck lists every place the bill and the Explanation of Benefits disagree, largest amount first, with the exact figures from each. A key drafts the letters for that case, ready for you to send.",
         status="build", shape="once", price="$39.99 per case",
         free="Open Crosscheck, type the figures from the bill and the EOB, and see every finding at no cost. It checks five things: a bill above what the EOB says you owe, bill lines that do not add up to the total, the same line charged twice, EOB figures that do not add up, and service dates that do not match. Each finding says whether it is plain arithmetic or worth asking about.",
         note="Not legal or medical advice. Crosscheck compares figures; it does not review coding or judge your care."),

    # Spellbright (2026-11-22, author: "free, with ads" or "$2.99 a month ... no
    # ads"): a word game for children on the web, free to play with a short ad
    # between games; the membership only turns the ads off. AppGate 2bf544a
    # (freeApp, sub fiDDKpZNk1CGHwUNEcluVg== + Access). Every word checked
    # against Spellbright 356216d: app/index.tsx (the modes), lib/ages.ts and
    # components/ui.tsx (ages 4 to 12 and Grown-up), lib/profile.ts (generated
    # names), lib/whatsword.ts and lib/crossword.ts showsPoints (stars for ages
    # 4 to 5), lib/ads.ts and lib/adBreak.ts (when an ad may show, child tags,
    # no ad script with a live key), lib/speech.ts and lib/voice.ts (recorded
    # clips, then the browser's best voice). n=48: Spellbright has no registry
    # number (REGISTRY.md ends at 44), and 46 and 47 are used on this site.
    # Never the trademarked board game's name, never the old working name,
    # never "safe".
    dict(n=48, slug="spellbright", headline="Word games set to your child's age.", name="Spellbright",
         blurb="A word game for children aged 4 to 12, free in your browser. A tile board against friendly robots or the family, crosswords, word search, Word Ladder, What's the Word? and more, set to each child's age, with help that is always free.",
         status="build", shape="sub", price="Free, or $2.99 a month with no promos",
         free_label="Free to play",
         free="Every mode, at every age, free in your browser: the adventure map, a robot or up to four people on one tile board, Crossword, Letter Crossword, What's the Word?, Word Ladder, Silly Sentences, Word Search, Mystery Word, Scramble, and practice for this week's spelling words. Help is always free. A short promo for Carrier Press books and apps shows now and then, only between games.",
         note=""),

    # ---- Specified in full, not started ----
    dict(n=32, slug=None, name="Carrier Press",
         blurb="The business of being an author: query to agent match to submission to rights to direct-to-reader, in one place that knows what was sent where and when.",
         status="design", shape="sub", price="$29-79/mo", free="", note=""),

    dict(n=40, slug=None, name="Carry",
         blurb="One dated timeline of conditions, medications, labs and who said what when, extracted from portals and paper.",
         status="design", shape="sub", price="$14.99/mo or $143.99/yr", free="",
         note="It will organise. It will never interpret."),

    dict(n=38, slug=None, name="AI Integrator",
         blurb="The connection layer between an assistant and the tools that already hold the work: auth, scopes, a capability catalog, and an audit log of every action taken and on whose authority.",
         status="design", shape="b2b", price="$99-499/mo", free="", note=""),

    # Cast reworked 2026-10-05 to the author's model (2026-10-04): his books
    # sold one at a time at audiobook prices ($6.99 floor), and a subscription
    # ($22.99/mo, $109.99/yr, 3-day free trial) for the listener's own EPUBs.
    # The $19.99 all-books unlock is retired.
    # Updated 2026-11-04 for the open web sale: the page must say what a browser
    # gets before anyone pays. Since 2026-11-20 that is the natural Kokoro voices
    # made in the browser (Cast 883d6a3), with the browser's own voices until then. Every FAQ answer
    # is lifted from the web build (Cast lib/web-notes.web.tsx) or the privacy
    # page; nothing is new fact, and no refund policy is stated because none has
    # been decided.
    dict(n=37, slug="cast", headline="Every character, in their own voice.", name="Cast",
         blurb="Press Play and the book is performed: a narrator, and a voice of its own for every character. Natural voices, made right in your browser after one download of about 90 MB. Hear the opening of any book on the 84-book shelf before you buy, or add EPUB files of your own.",
         status="soon", shape="sub", price="Books from $6.99 · Your own books $22.99/mo",
         tag="In the iPhone app, when it is out: shelf books are bought one at a time, and your own books are $109.99 a year or $22.99 a month, with a 3-day free trial. Cancel before it ends and nothing is charged.",
         free_label="Try it",
         free="The opening of every shelf book, usually the first chapter or two, and the first chapter of every book you add. In your browser, with no account and no email.",
         note="A license to listen to one book in full, not an audio file and not a copy of the book. 84 books on the shelf: 52 Carrier Press originals, the three American Firsts and 29 classics, and every card says how fully it is cast. It creates no audiobook edition, which keeps the free Audible route open on every title.",
         limits="In a browser Cast makes the same natural voices as the iPhone app, a different one for the narrator and each character, after one download of about 90 MB. They are computer made, not recordings of narrators. Until the download finishes, the computer voices your browser and device already have read instead, and how those sound depends on the browser. Press Play on any book to hear them before paying. Cast needs a connection to open a book, and a browser can stop speaking when a phone locks or the tab goes to sleep, so keep the page open while you listen. Your place stays in the browser you use.",
         link="/audio/", link_label="See the catalogue",
         seo=dict(
             title="Cast: Books Performed, a Voice for Each Character | Carrier Press",
             desc="Hear a book performed with a narrator and a voice for each character, in your browser. Every book's opening plays free, with no account. Natural computer voices made in your browser, and every card says how fully it is cast.",
             faq=[
                 ("Who makes Cast?",
                  "Carrier Labs LLC, with no investors and no advertising. To reach a person, write to support@carrierpress.com."),
                 ("Are these real narrators?",
                  "No. They are computer voices, not recordings of actors or narrators. In a browser Cast makes the same natural voices as the iPhone app, in the browser itself, after one download of about 90 MB, and gives the narrator and each character a voice of their own. Until the download finishes, the voices your browser and device already have read instead, and those vary by browser. Each book's card says how fully it is cast."),
                 ("Can I hear a book before I pay?",
                  "Yes. Every book's opening plays free in your browser, with no account and no email. Each card says how long its opening is. What you hear is what a license opens the rest of."),
                 ("What exactly am I charged?",
                  "A book from the shelf is one payment, from $14.99, with the price on its card. It never renews. Your Own Books, which plays EPUB files you add, is a membership: one week free for new members, then $22.99 a month or $109.99 a year, renewing until you cancel. It does not open the shelf books, and neither is part of Carrier Press Access. Gumroad takes the payment."),
                 ("How do I cancel the membership?",
                  "In your Gumroad library, before the trial or the period ends. A cancelled membership runs to the end of the period you paid for. When it ends, the books you added stay in your browser and the first chapter of each still plays."),
                 ("What is coming to the membership?",
                  "The Cast Library: tens of thousands of classics you can search by any word, a title, an author or a subject, each performed with its own cast. It opens on the web first and comes with the Your Own Books membership. When a search finds a classic with a Carrier Press edition on the shelf, Cast opens that edition."),
                 ("What happens to files I add?",
                  "An EPUB you add is read inside your browser and never uploaded. Cast keeps the script it makes, in that browser, and not the file. Remove deletes it, and so does clearing the site's data. Adding a book is free and its first chapter plays free."),
                 ("Where is my key, and what if I come back later?",
                  "Your license key is on the Gumroad receipt email. Open Cast, tap I have a key, and paste it; it opens the book it was bought for. There is no account: your place and your opened books are kept in the browser you use, so in another browser, or after clearing site data, paste the same key again. Your place does not follow you there."),
             ]),
    ),

    # Endorsed, added 2026-10-27 (author approved the pricing proposal). Web sale
    # live since 2026-10-21 by Gumroad membership; price decided 2026-10-20.
    # Free part from Endorsed docs/PLAN.md.
    dict(n=47, slug="endorsed", headline="Every transport credential, one study app.", name="Endorsed",
         blurb="Study guides and practice tests for the CDL and the credentials around it: HazMat, passenger and school bus, TWIC, drone, pilot, vessel captain, rail and more, with the source named under every answer.",
         status="browser", shape="sub", price="$4.99/mo or $49.99/yr, or $29.99 once",
         tag="A subscription or one payment, open in a browser today. The iPhone app is not out yet.",
         free_label="Try it",
         free="The first study section and 10 practice questions of every pack, free, in your browser.",
         note="19 packs and 828 practice questions, from the CDL general test, air brakes and combination vehicles through HazMat, drone, pilot, captain, rail and FEMA. Every answer names its source: the federal rule, the FEMA course text, or your state's law or manual where the state sets it. Every pack was checked item by item by a reviewer who did not write it. Nothing is copied from a state manual.",
         # Search copy (2026-11-02). Every FAQ answer below is lifted from the
         # Endorsed landing page and its support page (/endorsed/); nothing is new fact.
         seo=dict(
             title="CDL Practice Test and Permit Test Prep | Endorsed",
             desc="Free CDL practice test questions in your browser: 828 across 19 packs, from general knowledge to HazMat, with the source named under every answer.",
             h1="CDL practice test and permit test prep, with the source behind every answer",
             faq=[
                 ("Is there a free CDL practice test?",
                  "Yes. The first study section and the first 10 practice questions of every pack are free in your browser, along with the engine compartment part of the pre-trip examiner. No account and no email are needed. A subscription opens every pack."),
                 ("What does Endorsed cost?",
                  "On the web it is $4.99 a month or $49.99 a year, sold through Gumroad. One subscription opens every pack, including packs added later. Your license key is on the Gumroad receipt email; paste it into the unlock screen once in each browser you study in."),
                 ("Which CDL tests does it cover?",
                  "Endorsed has 19 packs and 828 practice questions. On the CDL side that includes General Knowledge, Air Brakes, Combination Vehicles, HazMat, Passenger, School Bus, Tank Vehicle, and Doubles and Triples. The shelf also has TWIC, FAA Part 107 Remote Pilot and Private Pilot, USCG Captain (OUPV), Locomotive Engineer and Conductor, and the FEMA NIMS and ICS core courses."),
                 ("Will it help me prepare for the CDL permit test?",
                  "Endorsed is study preparation for the CDL knowledge tests, with a study guide and practice questions in each pack. It is not the exam and it does not issue anything: your state licensing agency gives the tests. Where a figure comes from a state manual rather than a federal rule, the app marks it and tells you to check your own state's manual, because that is what you will be tested on."),
                 ("Where do the answers come from?",
                  "Every answer names the federal rule, FEMA course or state law it rests on, for example 49 CFR 383.91(a). Every pack was checked item by item against its cited text by a reviewer who did not write it. Nothing is copied from a state manual."),
                 ("Can I practise the pre-trip inspection?",
                  "Yes. The CDL packs have a pre-trip examiner: you say each item out loud, as you would to an examiner, and tick it off. The engine compartment part is free."),
                 ("Do I need an account or an app download?",
                  "No. Endorsed opens in a browser at carrierpress.com/endorsed/app. Your progress is kept in the browser you study in, not on a server, so it does not follow you to another browser or device. The iPhone app is not out yet."),
                 ("How do I cancel?",
                  "Cancel from your Gumroad library. Cancelling does not close the packs straight away: you keep them for the days you have already paid for."),
                 ("Who makes Endorsed?",
                  "Carrier Labs LLC, with no advertising and no investors. It is not connected to any government agency. Write to support@carrierpress.com with any question."),
                 ("Can I try it before I pay anything?",
                  "Yes, with no account and no email. Open any pack and use its first section and first 10 questions. You see the price, the renewal and how to cancel before you can subscribe, and the checkout is on Gumroad, so your card details never reach Endorsed."),
             ]),
    ),

    # Bench (author 2026-11-22: "Build Bench now", "all as add-ons", price
    # "$19.99/mo, $191.99/yr"): AI desks run by named operators. The Author desk
    # (the Carrier Press SaaS concept, folded in) is the base desk; every other
    # desk is an add-on and none is open yet. Every claim checked against Bench
    # e82f4f4 (gate/bench-desks.mjs, lib/flags.ts, lib/history.ts, the no-send
    # test) and AppGate 06abd4b (src/ai/bench.js: 10 runs a day per desk).
    # Credits and votes from the 2026-10-19 brief are NOT built: never claimed.
    # 2026-11-23: Errand folded in as the Errands desk (author: "fold Errand into
    # Bench as a desk", "It's going to be one app", "Bench key opens both"),
    # Bench 1eda159, AppGate ca21234 (gate 0d0fa625). Errand's row stays below as
    # the record; folds.FOLDED takes it off the site.
    dict(n=46, slug="bench", headline="AI desks run by people who know the trade.", name="Agent Desk",
         blurb="Each desk is built and run by someone who knows the work, with its own checks. One key opens two: the Author desk, for listing copy, front and back matter, back-cover copy and pitches for a self-published book, and the Errands desk, which plans the errand you have been putting off and stops where you take over.",
         status="build", shape="sub", price="$19.99 a month or $191.99 a year",
         free="The samples on this page show exactly what is sent, what the checks catch and which plans are refused.",
         note="Agent Desk drafts. It never sends, posts or files anything for you."),

    dict(n=34, slug=None, name="Rough-In",
         blurb="The code answer for electricians with the article number attached, refusing to answer when it cannot cite one.",
         status="design", shape="sub", price="$19.99/mo or $191.99/yr", free="", note=""),
]


# The default trial lines (author, 2026-09-25: "use a short trial default for
# all cards"), then three days for every trial (author, 2026-09-26). The
# subscription line matches its price tag; the one-payment line is below.
SUB_TRIAL = ("Three days of everything, then the subscription. Cancel before "
             "it ends and nothing is charged.")
# Three days (author, 2026-09-26). "Then the price above", not "unlocks it for
# good": Crosscheck is priced per case.
ONCE_TRIAL = "Three days of everything, then the price above."

# Safety carve-out: the answer stays free, only saving or practice is sold.
SAFETY_FREE = {"boatready", "nightwatch", "channelmarks"}


# The web apps behind the server paywall (author 2026-11-05). Their pages sell
# the key and show a sample (app_proofs.py); nothing about them is free.
# Shows a free trial, which the web version does not have.
HIDDEN_SHOTS = {"cast": {"store-2"}}
GATED_APPS = ("endorsed", "boatready", "whoserves", "conceptionzodiac", "cancelled", "downpour", "cast",
              "flare", "soleledger", "quiet", "threshold", "papertrail", "throughthegate", "vetpocket",
              "thebinder", "firstday", "tradedesk", "pantry", "fluenthour", "homeroom", "stuck", "pillproof",
              "handoff", "crosscheck", "spellbright", "potluck", "bench")
# A gated app that opens with no key (AppGate `freeApp`): the key buys one part
# of it, never the way in. Crosscheck (author 2026-11-21, "One key = one
# case"): the comparison and every finding are free; a key drafts the letters
# for one case. Its page leads with opening it, and its free line is printed.
# Spellbright (author 2026-11-22): every mode is free, with ads between games;
# the key only turns the ads off, and it is entered on the key page.
# Potluck (author 2026-11-22): a sample street opens free; the key opens the
# organiser's real street, and is entered on the key page.
# Who Serves and Conception Zodiac (author 2026-11-22): free with ads on the
# web; the key only turns the ads off, and it is entered on the key page.
FREE_TO_OPEN = {"crosscheck", "spellbright", "potluck", "whoserves", "conceptionzodiac"}
# Free apps that carry the promo slot (author 2026-11-22: "free apps ... got to
# watch the ad videos"; author 2026-11-25: no third party ads until the Google
# publisher account is resolved, so the slot shows our own books and apps). Their
# pages never say "no advertising", and never say the promos pay for the app.
AD_SUPPORTED = {"spellbright", "whoserves", "conceptionzodiac"}


def free_tier_rule(app):
    """
    The line under an app's price: what you can try before paying.

    AUTHOR RULE, 2026-09-25: apps are not free unless the purchase earns, so
    every card defaults to a SHORT TRIAL of a paid app, never a free tier.
    The per-row `free` strings above are the older, more generous caps; they
    are kept as a record but no longer printed, except where noted below.

    Three kinds of row keep their own hand-written line:

      free_label   The row was already tightened to a taste by the author
                   (Conception Zodiac, Downpour, Quiet, Canceled).
      who pays     b2b rows and "Free to ..." prices (Porchlight, Potluck,
                   Waitlist, GED): the person using it is not the buyer, so a
                   trial would misstate the business, not tighten it.
      SAFETY_FREE  Boat Ready's legally required safety list, and (author,
                   2026-09-26) identifying lights in Night Watch and reading
                   marks in Channel Marks. The purchase buys saving or
                   practice, never the answer somebody needs on the water.
    """
    if app.get("slug") in GATED_APPS:
        return app.get("free", "") if app.get("slug") in FREE_TO_OPEN else ""
    if app.get("free_label") or app["shape"] == "b2b" \
            or app.get("price", "").startswith("Free to") \
            or app["slug"] in SAFETY_FREE:
        return app.get("free", "")
    if app["status"] == "design":
        return ""
    return SUB_TRIAL if app["shape"] == "sub" else ONCE_TRIAL


def free_label(app):
    """The heading for that line. Only a hand-written row may say otherwise."""
    if app.get("free_label"):
        return app["free_label"]
    if (app["shape"] == "b2b" or app.get("price", "").startswith("Free to")) \
            and re.search(r"\bpays\b|\bfree (?:for|to) (?:every|everyone)",
                          app.get("free", ""), re.I):
        return "Who pays"
    if app["slug"] in SAFETY_FREE:
        return "Always free"
    if app["slug"] in FREE_TO_OPEN:
        return "Free to open"
    return "Try it"


BADGE = {
    "live":    ("On the App Store",  "live"),
    "browser": ("Runs in a browser",  "browser"),
    "soon":    ("Coming soon",        "soon"),
    "build":   ("Coming soon",        "soon"),
    "design":  ("In design",          "design"),
}

# Copy pass 2026-11-21 (author "Yes"): what is ready, then one warm "On the way"
# group. make_apps.shown() files every app not open yet under "build" (the id
# /labs/ links to). The notes of the apps on the way were blanked the same day:
# they named holds and missing parts, and printed on each landing page under
# "What the purchase buys". Holds and reasons are not listed.
GROUPS = [
    ("browser", "Ready in your browser today",
     "Pick one and start. Each page shows you a sample first, with no account to "
     "make, and the full app opens with a license key, sent by email from Gumroad."),
    ("build", "On the way",
     "Each of these is on its way. Join a waiting list and you get one email, the "
     "day it opens."),
]


# Screenshot alt text, written by looking at each full-size shot (site review
# 2026-10-31, #12). Keyed "<slug>/<name>"; a shot with no entry falls back to
# its position, which is honest but tells a screen reader nothing.
import json as _json, pathlib as _pathlib
_ALTS = _pathlib.Path(__file__).parent / "apps" / "shots" / "alts.json"
SHOT_ALTS = _json.loads(_ALTS.read_text(encoding="utf-8")) if _ALTS.exists() else {}


# One visible line under each screenshot (2026-11-21): what that screen does,
# written beside the web capture in carrier-ventures/scripts/shots/web/<slug>/
# captions.json and copied here by make_app_shots.py. Keyed like SHOT_ALTS.
_CAPS = _pathlib.Path(__file__).parent / "apps" / "shots" / "captions.json"
SHOT_CAPTIONS = _json.loads(_CAPS.read_text(encoding="utf-8")) if _CAPS.exists() else {}


def shot_caption(slug, name):
    return SHOT_CAPTIONS.get("%s/%s" % (slug, name), "")


def shot_alt(app, name, i, n, word="screenshot"):
    alt = SHOT_ALTS.get("%s/%s" % (app.get("slug", ""), name))
    return "%s: %s" % (app["name"], alt) if alt else "%s, %s %d of %d" % (app["name"], word, i, n)


import app_gate_copy as _gate_copy
_gate_copy.apply(APPS)


# The apps a visitor sees listed and counted (/apps/, /immersive/, /progress/).
# A folded app (folds.py) is a section of its host now, so it is not an app of
# its own any more; its row above stays as the record.
import folds as _folds
LISTED = [a for a in APPS if a.get("slug") not in _folds.FOLDED]
