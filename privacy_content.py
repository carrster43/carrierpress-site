"""
Per-app privacy policy copy, consumed by make_privacy.py.

Kept apart from the generator so the generator stays small and this stays
reviewable as prose. Nothing here is boilerplate with a name swapped in.

## How every entry was written

Read out of the app's own `supabase/migrations/*.sql` and
`supabase/functions/` on 2026-09-06, not described from memory. A privacy
policy is a legal representation: "we store X" must be answerable to a
column, "we send it to Y" must be answerable to a function.

Two detection mistakes were made and corrected while writing these, and
both are worth remembering. Searching for `api.anthropic.com` MISSED every
app that calls the model through `@anthropic-ai/sdk`, which is most of
them. Searching for the SDK alone then missed Errand, which calls the API
directly. Only the union of both is right, and a policy built on either
half would have told users their data stayed on our servers when it did
not.

## The two rules that shaped the copy

1. **A model call is disclosed in its own section near the top.** It is the
   fact a reader is least likely to assume and most entitled to know.
   Burying it in a list of third parties at the bottom is a decision about
   emphasis, not a summary.

2. **Where an app holds data about someone who never installed it — a
   tenant, a co-parent, an elderly parent, a client, a neighbour, a child —
   that gets its own section too.** Those people cannot read a policy they
   were never shown, so the section is addressed to the user about their
   responsibility, not to the absent person about their rights.

## Deliberately absent

Homeroom and Signal Check are shelved, Signal Check on COPPA grounds.
Publishing a polished privacy policy for an app shelved over children's
privacy would read as clearing a gate that is not cleared. They get pages
when they get an attorney, not before.
"""

APPS = {}

# ── Cancelled ───────────────────────────────────────────────────────────────
# tables: profiles, tracked. No model call. No third-party personal data.
# ── The three boating apps ───────────────────────────────────────────────────
# Written 2026-09-14 from each repo. All three share one stack and it is the
# shortest in the fleet: async-storage and expo-iap, no supabase directory, no
# analytics, no crash reporter, no network code. The purchase is `type:
# "in-app"`, a ONE-TIME unlock and NOT a subscription, and `isUnlocked()` reads
# local storage and never touches the network.
#
# Stored keys, read from lib/storage.ts and lib/purchases.ts rather than assumed:
#   boatready     "vessels", "checked:<id>", "unlocked", "draftVessel", "expiry:<id>",
#                 "feedback.review"; since the 2026-10-05 merge also "lights.learned",
#                 "buoys.learned", "lights.appearance" (docs/compliance.md); since 2026-10-14
#                 "sounds.learned" (Sounds quiz, a397ef4)
#   channelmarks  "unlocked", "@<app>/progress" (Practice, lib/sensory/progress.ts,
#                 named on the page 2026-09-29); "feedback.review" (rating-prompt
#                 state, lib/feedback.ts) is NOT yet named on the page
#   nightwatch    "unlocked"
APPS["boatready"] = dict(
    name="Boat Ready",
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    summary="What Boat Ready keeps about your boats, your equipment checks and your practice, which stays on your phone.",
    body="""
<p>Boat Ready answers what safety equipment federal rules require a
recreational boat to carry, and lets you keep that answer per boat. It also
names a vessel from the lights it shows at night and tells you what a buoy or
beacon means, with a Practice tab for both. It works with no signal, which is
the point, since the question tends to arrive at a ramp or on the water.</p>

<h2>There is no account</h2>

<p><strong>You do not sign in, because there is nothing to sign in to.</strong>
This app has no database of ours, no cloud sync and no backend. Everything it
knows is written to your phone's own storage and stays there.</p>

<h2>What is stored, on your device</h2>

<ul>
  <li><strong>The boats you save</strong>: the name you gave each one, its
  length, its hull and engine details, and the other answers the requirements
  depend on.</li>
  <li><strong>Which items you have ticked off</strong> for each boat.</li>
  <li><strong>The dates you type</strong> for a boat's dated gear, such as
  the expiry on flares, or the manufacture date on a disposable fire
  extinguisher, which the app turns into its expiry.</li>
  <li><strong>A boat you have described but not yet saved</strong>, so it is
  still there after the unlock screen.</li>
  <li><strong>Whether the app is unlocked</strong>, so the unlock works with no
  signal.</li>
  <li><strong>Which lights, buoys and sound signals you have answered right</strong>
  in Practice, so it can tell you what you have left to learn. Nothing you
  type goes into this.</li>
  <li><strong>Whether night red is on</strong>, the red on black palette you
  turn on with the eye button, on any screen, to keep your night vision.</li>
  <li><strong>When the app last asked for a rating</strong>, described
  below.</li>
</ul>

<p>That is the whole list. No name, no email address, no phone number, no
location, no registration or hull number is asked for or kept, and a boat's name
is whatever you decide to type.</p>

<p><strong>Nothing above is ever uploaded</strong>, because there is nowhere to
upload it to.</p>
<h2>Who else is involved</h2>

<p><strong>On iPhone, Apple, and YouTube only if you play a video.</strong> The unlock is a one-time
purchase made through the App Store, so Apple handles the payment and tells the
app only that the purchase exists. Apple never receives anything you entered. When the app opens with a
connection, it also asks the App Store whether a purchase is waiting for you,
such as one a parent approved through Ask to Buy; nothing you entered goes with
that question.</p>

<p><strong>On the web version</strong>, at carrierpress.com/boatready/app/, the
subscription is sold by <a href="https://gumroad.com/privacy">Gumroad</a>, which
handles the payment and the renewal, so card details go to Gumroad and never reach
us. A Carrier Press Access membership key opens it too, and so does an older
one-time Boat Ready key. When you paste a key, the page sends
<strong>that key, and only that key</strong>, to Gumroad to check it, asking once
for each kind of key until one answers yes. Nothing about your boats goes with it,
and boats saved on the web stay in that browser.</p>

<p><strong>The web version keeps a key that can end.</strong> A subscription or
membership key is kept in your browser's storage, in plain text, with the times
Gumroad last answered, so that it keeps working. When the page opens and Gumroad
was last asked a day or more ago, the page sends the key to Gumroad again, with no
tap from you, so that the unlock ends when the subscription does. A membership key
sits in one record shared with the other Carrier Press web apps on this site,
because the membership opens them all, and those apps can read it. A one-time key
is not kept; the browser remembers only that it is unlocked.</p>

<p><strong>Videos come from YouTube, and only when you tap Play.</strong> A few
cards, and the Buoys tab, carry a boating safety video from America's Boating
Channel, which is sponsored by the U.S. Coast Guard. Until you tap Play, nothing
loads and nothing is sent. When you do tap it, the video is served by
<a href="https://policies.google.com/privacy">Google</a> from
youtube-nocookie.com, YouTube's privacy-enhanced player, and Google sees what it
sees from any web visitor, such as your IP address and device. Nothing you
entered in the app goes with it. In night red, videos do not play at all.</p>

<p><strong>Listen, which reads a card or an answer aloud, uses your phone's own
voice.</strong> The words are spoken on the device; nothing is sent anywhere,
and the app never uses the microphone.</p>

<p>The app itself has no analytics, no crash reporting, no advertising and no tracking
software of any kind. There is no language model. The only server of ours is the key check on the web, described below, and it receives nothing but your key.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<h2>The links that leave the app</h2>

<p>The app has two links to the US Coast Guard's own sites, its boating
safety site and the full Navigation Rules on its Navigation Center, because the
official source should always be one tap away. <strong>Tapping either opens your browser</strong>,
and what happens then is between you and the Coast Guard under their policy. The
app sends nothing with you and is not told that you went. The Privacy policy
link on the About screen (the i button) opens this page the same way. Contact support,
described below, opens your own mail app and sends nothing by itself.</p>

<h2>The key check on the web</h2>

<p>The web version opens only with a license key. When you paste your key on this app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and stores nothing. Nothing else of yours goes with it.</p>

<p>If the key is good, your browser keeps it in an encrypted cookie that scripts on the page cannot read, with the times Gumroad last answered. The cookie goes to the same server whenever you open the app, and about once a day the server asks Gumroad about the key again, so that access ends when a subscription does. The server keeps no list of keys or visitors. The app may also keep the key in your browser's own storage, as this page describes. <strong>Remove my key from this browser</strong>, on the app's page, deletes both.</p>

<p>carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<h2>Deleting it</h2>

<p>There is no account to close. <strong>Deleting the app removes your boats and
your checklists with it</strong>, and there is no copy anywhere else, so if a
boat's details took a while to enter, write them down before you delete. Your
purchase is held by Apple rather than by us, so reinstalling and tapping Restore
brings the unlock back without paying again.</p>
""",
)

APPS["channelmarks"] = dict(
    name="Channel Marks",
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    summary="What Channel Marks keeps about you, which is three small things on your own device: whether you bought it, your Practice progress, and when it last asked for a rating.",
    body="""
<p>Channel Marks tells you what a US buoy or beacon means and which side to
pass it on. It is built to work with no signal at all, because the moment you
need it is not the moment to discover you have none.</p>

<h2>There is no account, and almost nothing to keep</h2>

<p><strong>You do not sign in and nothing about you is collected.</strong> There
is no database of ours, no cloud sync and no backend.</p>

<h2>What is stored, on your device</h2>

<p><strong>Three things, and only on your device:</strong></p>
<ul>
<li><strong>Whether the app is unlocked</strong>, so it does not have to ask the
App Store every time it opens.</li>
<li><strong>Your Practice progress</strong>: which marks you have answered
correctly, for each heading, so the count of what you have learned survives
closing the app.</li>
<li><strong>When the app last asked for a rating</strong>, described below.</li>
</ul>

<p>That is the entire list, and none of it leaves the phone. The app does not record
which marks you looked up, how long you spent, where you were, or anything else. There is no
name, no email address, no location and no history, and the app requests no
device permissions.</p>
<h2>Who else is involved</h2>

<p><strong>Apple, and nobody else.</strong> The unlock is a one-time purchase
made through the App Store, so Apple handles the payment and tells the app only
that the purchase exists. The app checks with the App Store when it opens, so a
purchase that finished while it was closed (or one a parent approved through Ask
to Buy) is picked up without you having to tap Restore. Apple never receives
anything you entered.</p>

<p>The app itself has no analytics, no crash reporting, no advertising and no tracking
software of any kind. There is no language model. There is no server of ours for
anything to be sent to.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<h2>The links in the app</h2>

<p>The About tab has three links: the US Coast Guard Navigation Center, because
the official source should always be one tap away, and this privacy policy and
the support page on this site. <strong>Each opens in a Safari view inside the
app</strong>, the standard Apple browser sheet you close to come straight back.
What happens on those pages is governed by each site's own policy (the Coast
Guard's for its site). The app sends nothing with you, and it is not told what
you do there: the Safari view keeps its browsing to itself.</p>

<h2>Deleting it</h2>

<p>There is no account to close and nothing of yours to erase. Deleting the app
removes it, the unlock flag, your Practice progress and the rating note. Your purchase is held by Apple rather than
by us, so reinstalling and tapping Restore brings the unlock back without paying
again.</p>
""",
)

APPS["nightwatch"] = dict(
    name="Night Watch",
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    summary="What Night Watch keeps about you, which is four small things on your own device and nothing that leaves it.",
    body="""
<p>Night Watch helps you work out what a vessel is from the lights or day
shapes you can see, with the Navigation Rules behind each answer. It works with
no signal, which matters on the water at night.</p>

<h2>There is no account, and almost nothing to keep</h2>

<p><strong>You do not sign in and nothing about you is collected.</strong> There
is no database of ours, no cloud sync and no backend.</p>

<h2>What is stored, on your device</h2>

<p><strong>Four things, and only on your device:</strong></p>
<ul>
<li><strong>Whether the app is unlocked</strong>, so it does not have to ask the
App Store every time it opens.</li>
<li><strong>Your Practice progress</strong>: which questions you have answered
correctly, so it survives closing the app.</li>
<li><strong>The colour scheme you picked</strong>: day, dark, red night vision,
or following the phone.</li>
<li><strong>When the app last asked for a rating</strong>, described below.</li>
</ul>

<p>That is genuinely the entire list. Nothing records which vessels you looked
up, when, or where. <strong>The app asks for no location permission</strong>, which is
worth saying plainly for an app used on a boat: it does not know where you are
and is not built to.</p>
<h2>Who else is involved</h2>

<p><strong>Apple, and nobody else.</strong> The unlock is a one-time purchase
made through the App Store, so Apple handles the payment and tells the app only
that the purchase exists. Apple never receives anything you entered.</p>

<p>The app itself has no analytics, no crash reporting, no advertising and no tracking
software of any kind. There is no language model. There is no server of ours for
anything to be sent to.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<h2>The one moment anything leaves</h2>

<p>The app has a link to the US Coast Guard's own site, because the official
source should always be one tap away. <strong>Tapping it opens your browser</strong>,
and what happens then is between you and the Coast Guard under their policy. The
app sends nothing with you and is not told that you went. Contact support,
described below, opens your own mail app and sends nothing by itself.</p>

<h2>Deleting it</h2>

<p>There is no account to close and nothing of yours to erase. Deleting the app
removes it and everything listed above. Your purchase is held by Apple rather than
by us, so reinstalling and tapping Restore brings the unlock back without paying
again.</p>
""",
)

APPS["cancelled"] = dict(
    # 2026-10-23: re-derived for the Spending tab (import summaries, essential
    # choices, local reminders) and the web build's Gumroad key check, from
    # ~/Projects/Cancelled docs/privacy-policy.md, which mirrors this page.
    # 2026-11-04: the web version said exactly, re-derived from the web build
    # (lib/webLicense.web.ts, lib/statement-files.web.ts, lib/links.web.ts).
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    name="Canceled",
    summary="What Canceled keeps on your device: the charges you track, a short summary of each statement you open, and nothing from the statement itself.",
    body="""
<p>Canceled finds the subscriptions you are still paying for and helps you end the ones you do not want. From the same statements it also shows where the rest of your money goes, where you could cut, and what an emergency fund would take. This policy explains what is kept and what is not, in the iPhone app and in the web version. The promise is the same in both. The web version keeps things in your browser instead of on a phone, and the section called "The web version, exactly" says everywhere that changes the details.</p>
<h2>Your bank is not connected, and that is the design</h2>
<p>Canceled does not link to your bank and never asks for banking credentials. It reads a CSV statement that you download from your bank yourself and choose to open in the app, and that file is parsed <strong>on your device</strong>. The recurring charges it finds are found by that parsing, not typed in by you. Nothing from the file is uploaded. That makes it less automatic than the alternatives and it is the reason the app can promise what the rest of this page promises.</p>
<h2>There is no account</h2>
<p><strong>You do not sign in, because there is nothing to sign in to.</strong> This app has no database of ours, no cloud sync and no backend for your data. Everything it knows is written to your own device's storage, a phone's or a browser's, and stays there. The one exception is a license key on the web, described below.</p>
<p>Earlier versions of this app did have an account, reached by a code sent to your email address, and a hosted database behind it. Both were removed on 21 September 2026 along with the email address they needed. There is no longer anywhere for us to keep anything about you.</p>
<h2>What is stored, on your device</h2>
<ul><li><strong>Each charge you choose to track</strong>: the merchant as your statement names it, the name shown for it, how much it is, how often it bills, when it was last seen, and whatever status you have given it.</li><li><strong>The charges you marked "Not a subscription"</strong>: the merchant as your statement names it, the name shown for it and the amount, so they stay hidden in the statements you open later. Show again removes one.</li><li><strong>The regular payments you counted as subscriptions</strong>: when you choose "Count it as a subscription" on a payment from your bank account, its name as your statement gives it, the name shown and the amount, so it is counted in the statements you open later. Stop counting it removes one.</li><li><strong>A short summary of each import</strong>, so the next statement you open can be compared with the last one (what stopped billing, what that has saved, anything you canceled that is still charging, and your savings toward an emergency fund). Each summary holds three things: the recurring charges found (the name, the amount, how often it bills and when it last billed, the same details a tracked charge holds), the total moved to savings in each month, and your average essential spending a month. The app keeps at most 24 of these. It is written when you open a statement, without a separate tap, because comparing two months is what it is for.</li><li><strong>The payments you marked as essential or not</strong>: when you switch a regular payment on or off under Emergency fund or under Left out as money moved, answer one under Charges to check ("A bill I need" or "A plan I could stop"), or mark one as a card bill or a transfer to leave out, the payee's name as the app keys it and your choice (count it, do not count it, or leave it out), so the fund is sized the same way next time.</li><li><strong>Your lender packet, if you start one</strong>: what it is for, the documents you ticked as gathered, any income or deposit you marked "Not mine", and the answers you type to fill the letters. Those answers are only what you choose to type: your name, mailing address, phone, email, the company the letters go to and your loan or account number with them, what happened and when, in your own words, and your household income before and now. The packet never holds a statement or a figure read from one: the accounts and income it lists are found again from the statements open at the time.</li><li><strong>Whether reminders are on</strong>: two switches, one for a reminder before a yearly charge renews and one for a monthly reminder to open your new statement.</li><li><strong>Whether the app is unlocked</strong>, so it does not have to ask the App Store every time it opens.</li><li><strong>When the app last asked for a rating</strong>, described below.</li></ul>
<p>That is the whole list for the iPhone app, in your phone's own storage. The Account screen there lists the same things under "Kept on this phone, and nowhere else".</p>
<h2>What is not stored</h2>
<p>No password and no account, because there is no account. No bank login and no card number, because the app never asks for them. The lender packet asks for your name, address, phone, email and loan number only so they can fill its letters, only if you type them, and they stay on your device with the rest of the packet. <strong>No statement</strong>: the file you open is read and worked out on your device, and neither the file nor the transactions in it are kept. Your purchases at shops, restaurants and the like, your rent and your bills are used to show the Spending screen while the statement is open, and are never written anywhere. The only things kept from a statement are the import summary above (recurring charges, monthly savings totals and average essential spending), and the charges you choose to track, hide or count. (On iPhone, the Files picker hands the app a temporary copy of the file; the app deletes that copy the moment it has read it.)</p>
<p><strong>Nothing above is ever uploaded</strong>, because there is nowhere to upload it to.</p>
<h2>Reminders</h2>
<p>Reminders are in the iPhone app only. They are off until you switch one on, and iOS asks your permission the first time. They are <strong>local notifications</strong>: your phone schedules them for itself and shows them itself. There is no push server, no device token is created and nothing is registered with anyone. A renewal reminder says the name and amount of a yearly charge a week before it is due; the monthly reminder says it is time to open your new statement. Turning a switch off, or Erase everything, removes the reminders already scheduled.</p>
<h2>Who else is involved</h2>
<p><strong>In the iPhone app, Apple and nobody else.</strong> The unlock is a one-time purchase made through the App Store, so Apple handles the payment and tells the app only that the purchase exists. Apple never receives anything you entered, including the charges you track.</p>
<p><strong>In the web version, Gumroad, for the key.</strong> The unlock is bought from Gumroad, which sends you a receipt with a license key. When you paste the key in, your browser sends the key and Canceled's product ID to Gumroad to check it and, if that does not match, the key and the Carrier Press Access product ID, and nothing else: no statement, no charge and nothing you entered. Gumroad's answer is read for whether the key is good; nothing else from it is kept. Statements opened in the web version are read inside your browser tab in the same way, and nothing from them is sent anywhere.</p>
<p>Canceled is a one-time purchase and not a subscription, which is deliberate: an app about ending recurring charges should not add one. Carrier Press Access is a separate, optional monthly membership sold on Gumroad, and its key also opens the web version.</p>
<p>The app itself has no analytics, no crash reporting, no advertising and no tracking software of any kind. There is no language model. The only server of ours is the key check on the web, described below, and it receives nothing but your key.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<p>One exception in the web version: the address of a charge's own page carries the merchant name and billing day from your statement, so the visit count can see them when you open it.</p>
<h2>When you follow a link</h2>
<p>When the app shows you where to cancel a subscription, that is a link to the merchant's own page. <strong>Tapping it opens your browser</strong>, and what happens then is between you and that company under their policy. The app sends nothing with you and is not told that you went. The same is true of the link to this page and of the support email address.</p>
<h2>Deleting it</h2>
<p>Everything is on your device, so you control all of it. The account screen has a button that erases every charge you were tracking, the list of charges you hid, the payments you counted, every import summary, your essential choices and your lender packet, turns off and removes any reminders, and closes any statement that is open, immediately and unrecoverably. Deleting the iPhone app removes the same data along with it. Neither needs to ask us, because we do not have a copy.</p>
<p>In the iPhone app, your unlock is held by Apple against your Apple ID rather than by us, so it survives both and can be restored from the account screen.</p>
<h2>The key check on the web</h2>

<p>The web version opens only with a license key. When you paste your key on this app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and stores nothing. Nothing else of yours goes with it.</p>

<p>If the key is good, your browser keeps it in an encrypted cookie that scripts on the page cannot read, with the times Gumroad last answered. The cookie goes to the same server whenever you open the app, and about once a day the server asks Gumroad about the key again, so that access ends when a subscription does. The server keeps no list of keys or visitors. The app may also keep the key in your browser's own storage, as this page describes. <strong>Remove my key from this browser</strong>, on the app's page, deletes both.</p>

<p>carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<h2>The web version, exactly</h2>
<p>The web version at carrierpress.com/cancelled/app does everything above inside your browser. These are the places where it differs.</p>
<ul><li><strong>Loading the page</strong>. Your browser downloads the page's files from carrierpress.com, which is hosted on GitHub Pages, as it would for any website. The host sees what any web host sees, such as your IP address. That is over before you choose a file, and nothing you do in the app is part of it.</li><li><strong>Reading a statement</strong>. The browser hands the file you choose to the page, inside your tab. It is read into memory, not uploaded and not written to disk by the app, and closing or reloading the tab forgets it. Only the import summary described above is kept.</li><li><strong>How to check that</strong>. With the page loaded, turn off your Wi-Fi and mobile data, then open a statement: it reads the same with no connection at all. Or watch the Network tab of your browser's developer tools while you open one: nothing goes out to any site. At most you will see your file at a blob: address, which is the tab reading from its own memory.</li><li><strong>Where things are kept</strong>. In your browser's local storage for carrierpress.com, not in an app on a phone. That means the first six items in the list above (the charges you track, hide and count, the import summaries, your essential choices and your lender packet), plus a note saying Canceled is unlocked (<code>unlocked:cancelled</code>, set to 1 once a key checks out). The Account screen lists them under "Kept in this browser, and nowhere else".</li><li><strong>License keys</strong>. A one-time key is kept only in the encrypted cookie described under The key check on the web, and the app's own storage keeps only that note. A Carrier Press Access key is kept (<code>carrierPressLicense</code>: the key, its product, when Gumroad last said yes and when it was last asked), with a second note saying the membership opened Canceled (<code>unlocked:cancelled:access</code>). About once a day when you open the app, your browser sends that key and the membership's product ID to Gumroad to confirm it. If Gumroad cannot be reached, the membership stays good for 7 days from its last yes. If Gumroad says the membership ended, a renewal failed or the purchase went back, the key is dropped and Canceled locks again.</li><li><strong>One address, one storage</strong>. All the Carrier Press web apps live at carrierpress.com, and a browser gives one address one storage. A Carrier Press Access key is shared there on purpose, so one key opens them all. No other Carrier Press web app reads Canceled's lists.</li><li><strong>What the web version does not have</strong>. No reminders, no rating prompt and no rating note. In Contact support, the subject line says "web browser" where a phone's system version would be.</li><li><strong>Buying</strong>. Buy and Join links open Gumroad's own page. What you enter there, including how you pay, goes to Gumroad under its policy and never to Canceled.</li><li><strong>Links to other sites</strong>. Your browser may tell a site you open from Canceled that you came from carrierpress.com, as browsers do. Nothing else goes with you.</li><li><strong>Erasing and losing it</strong>. Erase everything in this browser, on the Account screen, empties the lists, the summaries and the lender packet and closes any open statement. The packet's own "Clear my answers" removes just the answers you typed. On a shared computer, clear them when you finish. The empty lists and two blank reminder switches stay in storage, holding nothing. It leaves the unlock note and any Access key. To remove those too, clear this site's data in your browser's settings, which also clears any other Carrier Press web app's data in that browser; you can paste your key again from the Gumroad receipt. A private window, or clearing that data, loses your lists, and nobody can bring them back, because we do not have a copy.</li></ul>
""",
)

# ── Crosscheck ──────────────────────────────────────────────────────────────
# tables: profiles, cases, letters. No model call. Health + financial.
# ── Conception Zodiac ────────────────────────────────────────────────────────
# ⚠️ WRITTEN 2026-09-14 AGAINST A REPO WITH NO APP LAYER. ConceptionZodiac is
# `lib/` and `test/` only: no app/ directory, no app.config.js, no screens, and
# ZERO dependencies in package.json. Its README says it outright, "Pure
# calculation. No backend, no accounts, no database, no network, no
# dependencies."
#
# That makes every statement below structurally true today, because there is
# nothing in the repo that could collect anything. It also means this page
# describes a library rather than a shipped app.
#
# ✅ THE SCREENS WERE BUILT THE SAME DAY (`ae1d65d`) AND THIS PAGE WAS RE-DERIVED.
# The app now has a one-time unlock and saves people locally, so two sentences
# that were true at first publish became false within the hour: "no in-app
# purchase" and "keeps no record of it". Both corrected. That is exactly the
# drift the warning below predicted, and it took about sixty minutes.
#
# 🔴 RE-DERIVE THIS PAGE AGAIN IF THE APP GAINS ANYTHING THAT LEAVES THE DEVICE. The moment somebody adds
# storage, analytics or a network call, the sentences below become the exact
# kind of false claim the 14 September audit spent a day removing from nine
# other pages.
APPS["conceptionzodiac"] = dict(
    name="Conception Zodiac",
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    summary="What Conception Zodiac does with the birth date and pregnancy length you type, where the people you save are kept, and what the share card contains.",
    body="""
<p>Conception Zodiac works out the zodiac sign at conception rather than at
birth, from a birth date and, if you know it, how many weeks the pregnancy
lasted. It is date arithmetic for fun, not a medical tool.</p>

<h2>Nothing you type leaves your device</h2>

<p><strong>There is no account, no sign in and no database.</strong> The app does the arithmetic on your device, and anything it keeps
is kept there. The app uploads nothing, because there is nowhere for it to
go. The one exception is a license key you paste into the web version, which goes to our key check and to Gumroad and nowhere else, as described below.</p>

<h2>What is stored, on your device</h2>

<ul>
  <li><strong>The people you choose to save</strong>, a feature of the unlock:
  for each one, the name you typed, their birth date and, <strong>if you entered
  it, the pregnancy length</strong>. Nothing is saved unless you tap Save.
  Removing a person deletes them; deleting the app deletes the list from the
  phone.</li>
  <li><strong>Whether the app is unlocked</strong>, so it does not have to ask
  the App Store every time it opens.</li>
  <li><strong>When the app last asked for a rating</strong>, described
  below.</li>
</ul>

<p>The list above describes the iPhone app. The web version keeps its own copy of
the list and the unlock in your browser, as described under The web version
below.</p>

<p>A weeks value you type but do not save is used for the calculation on screen
and is not stored. The conception date the arithmetic passes through is
<strong>never stored and never shown</strong>, only the sign; the reason is in
the section below about what this app will not tell you.</p>

<p><strong>Your own backups.</strong> Like every app's data, the saved list is
part of your phone's own iCloud or computer backups if you use them, and comes
back if you restore one. That copy is yours, held by Apple or on your computer
under your account; we have no access to it.</p>

<h2>Why the pregnancy length matters</h2>

<p>A birth date on its own is ordinary. <strong>How many weeks a pregnancy
lasted is health information</strong>, about the birth and about the person who
gave birth. It is asked for because it is the only thing that makes the answer
specific rather than a fixed shift from the birth sign, and it is optional.</p>

<p>So, exactly: it stays on your device. It is kept only if you save that
person, it is deleted when you remove them, and <strong>the app never sends it
anywhere</strong>, including to Apple and to us.</p>

<h2>What this app will not tell you</h2>

<p>It names a sign. <strong>It does not state a conception date.</strong> Naming
the zodiac sign of a conception season is a toy. Asserting the date on which two
named people conceived a child is a claim about their private lives and, if
anyone relied on it, a medical claim as well. The app is built so that it does
not make one.</p>

<p>Where the pregnancy length is unknown the answer is genuinely uncertain, and
the app shows that rather than hiding it behind a single confident word. It is
entertainment, not obstetrics, and not a way to establish when anything
happened.</p>

<h2>Sharing</h2>

<p>After the unlock, <strong>Share this card</strong> makes a picture of the
result card on your device and opens your phone's own share sheet. The picture
shows the two signs. Its one line of text names the two signs and the app, and
says so when the sign is one of several possible. Neither carries a date, a name
or the weeks. Where it goes is your choice in that sheet; the app sends
nothing by itself.</p>

<h2>Children</h2>

<p>The birth being described is often a child's. Anything about that child, or
anyone else, that you choose to save is stored on this device only and never
transmitted by the app. The app collects nothing about anyone.</p>

<h2>Who else is involved</h2>

<p><strong>On iPhone, Apple and nobody else.</strong> The unlock is a one-time purchase
through the App Store. It shows the conception sign for any birthday, the
signs it could also be, the share card and the saved list; without it the app
shows the birth sign and how many conception signs are possible. Apple handles
the payment and tells the app only that the purchase exists. <strong>Apple never
receives a birth date, a pregnancy length, a name you typed, or anything else
from this app.</strong></p>

<p><strong>On the web version</strong>, at carrierpress.com/conceptionzodiac/app/,
a web edition is sold separately by <a href="https://gumroad.com/privacy">Gumroad</a>,
which handles that payment and your receipt on its own pages. Paying happens there,
not on this site. Who else is involved on the web, and what is kept, is in the next
section.</p>

<p>The app is built from standard components that all run on your device: the
App Store purchase library, local storage, the date wheels, icons, drawing and
animation, and the picture maker for the share card. None of them sends what you
type anywhere. The app itself has no analytics, no advertising, no tracking, no crash
reporting and no language model. <strong>If that ever changes, this page changes
with it, and the date at the top will tell you so.</strong></p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<h2>The web version</h2>

<p><strong>The license key.</strong> When you paste the key from your Gumroad
receipt, it goes to our key check on carrierpress.com, which asks Gumroad about
<strong>the key and a product number</strong>: this app's, and, if Gumroad does not
know the key for this app, the Carrier Press Access membership's. No birth date,
pregnancy length or name goes with it.</p>

<p><strong>What happens to the key depends on what it is for.</strong> A key for this app alone is kept only in the encrypted cookie described under The key check on the web; the app's own storage remembers only that this app is unlocked. A Carrier Press Access key <strong>is kept</strong>, because a
membership can end. It is stored as plain text in this browser's storage for
carrierpress.com, in a record the other Carrier Press web apps on this site also
read, so one key opens each of them. This app checks that key with Gumroad again
when you open it, at most once a day and without you tapping anything, sending the
same two things and nothing else. If Gumroad says the membership has ended or does
not cover apps, or that the key does not exist, this app erases the key and locks
again. If Gumroad cannot be reached, it stays unlocked for up to seven days from
the last good check.</p>

<p><strong>What stays in your browser.</strong> People you save stay in that
browser, on that device. They are not sent anywhere and do not follow a key to
another browser. A birth date or weeks value you do not save is gone when you
leave the page. The storage belongs to carrierpress.com as a whole and the Carrier
Press web apps share it, so clearing the site's data removes the saved people, the
unlock and any stored key, for this app and for those apps in that browser.</p>

<p><strong>The page itself.</strong> The page's files come from the web host for
carrierpress.com, which receives the ordinary details of any page request, such as
your internet address and browser. Nothing you typed is in those requests.</p>

<p><strong>Differences from the iPhone app.</strong> Share this result passes a
single line of text, the one described above, to your browser's share sheet, or
copies it to your clipboard if the browser has no share sheet; there is no picture.
There is no App Store purchase and no Restore Purchases: pasting the same key again
brings the unlock back without paying again. The rating prompt described below is
iPhone only, and the web version keeps no such note. Contact support opens whatever
your browser uses for email, with the app's name and version in the subject.</p>

<h2>The key check on the web</h2>

<p>The web version opens only with a license key. When you paste your key on this app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and stores nothing. Nothing else of yours goes with it.</p>

<p>If the key is good, your browser keeps it in an encrypted cookie that scripts on the page cannot read, with the times Gumroad last answered. The cookie goes to the same server whenever you open the app, and about once a day the server asks Gumroad about the key again, so that access ends when a subscription does. The server keeps no list of keys or visitors. The app may also keep the key in your browser's own storage, as this page describes. <strong>Remove my key from this browser</strong>, on the app's page, deletes both.</p>

<p>carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<h2>Deleting it</h2>

<p>There is no account to close. <strong>Removing a person deletes them, and
removing the app from your device deletes the saved list from it.</strong> A
copy can remain only in your own device backups, as above. On iPhone your purchase
is held by Apple rather than by us, so reinstalling and tapping Restore Purchases
brings the unlock back without paying again. On the web, clearing the site's data
deletes the saved list and the unlock, and a purchase is held by Gumroad.</p>
""",
)

APPS["crosscheck"] = dict(
    # Copy genuinely changed: 2 October 2026; 21 November 2026 (the web version
    # section, checked against Crosscheck lib/localStore.ts, lib/data.web.ts,
    # lib/caseKey.ts and app/(tabs)/account.web.tsx, and AppGate 2a027e8
    # src/crosscheck.js; the summary no longer says the bills are photographed,
    # and the comparison runs in the app, not on a server: app/case/[id].tsx
    # calls lib/detect.ts on the phone); 24 November 2026 (audience sim R1 H4:
    # the web form asks for Member ID, so "no member number" is no longer said
    # of both versions).
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    name="Crosscheck",
    summary="How Crosscheck handles the figures you enter from medical bills and insurance statements, which are health information, on the phone and in a browser.",
    body="""
<p>Crosscheck compares a medical bill against the statement your insurer sent for
the same care, and writes out the questions the difference raises. This policy
explains what is kept, where it sits, and who can reach it.</p>

<h2>This is health information, and it is treated that way</h2>

<p>A bill and an explanation of benefits describe what was done to your body, by
whom, and when. There is no useful way to soften that, so the rest of this page
is specific rather than reassuring.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and a subscription status field that is unused in this version.</li>
  <li><strong>Each case</strong>: the figures you entered from the bill and from
  the insurer's statement, and the differences between them that Crosscheck
  worked out.</li>
  <li><strong>Each letter</strong> it composed for you, kept so you can find it
  again.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No policy number, no card details and no clinical notes are asked
for as fields. The web version asks for your insurance member number, so a letter
can name the claim it is about; it is kept in your browser with the case, as
described below, and you can leave it blank.</p>

<h2>Nothing is sent to a model, and nothing is sent to your insurer</h2>

<p>Crosscheck does the comparison with ordinary arithmetic inside the app. No
part of your case is sent to a language model or to any other company for
processing.</p>

<p>It also never contacts anybody on your behalf. It writes a letter and hands it
to you. Whether it is sent, to whom, and what happens next is entirely yours, and
we have no visibility into any of it.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before it returns anything. There is no sharing
feature, no advocate view and no employer or insurer access. We do not sell any
of it and we do not send it to advertisers.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database and sends the sign in codes.
This app has no in-app purchase in this version, so nothing about a payment
or a subscription reaches Apple or anyone else.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, every case and every letter,
immediately and unrecoverably. Save any letter you still need before you delete.</p>

<h2>The web version</h2>

<p>Crosscheck in a browser, at carrierpress.com/crosscheck/app, has no account and
no database. Everything above about your email address, sign-in codes, Supabase and
deleting an account is about the phone app. In the browser there is no sign-in at
all.</p>

<p><strong>Your cases stay in your browser.</strong> The figures you type from each
bill and Explanation of Benefits (the amounts, the bill's lines and the service
dates), the provider and insurer names, the account, claim and member numbers, the
name for your letters, your own reason paragraph, each case's status and your
outcome note are kept in that browser's storage for carrierpress.com
(<code>crosscheck.cases</code>), on that device. Nothing you type is uploaded or
stored on any server. The web version keeps no photographs.</p>

<p><strong>Findings and letters are worked out in your browser</strong>, from those
figures, each time you open a case. The letters are not kept as separate copies.
Copy, print or download a letter and it goes to your clipboard, your printer or a
text file on your device; Crosscheck sends nothing to your provider, your insurer or
anyone else.</p>

<p><strong>The one thing that is sent.</strong> When you open a case's letters with a
license key, your browser sends that key and the case's random id, made up in your
browser and saying nothing about you or the bill, to a small server of ours on
Cloudflare. It asks Gumroad whether the key is valid and, for a Crosscheck key, asks
Gumroad to count one case against it. Gumroad keeps that count. So that asking again
for the same case never uses up a second one, our gate keeps the random case ids each
key has opened, filed under a one-way scrambled form of the key, never the key itself;
it keeps nothing else about you or your bill. No figure, name or letter is ever sent. Once the letters are open, the case keeps a note of it in your browser:
the date, the last four characters of the key and whether it was a Crosscheck key or
a Carrier Press Access key. The key itself is not kept.</p>

<p><strong>No AI, no analytics of its own.</strong> Crosscheck on the web makes no AI calls. Apart
from loading its pages, the key check above is the only request it makes. Contact
support opens your own email app, and nothing is sent unless you send it.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<p><strong>Your copy.</strong> Clearing the site's data in your browser erases your
cases, so Account offers <strong>Download a copy</strong> (every case, as one file
saved to your device). <strong>Restore from a copy</strong> reads a downloaded copy in
your browser and adds the cases that are not already there; it never changes the
figures in one that is, and the file is not sent anywhere.</p>

<p><strong>To erase it,</strong> open Account, then <strong>Erase everything in this
browser</strong>, which deletes every case and the figures in it. Deleting a single
case removes it the same way. We cannot recover either, because we never had them. A
key already used for a case's letters stays used, and erasing does not refund a
purchase.</p>

<p><strong>Payments</strong> are processed by Gumroad. Crosscheck never receives or
stores your payment details. carrierpress.com is served through Cloudflare, which
handles your IP address and each request the way any web host does.</p>
""",
)

# ── Doorstop ────────────────────────────────────────────────────────────────
# tables: profiles units leases transactions documents records. _shared model
# call (extract-document). Holds TENANT data.
APPS["doorstop"] = dict(
    # Copy genuinely changed: 2 October 2026; 16 November 2026 (the web version section).
    updated="16 November 2026",
    name="Doorstop",
    summary="What Doorstop keeps about your rental units, and about the tenants whose details you enter.",
    body="""
<p>Doorstop is a ledger for a landlord with a handful of units, ending in
Schedule E working papers. This policy explains what is kept, where it sits, and who can reach
it.</p>

<h2>Documents you photograph are sent to Anthropic to be read</h2>

<p>This is the part you are least likely to assume, so it is here rather than at
the bottom. When you photograph a lease, an invoice or a receipt, the image is
sent to a large language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, which reads it
and returns the figures. The whole document goes, including anything on it you
were not thinking about, such as a tenant's name or a signature.</p>

<p>Nothing is sent unless you photograph something. Figures you type in yourself
stay on our database.</p>

<h2>You are entering other people's information</h2>

<p>A lease is about a tenant. When you record one you are storing another
person's name, their tenancy dates and what they pay, and they did not install
this app or read this page.</p>

<p>That information is yours to hold as their landlord, and we treat it as your
record rather than theirs: we will not contact them, we do not build any profile
of them, and they have no account here. Whatever obligations you have to your
tenants about their data are yours, and this app does not discharge them.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether your subscription is active.</li>
  <li><strong>Your units</strong>, and the leases against them, including tenant
  details you choose to enter and the rent and dates.</li>
  <li><strong>Every transaction</strong> you record: amount, date, category and
  your own notes.</li>
  <li><strong>Documents you photograph</strong>, and the structured figures
  extracted from them.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No bank connection, no card details, and no credit or background
check data on anybody.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. There is no tenant view,
no co-owner account and no sharing feature. We do not sell any of it and we do not
send it to advertisers.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Anthropic</strong> receives documents you photograph, as above.</li>
  <li><strong>Supabase</strong> hosts the database and sends the sign in codes.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>The web version</h2>

<p>Doorstop in a browser has no account and no database. Everything above about
accounts, sign in codes, Supabase, RevenueCat and our database is about the phone
app.</p>

<p><strong>Your ledger stays in your browser.</strong> Your units, the leases
against them with any tenant details, and every entry with its Schedule E line and
your repair or improvement answers are kept in that browser's storage for
carrierpress.com, on that device. They are not sent to us and not stored on any
server. Another browser or device cannot see them, and clearing the site's data in
your browser erases them, so Account offers <strong>Download a copy of my
ledger</strong>. <strong>Restore from a copy</strong> reads a downloaded copy in
your browser and adds what is not already there; it never replaces anything, and
the file is not sent anywhere.</p>

<p><strong>Documents you choose to have read.</strong> A photo or PDF you pick is
sent, through a small server of ours on Cloudflare, to
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a> to be read, and the
figures come back to your browser. The whole document goes, including anything on
it you were not thinking about, such as a tenant's name. Neither we nor that server
keep the document or the reading. Photos are shrunk in your browser before they
leave. Figures you type in by hand are never sent anywhere.</p>

<p><strong>Your license key.</strong> The web version opens only with a license key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on this app's page, it goes to that same server, which asks Gumroad whether the key is good and stores nothing. If it is, your browser keeps the key in an encrypted cookie that scripts on the page cannot read, and about once a day the server asks Gumroad again, so that access ends when a purchase is refunded or a membership ends. The cookie also counts the documents read that day, so that one key cannot be used to read without limit. The server keeps no list of keys or visitors. <strong>Remove my key from this browser</strong>, on the app's page, deletes it.</p>

<p><strong>Payments</strong> are processed by Gumroad. Doorstop never receives or stores your payment details. carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> open Account, then <strong>Erase my ledger from
this browser</strong>. Nothing about your ledger is held anywhere else to delete.
<strong>Lock Doorstop in this browser</strong> forgets your key here and keeps the
ledger for when you enter it again.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, every unit, lease, transaction and
document, immediately and unrecoverably. Export anything you need for a tax year
before you delete, because we cannot recover it afterwards.</p>
""",
)

# ── Errand ──────────────────────────────────────────────────────────────────
# tables: profiles errands allowed_recipients. plan-errand calls the API
# directly (not the SDK). Assistive, stops at confirm.
APPS["errand"] = dict(
    updated="2 October 2026",
    name="Errand",
    summary="What Errand keeps about the tasks you hand it, and the hard limit on what it is allowed to do with them.",
    body="""
<p>Errand researches a task, drafts what is needed and fills the form in, then
stops at the confirm button. This policy explains what is kept and what the app
is not permitted to do.</p>

<h2>Your task is sent to Anthropic to be planned</h2>

<p>This is the part you are least likely to assume, so it is here rather than at
the bottom. When you give Errand a task, what you wrote is sent to a large
language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, which works out
the steps and drafts the text. Whatever you put in the task description goes with
it, so treat that field as something that leaves our servers.</p>

<h2>It stops before anything irreversible</h2>

<p>Errand is assistive, not autonomous, and that is enforced rather than
promised. It will prepare a message, a form or a request and put it in front of
you, and you press the button. It does not send, submit, pay or agree on your
behalf.</p>

<p>It also cannot reach arbitrary people. Recipients have to be on a list you
control, which is why <em>allowed recipients</em> is a table in the database
rather than a setting in the interface.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and a subscription status field that is unused in this version.</li>
  <li><strong>Each errand</strong>: what you asked for, the plan produced, the
  drafts prepared, and how far it got.</li>
  <li><strong>The recipients you have allowed</strong>, so the app knows who it
  may prepare something for.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No card details, no bank connection, and no credentials for any
other service. Errand does not hold logins for the places it drafts things for.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. We do not sell any of it
and we do not send it to advertisers.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Anthropic</strong> receives your task text, as above.</li>
  <li><strong>Supabase</strong> hosts the database and sends the sign in codes.</li>
  <li>This app has no in-app purchase in this version, so nothing about a
  payment or a subscription reaches Apple or anyone else.</li>
</ul>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, every errand and your recipient
list, immediately and unrecoverably.</p>
""",
)

# ── FirstDay ────────────────────────────────────────────────────────────────
# tables: profiles children documents records deadlines supplies reminder_sends
# _shared model call. CHILD data. Forwarded school email.
APPS["firstday"] = dict(
    # Copy genuinely changed: 2 October 2026; 18 November 2026 (the web version
    # section, from FirstDay docs/privacy-policy.md at f42e35a).
    updated="24 November 2026",
    name="FirstDay",
    summary="What FirstDay keeps from the school emails you forward, including that they are about your child and are read by a model.",
    body="""
<p>FirstDay turns the school's emails and PDFs into one calendar, one supply list
and one form tracker. This policy explains what is kept, where it sits, and who
can reach it.</p>

<h2>What you forward is sent to Anthropic to be read</h2>

<p>This is the part you are least likely to assume, so it is here rather than at
the bottom. When you forward an email or upload a PDF, its full contents are sent
to a large language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, which reads it
and returns the dates, the supplies and the forms. The whole document goes,
including anything the school put in it that you were not thinking about.</p>

<h2>This is information about a child</h2>

<p>School correspondence names your child, their class, their teacher and often
their school. You are entering it, and it is held as your record as their
parent.</p>

<p>We ask for as little about them as the app can work with: a name to tell one
child's list from another's, and a year or class where a document mentions it.
There is no date of birth field, no photograph, no address and no school login.
Your child has no account here, we will never contact them, and nothing about
them is used for anything but building your own lists.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether your subscription is active.</li>
  <li><strong>Each child you set up</strong>, by the name you gave.</li>
  <li><strong>Documents you forward or upload</strong>, and the structured records
  read out of them.</li>
  <li><strong>Deadlines, supply items and form statuses</strong>, with the dates
  they are due.</li>
  <li><strong>A record of reminders sent</strong>, so the same one is not sent twice.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No school portal credentials, no child's date of birth, no
photographs, no grades and no payment details.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. There is no school view,
no teacher access and no sharing between parents. We do not sell any of it, we do
not send it to advertisers, and nothing about a child is used for advertising in
any form.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Anthropic</strong> receives the documents you forward, as above.</li>
  <li><strong>Supabase</strong> hosts the database and sends the sign in codes.</li>
  <li><strong>Resend</strong> delivers reminder emails, and receives your email
  address and the contents of that reminder.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>The web version</h2>

<p>FirstDay in a browser has no account and no database. Everything above about
accounts, sign in codes, our database host, reminder emails, Apple and RevenueCat
is about the phone app.</p>

<p><strong>Your children's names and your letters' dates stay in your
browser.</strong> The children you add, what was read out of each letter (its
title, its dates, forms, amounts and supply items, and anything that could not be
filed), and your warning and reminder settings are kept in that browser's storage
for carrierpress.com, on that device. They are not sent to us and not stored on
any server. Another browser or device cannot see them. Clearing the site's data
in your browser erases them, and Safari erases them on its own after about a week
of use without visiting the page, so Account offers <strong>Download a
copy</strong>. <strong>Restore from a copy</strong> reads a downloaded copy in your
browser and adds what is not already there; it never replaces anything, and the
file is not sent anywhere.</p>

<p><strong>Reading a letter.</strong> When you choose <strong>Read it</strong>, the
text you pasted, or the photo or PDF you chose, is sent through a small server of
ours on Cloudflare to
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a> to be read, and
what was read comes back to your browser. The names you added in FirstDay are not
sent with it (the letter may name your child itself): your browser matches the
names afterwards. The letter itself is not kept, in your browser or anywhere else:
neither we nor that server store it.</p>

<p><strong>Reminders.</strong> The web version sends no reminders and no email.
When you choose <strong>Add to my calendar</strong> or <strong>Add every date to my
calendar</strong>, your browser makes a calendar file with each confirmed date, its
title, the child's name if one was matched, and the title of the letter it came
from, and saves it to your device for you to open in your own calendar. It is not
sent to us.</p>

<p><strong>Your license key.</strong> The web version opens only with a license key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on this app's page, it goes to that same server, which asks Gumroad whether the key is good and stores nothing. If it is, your browser keeps the key in an encrypted cookie that scripts on the page cannot read, and about once a day the server asks Gumroad again, so that access ends when a purchase is refunded, a membership ends or a school-year pass runs out. The cookie also counts the letters read that day, so that one key cannot be used without limit. The server keeps no list of keys or visitors. <strong>Remove my key from this browser</strong>, on the app's page, deletes it.</p>

<p><strong>Payments</strong> are processed by Gumroad. FirstDay never receives or stores your payment details. carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> open Account, then <strong>Erase FirstDay from this
browser</strong>. Nothing about your children is held anywhere else to delete.
<strong>Lock FirstDay in this browser</strong> forgets your key here and keeps
everything for when you enter it again.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, every child you set up, every
document and everything read out of them, immediately and unrecoverably.</p>
""",
)

# ── Fluent Hour ─────────────────────────────────────────────────────────────
# tables: profiles sessions turns. converse calls the model. Spoken practice.
APPS["fluenthour"] = dict(
    # Copy genuinely changed: 2 October 2026; 19 November 2026 (the web version
    # section, from FluentHour docs/privacy-policy.md at 6c732b7, and AppGate
    # src/ai/fluenthour.js).
    updated="19 November 2026",
    name="Fluent Hour",
    summary="What Fluent Hour keeps from your spoken practice sessions, and what happens to what you say, on the phone and in a browser.",
    body="""
<p>Fluent Hour gives you one spoken scenario a day, about ten minutes, with no
lessons and no streaks. This policy explains what is kept, where it sits, and who
can reach it.</p>

<h2>Your side of the conversation is sent to Anthropic</h2>

<p>This is the part you are least likely to assume, so it is here rather than at
the bottom. The other side of the conversation is a large language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>. What you say is
transcribed to text and that text is sent so a reply can come back. There is no
way to have the conversation without this, because it is the conversation.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, the language you are learning, and
  whether your subscription is active.</li>
  <li><strong>Each session</strong>: the scenario, when it happened and how long
  it ran.</li>
  <li><strong>Each turn in it</strong>, as text: what you said and what came back.</li>
</ul>

<h2>Audio is not kept</h2>

<p>Speech is turned into text so the conversation can happen, and the recording is
not retained afterwards. What remains is the transcript. There is no voiceprint,
no speaker model and no audio file of you on our servers, and nothing about your
voice is used to train anything.</p>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No name, no age, no location and no payment details.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. There is no teacher view,
no class and no leaderboard. We do not sell any of it and we do not send it to
advertisers.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Anthropic</strong> receives your transcribed turns, as above.</li>
  <li><strong>Supabase</strong> hosts the database and sends the sign in codes.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile and every session and turn,
immediately and unrecoverably.</p>

<h2>The web version</h2>

<p>Fluent Hour in a browser has no account and no database. Everything above about
your account, Supabase, RevenueCat, Apple, stored sessions and turns and deleting
an account is about the phone app.</p>

<p><strong>Your conversations stay in your browser.</strong> The language and level
you chose, every conversation with what you said, the replies and the corrections,
and the minutes you spoke are kept in that browser's storage for carrierpress.com,
on that device. They are not sent to us and not stored on any server. Another
browser or device cannot see them, and clearing the site's data in your browser
erases them, so Account offers <strong>Download a copy</strong>. <strong>Restore
from a copy</strong> reads a downloaded copy in your browser and adds what is not
already there; it never replaces anything, and the file is not sent anywhere.</p>

<p><strong>What is sent for each turn.</strong> The words you said (as text, never
audio), the situation, your language and level, and the conversation so far (up
to the last forty turns) go through a small server of ours on Cloudflare to
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, which writes the
reply and any correction, and the reply comes back to your browser. No name, email
address or account is sent, because there is none. Anthropic processes what it is
sent to return the reply and does not train on it.</p>

<p><strong>Speech recognition is your browser's own.</strong> Fluent Hour asks your
browser to turn what you say into words. Some browsers send the audio to their
maker to do that: Chrome sends it to Google, and Safari to Apple, under their terms
rather than ours. We never receive audio. Where your browser cannot recognise
speech, or you do not allow the microphone, you type instead. The replies are read
aloud by your browser's own voice, so nothing is sent anywhere to be spoken.</p>

<p><strong>Your license key.</strong> The web version opens only with a license
key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on
this app's page, it goes to that same server, which asks Gumroad whether the key is
good and stores nothing. If it is, your browser keeps the key in an encrypted cookie
that scripts on the page cannot read, and about once a day the server asks Gumroad
again, so that access ends when a purchase is refunded or a membership ends. The
cookie also counts the turns taken that day, so that one key cannot be used without
limit. The server keeps no list of keys or visitors.</p>

<p><strong>Payments</strong> are processed by Gumroad. Fluent Hour never receives or
stores your payment details. carrierpress.com is served through Cloudflare, which
handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> open Account, then <strong>Erase Fluent Hour from
this browser</strong>. Nothing about your conversations is held anywhere else to
delete. <strong>Lock Fluent Hour in this browser</strong> only forgets the key.</p>
""",
)

# ── GED Completion ──────────────────────────────────────────────────────────
# tables: profiles orgs org_members org_invites diagnostic_items
# diagnostic_answers subject_status availability study_sessions. No model call.
# A CASEWORKER can see the learner's progress. That is the whole point and the
# whole risk, so it is stated plainly.
APPS["gedcompletion"] = dict(
    updated="2 October 2026",
    name="GED Completion",
    summary="What GED Completion keeps about your studying, and exactly what your caseworker can see.",
    body="""
<p>GED Completion is a completion engine rather than a question bank: it works out
where you are, what is left, and when you can realistically sit each test. This
policy explains what is kept and, most importantly, who else can see it.</p>

<h2>If you joined through a programme, your caseworker can see your progress</h2>

<p>This is the part that matters most, so it is here rather than at the bottom.
GED Completion is often paid for by a workforce programme, a corrections
department or an employer. If you joined using an invite from one of those, staff
at that organisation can see your diagnostic results, which subjects you have
finished, and whether you have been studying.</p>

<p>They can see your progress. They cannot see your individual answers as you work
through a session, and there is no message from us to them about anything you do.
If you would rather nobody saw any of it, do not join through an organisation
invite; an individual account is not visible to anyone but you.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and which organisation you belong to if
  you joined through one.</li>
  <li><strong>Your diagnostic answers</strong>, and what they indicate about each
  subject.</li>
  <li><strong>Your status per subject</strong>, and what the plan says is left.</li>
  <li><strong>The availability you entered</strong>, and the study sessions built
  from it.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No date of birth, no address, no case number, no offence history
and no benefits or immigration information. None of that is asked for, and the
app has nowhere to put it.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database and sends the sign in codes.
This app has no in-app purchase in this version, so nothing about a payment or a subscription reaches Apple or anyone else. Nothing you write is
sent to a language model or to any other company.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, your answers, your status and your
sessions, immediately and unrecoverably. If you belong to an organisation, deleting
your account also ends their visibility of your progress.</p>
""",
)

# ── Handoff ─────────────────────────────────────────────────────────────────
# tables: profiles arrangements parties invites children custody_days messages
# expenses. No model call. The export is unfiltered; the OTHER PARENT sees it.
APPS["handoff"] = dict(
    # Copy genuinely changed: 20 November 2026 (the web version section, from
    # Handoff docs/WEB_API.md and docs/privacy-policy.md at 3bbd297, and the
    # gate's own tables in AppGate f23bb86 src/handoff/object.js). HELD on
    # branch handoff-web until the gate is deployed and Jeffrey says go.
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    # 30 November 2026 (Handoff R2 H14): every setting of a calendar day is kept,
    # the settlement record is named, the daily count is per parent, and invite
    # links carry the code after a # (gate object.js custody_changes, settlements,
    # party_writes; api.js #join=).
    # 7 December 2026: this page is the browser policy. The iPhone app has its
    # own page at /handoff/privacy/iphone/. Live web details newer than that
    # draft, including the invite # fragment, stay.
    updated="7 December 2026",
    name="Handoff",
    summary="What Handoff keeps in a browser for a shared custody arrangement, what the other parent can see, and how the web version is paid.",
    body="""
<p>This page describes Handoff in a browser at carrierpress.com/handoff/app.
The iPhone app has its own policy:
<a href="/handoff/privacy/iphone/">Handoff for iPhone</a>.</p>

<p>Handoff holds a co-parenting calendar, the expenses between two households, and
a message log that can be exported. This policy explains what is kept
and, above all, who else can see it.</p>

<h2>The other parent sees the shared record. Assume everything is on the record.</h2>

<p>This is the part that matters most, so it is here rather than at the bottom.
When you join an arrangement, the other parent sees the custody days, the expenses
and every message in the log. That is the point of the app. Write every message
as though it may be read back later.</p>

<p>Messages cannot be edited or deleted once sent, by you, by them, or by us on
request. That is deliberate, because a log that either side could quietly revise
would be worthless in the situation it exists for. <strong>Write every message as
though it will be read aloud in a courtroom, because it may be.</strong></p>

<p>An expense and the answer to it stay as they were recorded. A calendar day can
be set again. The earlier entry is kept: who the child was with, the reason, who
set it, and when. Both of you can see every version, and an export prints them.
Changing your display name changes only what you write after it.</p>

<h2>What the other parent sees of you</h2>

<p>The display name you choose, beside your messages and expenses and in any
export. Each parent is known to the record by a random number, never an email
address. Until you set a display name, the other parent and any export show you
as "Unnamed parent".</p>

<h2>What an export contains</h2>

<p>An export is the complete message log and expense record for the arrangement,
with timestamps, in the order things happened. It is not filtered, and it is not
your side only. Either party can produce one. We are not a party to your matter,
we do not send anything to any court, and we take no position on how an export is
used.</p>

<h2>This is information about children</h2>

<p>An arrangement names the children it concerns and records where they are on
which days. We ask for as little as the app can work with: a first name and, if
one is given, a date of birth. There is no photograph, no school record and
no location tracking of any kind. Children have no account here, we never contact
them, and nothing about them is used for advertising in any form.</p>

<h2>What the web version holds</h2>

<p>Handoff in a browser has no account, no email address and no sign in. The
shared record is held by a small server of ours on Cloudflare, one separate
store for each arrangement, so that both parents see the same record and neither
of them holds it.</p>

<p><strong>What our server holds for each arrangement:</strong></p>

<ul>
  <li><strong>The arrangement's name</strong>, and when it was started.</li>
  <li><strong>Each parent's display name</strong>, the name the other parent sees,
  and when they joined. Each parent is known to the record by a random number,
  never an email address.</li>
  <li><strong>The children's first names</strong>, and a date of birth only if one is given.</li>
  <li><strong>The calendar</strong>: which parent each child is with on each day set,
  the reason when the usual pattern changes, and who set the day and when.</li>
  <li><strong>Each earlier setting of a calendar day</strong>: which parent, the
  reason, who set it and when.</li>
  <li><strong>Every message</strong>, with the time, the name its author wrote it
  under, and the two hashes that link it to the message before.</li>
  <li><strong>Every expense</strong>: what it was for, the amount, the share asked,
  who raised it, and the other parent's answer and note.</li>
  <li><strong>Who marked an expense settled</strong>, and when.</li>
  <li><strong>Recovery codes and the key that started the arrangement</strong>, kept
  only as hashes. Neither can be read back from what is stored.</li>
  <li><strong>The invite code</strong>, which works once and for seven days. An unused
  one is kept until it is used or a new one replaces it; a used one is kept with the
  date it was used.</li>
  <li>A count of how many changes each parent made each day, for the daily
  allowance, kept for seven days.</li>
</ul>

<p><strong>What it does not hold:</strong> no email address, no account, no password,
no phone number, no location and no payment details. Receipt photographs are not
kept on the web. Payments are processed by Gumroad, and Handoff never receives or
stores your card.</p>

<h2>How the web version is paid</h2>

<p>Payments for the browser version are processed by Gumroad. Handoff never
receives or stores your card. The parent who starts the arrangement pays with
their key. The other parent joins with the invite and pays nothing to read or
add. A key of their own is needed only to export.</p>

<p><strong>Two cookies, both HttpOnly,</strong> so scripts on the page cannot read
them. The <strong>key pass</strong> says this browser holds a current Handoff key:
when you paste your license key on this app's page, our server asks Gumroad whether
it is good, keeps the key in an encrypted cookie in your browser, and asks Gumroad
again about once a day, so that it ends when a purchase is refunded or a membership
ends. The <strong>party cookie</strong> says which parent you are in which
arrangement, and it is what opens the record. The key pays; it never decides who
you are.</p>

<p><strong>Joining.</strong> The parent who starts the arrangement pays for it with
their key. The other parent joins with the invite link, gives the name the other
parent will see, and pays nothing to read the record or add to it. A key of their
own is needed only to export it. Each parent is shown a <strong>recovery
code</strong> once, when they start or join. It is the only way back into the record
from another browser, and we cannot show it again: we keep only its hash.</p>

<p><strong>Nothing in the record can be edited or deleted by either parent.</strong>
No message, no expense and no answer to an expense can be changed or removed, by you,
by the other parent, or by us on request. A calendar day can be set again. The day
then shows the new setting, and every earlier setting is kept: which parent, the
reason, who set it and when. Both parents see them, and an export prints them.
Changing your display name changes
only what you write after it: what you already wrote keeps the name it was sealed
with.</p>

<p><strong>An export</strong> is built in your browser from the whole record for the
dates you choose, with no way to choose only some messages, and saved to your device
as a text file. Once you send it to someone, it is theirs. Anyone can check one at
carrierpress.com/handoff/verify/, which runs in their own browser and sends nothing
anywhere.</p>

<p>The hash chain shows messages were not altered after they were sealed. It does
not show the words are true. Timestamps are our server's clock. An export states
the message count and the final hash because a cut-off tail is not visible from
the chain alone.</p>

<p><strong>No AI, no advertising, no analytics of its own.</strong> Nothing either of you writes
is sent to a language model, and Handoff adds no tracking script of its own to any page.
carrierpress.com is served through Cloudflare, which handles your IP address and each
request the way any web host does.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<p>An invite link carries its code after a # in the address, which is never sent to any server; the page removes it from the address as soon as it opens.</p>

<p><strong>If a subscription ends,</strong> both parents can still read the record
and add to it. Exporting pauses until a key is current again.</p>

<p><strong>Leaving.</strong> Account, then <strong>Leave this arrangement</strong>.
Your place in it closes for good and your recovery code stops working. The record
stays for the other parent, with what you wrote under the name you wrote it with,
because the other parent's copy of a joint record is not yours to delete. An
arrangement nobody is left in is erased, everything in it. <strong>Forget this
browser</strong> only clears the party cookie there; your place and the record are
untouched, and your recovery code brings you back.</p>
""",
)

# ── Handoff, iPhone-only ────────────────────────────────────────────────────
# Draft of 7 December 2026 from Handoff. StoreKit / App Store only: no Gumroad,
# no license keys, no web checkout. Emitted to /handoff/privacy/iphone/ by
# make_privacy.IOS_PAGES, which is the URL the iPhone app opens.
APPS["handoff-iphone"] = dict(
    name="Handoff",
    updated="7 December 2026",
    summary="What the Handoff iPhone app keeps for a shared custody arrangement, what the other parent can see, and what stays on this iPhone.",
    body="""
<p>This page is only about the iPhone app. It does not describe any other way of
paying for Handoff.</p>

<h2>The record belongs to both of you</h2>

<p>When you join an arrangement, the other parent sees the custody days, the
expenses, and every message. Messages cannot be edited or deleted by either of
you, or by us on request. Neither of you can remove the other. Closing your
account does not delete the shared record.</p>

<p>Your email address is never shown to the other parent. Until you set a display
name, they see "Unnamed parent".</p>

<h2>What the iPhone app collects</h2>

<ul>
  <li>Your email address, used to sign you in with a code. Ordinary accounts do
  not have a password.</li>
  <li>The display name you choose.</li>
  <li>Children's first names, and a date of birth only if you enter one.</li>
  <li>Messages, with the time and the name they were written under, and the
  hashes that link each one to the one before.</li>
  <li>Expenses: what they were for, the amount, the share asked, and whether the
  other parent agreed. This version does not collect receipt photographs, and it
  does not ask for the camera or the photo library.</li>
  <li>Custody days: which parent a child is with, and a reason when you add
  one.</li>
  <li>Whether your subscription is active, and when the current period ends. The
  other parent is not shown your billing details.</li>
  <li>Your timezone, so a reminder can use your own calendar.</li>
</ul>

<p>Handoff does not collect location, and it does not use the data for
advertising or tracking.</p>

<h2>On this iPhone</h2>

<p>Sign-in is kept in the iPhone keychain. A small note for the App Store rating
prompt stays on the device: how often something went well, the last two days it
did, and the app version last asked. It does not leave the phone.</p>

<p>If you allow calendar access, Handoff looks for a calendar named Handoff,
creates it if needed, and adds all-day custody events there. It reads that
calendar so a changed day replaces its event instead of adding a second one. The
event title is the child's name and who they are with. The note is the reason,
if you wrote one. Those events stay on this iPhone.</p>

<p>If you turn on notifications, Handoff saves a reminder on this iPhone for the
evening before a custody day. It can also alert you to a new message or an
expense request when iOS runs a background check. iOS chooses when that check
runs. The alert does not include the message text or the amount.</p>

<h2>Where it goes</h2>

<p>The shared record is stored with Supabase, which also sends the sign-in
codes.</p>

<p>Subscriptions are sold through the App Store. RevenueCat sits between the app
and Apple and tracks whether your subscription is active. It receives purchase
events and an identifier for your account. Apple charges your Apple ID. Card
details go to Apple and never to us.</p>

<p>An export is built on your iPhone and leaves through the share sheet, to
whoever you send it to.</p>

<p>Nothing you write is sent to a language model. We do not sell the record and
we do not send it to advertisers.</p>

<h2>What the tamper check does and does not prove</h2>

<p>Each message is hashed with the one before it. Removing, altering, or
reordering a message breaks the hashes after it. Either of you can run the check
in the app.</p>

<p>The check does not say the words are true. Timestamps are our server's clock,
not an independent timestamping authority. The chain by itself cannot prove that
messages after the last one shown were left off. An export states the message
count and the final hash so the other parent can compare.</p>

<h2>Payment</h2>

<p>Handoff Parent is an auto-renewable subscription from the parent who starts
the arrangement: $14.99 a month or $143.99 a year in the US, or the price Apple
shows for your storefront. The parent who is invited is included and is not
asked to subscribe.</p>

<p>Reading and adding are not gated. After a three-day trial, export requires
that subscription. If it lapses, both parents can still read and add. Export
pauses until the subscription is current again.</p>

<h2>Deleting your account</h2>

<p>Account, then Leave and delete my account. That removes your sign-in and your
profile. The shared log, expenses, and calendar stay for the other parent, with
your display name on what you wrote. Messages keep the account number they were
sealed with, because that number is part of the hash. After deletion it is not
linked to your email. If nobody is left in the arrangement, the arrangement is
removed.</p>

<h2>Children</h2>

<p>Handoff is for parents and carers. Children do not have accounts. Information
about a child comes from you.</p>

<h2>Changes</h2>

<p>Material changes will be told in the app before they take effect.</p>
""",
)

# ── House Ledger ────────────────────────────────────────────────────────────
# tables: profiles homes systems service_events tasks documents records
# reminder_sends. _shared model call.
APPS["houseledger"] = dict(
    updated="2 October 2026",
    name="House Ledger",
    summary="What House Ledger keeps about your home and its service history, and what happens to documents you photograph.",
    body="""
<p>House Ledger is the service record for a house: what is in it, how old, under
what warranty, and who last touched it. This policy explains what is kept.</p>

<h2>Documents you photograph are sent to Anthropic to be read</h2>

<p>This is the part you are least likely to assume, so it is here rather than at
the bottom. When you photograph a warranty, an invoice or a manual, the image is
sent to a large language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, which reads it and
returns the dates and figures. The whole document goes, including a contractor's
details or your own address if they appear on it.</p>

<p>Nothing is sent unless you photograph something.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether your subscription is active.</li>
  <li><strong>Your home</strong>, and the systems in it with their ages and
  warranty dates.</li>
  <li><strong>Every service event</strong>: what was done, when, by whom, and what
  it cost.</li>
  <li><strong>Documents you photograph</strong> and the structured records read
  from them.</li>
  <li><strong>Tasks and a record of reminders sent</strong>, so the same one is not
  sent twice.</li>
</ul>

<h2>A note on contractors</h2>

<p>If you record who serviced something, you are storing a business contact in
your own record. We do not contact them, do not build any profile of them, and do
not sell or share contractor details with anyone.</p>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No property valuation, no mortgage or insurance policy details, and
no payment card details.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. There is no agent view and
no sharing feature. We do not sell any of it and we do not send it to advertisers.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Anthropic</strong> receives documents you photograph, as above.</li>
  <li><strong>Supabase</strong> hosts the database and sends sign in codes.</li>
  <li><strong>Resend</strong> delivers reminder emails, and receives your email
  address and the contents of that reminder.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, the home, every system, service
event and document, immediately and unrecoverably. The record is meant to hand
over cleanly when you sell, so export it before you delete rather than after.</p>
""",
)

# ── Books for One (slug: soleledger) ────────────────────────────────────────
# tables: profiles sources transactions estimated_payments forms_1099 documents
# records reminder_sends. _shared model call. Financial. CPA gate lifted by
# REMOVING the derivation, so the app states no tax conclusion.
APPS["soleledger"] = dict(
    name="Books for One",
    # Copy genuinely changed: 2 October 2026 (Resend and RevenueCat added, the
    # "no EIN" claim corrected); 15 November 2026 (the web version section);
    # 16 November 2026 (Rentals, from Doorstop: SoleLedger docs/privacy-policy.md
    # at 03c1479, the tenant's name, the in-browser Doorstop copy); 17 November
    # 2026 (the Doorstop copy paragraph removed: Doorstop was unpublished with no
    # buyers, so no browser holds a Doorstop ledger to copy);
    # 6 December 2026 (SoleLedger docs/privacy-policy.md at 644794d, same text as
    # e442faa: a document is sent only after a yes, a payer TIN is not kept as a
    # field, reminder emails carry the quarterly figure, an earlier rentals
    # backup can be copied in the browser, and deletion names rentals and the
    # reminder history).
    updated="6 December 2026",
    summary="What Books for One keeps about your freelance income, deductions and rentals, and what it deliberately does not work out for you.",
    body="""
<p>Books for One is a freelancer's books: income, deductions, quarterly payments
and 1099 reconciliation, with a Rentals section for property you let. This policy
explains what is kept.</p>

<h2>Documents you photograph are sent to Anthropic to be read</h2>

<p>This is the part you are least likely to assume, so it is here rather than at
the bottom. Before the first document, Books for One asks whether it may send
documents to Anthropic, an AI company, and nothing is sent until you say yes. You
can stop it on Account. When you then photograph a receipt, an invoice or a 1099,
or in Rentals a lease or a mortgage statement, the image is sent to a large
language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, which reads it and
returns the figures. The whole page goes, including any names, addresses and tax
ID numbers printed on it. Anthropic processes it to return the result and does
not train on it.</p>

<p>Nothing is sent unless you agree and then add a document. Figures you type stay
on our database. On the phone, the app also keeps whether you allowed documents
to be sent, and when.</p>

<h2>It does not tell you what to pay</h2>

<p>Worth stating because the app used to be built the other way. Books for One
records what you earned and spent and tracks what you have paid. It does not work
out a safe harbour figure or tell you what a quarterly payment should be. You
enter your own target, and it counts against it.</p>

<p>That is a deliberate limit rather than a missing feature. A rule applied without
knowing your filing status can be confidently and expensively wrong, and nothing
here is tax advice. For that, ask somebody licensed to give it.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether your subscription is active.</li>
  <li><strong>Your income sources</strong>, and every transaction with its amount,
  date, category and your notes.</li>
  <li><strong>The estimated payments you record</strong> as having been made, and the
  annual estimated-tax total you enter. Books for One does not work that total
  out. A quarter of it, less what you have paid, appears in reminder emails.</li>
  <li><strong>1099 forms</strong> you enter or photograph, and how they reconcile.
  No taxpayer identification number is saved as a field: when a 1099 is read, the
  number is dropped and any number shaped like one is masked. Forms are matched
  by the payer's name or by the payments you tick.</li>
  <li><strong>Your rentals, if you let property</strong>: a name and an optional
  address for each unit, and for each lease the tenant's name, its dates, the
  monthly rent and any deposit held. Rental entries are stored like the rest of
  your books, against their unit.</li>
  <li><strong>Documents you photograph</strong>, stored as taken, and what was read
  out of them. A number printed on the photograph remains in that image. Where
  the reader saw something it could not place, that text is kept and shown to
  you.</li>
</ul>

<p><strong>The tenant's name is somebody else's personal information held in your
account</strong>, kept because a lease is part of the record behind a Schedule E.
It is visible only to you.</p>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No bank connection and no card details. The app never asks for
either and has nowhere to put them.</p>

<p><strong>Your own Social Security number is never asked for, and a payer's
taxpayer identification number is not saved as a field.</strong> It is dropped
when a 1099 is read. The photograph is still stored as taken, so a number printed
on it remains in that image.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. Nothing is filed with any
tax authority, and nothing is sent to anyone on your behalf. We do not sell any of
it and we do not send it to advertisers.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Anthropic</strong> receives documents you photograph, as above, and only
  after you agree.</li>
  <li><strong>Supabase</strong> hosts the database and sends sign in codes.</li>
  <li><strong>Resend</strong> delivers reminder emails, and receives your email
  address and the contents of that reminder. Email reminders are on once you have
  entered an annual target; turn them off with "Email me as well" on Account.
  There is no newsletter and no marketing mail.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>The web version</h2>

<p>Books for One in a browser has no account and no database. Everything above
about accounts, stored scans and our database is about the phone app.</p>

<p><strong>Your books stay in your browser.</strong> Transactions, 1099s, logged
payments, your rental units and leases, your answers and your quarterly figure are
kept in that browser's storage, on that device. They are not sent to us and not
stored on any server. Clearing the site's data in your browser erases them,
Safari erases them on its own after about a week of use without visiting the page,
and another computer cannot see them, so Account offers <strong>Download a
backup</strong> and <strong>Restore from a backup</strong>. The app keeps the date
of your last backup, and nothing else about it, so it can tell you when it is old,
and once something is saved it asks your browser to keep its storage; the browser
may say no.</p>

<p><strong>Earlier rental records, only if you ask.</strong> If an earlier rentals
app was used in the same browser, Rentals offers to copy its units, leases and
entries in. That copy happens inside your browser: nothing is sent anywhere, and
the earlier records are read but not changed. A copy file downloaded from it can
be restored the same way.</p>

<p><strong>Reading a document.</strong> Books for One asks once before the first
document is sent, and sends nothing until you agree. When you add a photo or a PDF, your browser
sends it to our server (a Cloudflare Worker), which passes it to the Anthropic API
and returns what it read to your browser. Neither our server nor Cloudflare keeps
the document or the reading, and the scan is not stored anywhere afterwards, so
keep your original. Anthropic does not use data submitted through its API to train
its models.</p>

<p><strong>Reminders.</strong> There are no reminder emails on the web. Account
offers a calendar file of the quarterly dates for your own calendar, built in your
browser. The working papers and the backup are files your browser saves for you.
They go nowhere else.</p>

<p><strong>Your license key.</strong> The web version opens only with a license key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on this app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and stores nothing. If it is, your browser keeps the key in an encrypted cookie that scripts on the page cannot read, and about once a day the server asks Gumroad again, so that access ends when a purchase is refunded or a subscription ends. The server keeps no list of keys or visitors. <strong>Remove my key from this browser</strong>, on the app's page, deletes it.</p>

<p><strong>Payments</strong> are processed by Gumroad. Books for One never receives or stores your payment details. carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> use Account, then <strong>Erase my books from this
browser</strong>. Nothing about your books is held anywhere else to delete.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile and every source, transaction,
payment, 1099, rental unit and lease, stored scan and your reminder history,
immediately and unrecoverably. You may be required to
keep records for several years, so export a year before you delete it.</p>
""",
)

# ── Pantry ──────────────────────────────────────────────────────────────────
# tables: profiles items suggestions documents records. _shared + suggest-dinner.
APPS["pantry"] = dict(
    # Copy genuinely changed: 2 October 2026; 19 November 2026 (the web version
    # section, from Pantry docs/privacy-policy.md at be05e52, and AppGate
    # src/ai/pantry.js).
    updated="19 November 2026",
    name="Pantry",
    summary="What Pantry keeps about the food in your kitchen, and what is sent away to read a receipt or suggest a meal, on the phone and in a browser.",
    body="""
<p>Pantry starts from what you already have and what expires first, rather than
from a menu. This policy explains what is kept.</p>

<h2>Your item list is sent to Anthropic to suggest a meal</h2>

<p>This is the part you are least likely to assume, so it is here rather than at
the bottom. When you ask for a suggestion, the items you have on hand are sent to
a large language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, which proposes
what to cook. If you photograph a receipt, that image is sent to be read as well.</p>

<p>Nothing is sent unless you ask for a suggestion or photograph something.
Adding an item by hand stays on our database.</p>

<h2>What a food list can reveal</h2>

<p>Worth saying plainly: what somebody eats can imply a religion, a health
condition or a household size. We do not analyse your list for any of that, do not
segment or profile you on it, and never sell or share it. It exists to answer one
question, which is what to cook tonight.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether your subscription is active.</li>
  <li><strong>Every item you have</strong>, with quantity and any expiry date.</li>
  <li><strong>The suggestions made</strong>, so you are not offered the same thing
  repeatedly.</li>
  <li><strong>Receipts you photograph</strong> and the items read out of them.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No grocery store account, no loyalty card, no purchase history from
any retailer, and no payment details.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Anthropic</strong> receives your item list when you ask for a
  suggestion, and any receipt you photograph.</li>
  <li><strong>Supabase</strong> hosts the database and sends the sign in codes.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, every item, suggestion and receipt,
immediately and unrecoverably.</p>

<h2>The web version</h2>

<p>Pantry in a browser has no account and no database. Everything above about your
account, Supabase, RevenueCat, Apple, stored receipt images and deleting an account
is about the phone app.</p>

<p><strong>What is in your kitchen stays in your browser.</strong> The things you
add, where they are kept and their dates, what you used and what you threw away,
what was read off each receipt, the dinner ideas you were given, and what you wrote
in "what you cannot eat", "what you would rather not" and how many people you cook
for are kept in that browser's storage for carrierpress.com, on that device. They
are not sent to us and not stored on any server. Another browser or device cannot
see them, and clearing the site's data in your browser erases them, so Account
offers <strong>Download a copy</strong>. <strong>Restore from a copy</strong> reads
a downloaded copy in your browser and adds what is not already there; it never
replaces anything, and the file is not sent anywhere.</p>

<p><strong>Reading a receipt.</strong> When you photograph or choose a receipt, or
paste the text of one or of an online order email, that photo, PDF or text is sent
through a small server of ours on Cloudflare to
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a> to be read, and
what was read (the shop, the date, the total and the food on it) comes back to your
browser. A grocery receipt names a shop, a date, what you bought and sometimes the
last digits of a payment card. The photo, PDF or text itself is not kept, in your
browser or anywhere else.</p>

<p><strong>Dinner ideas.</strong> When you ask what to cook, your browser sends,
through the same server to Anthropic: the name of each thing still in your pantry,
where it is kept and how many days it has left (under a number your browser makes
up); what you wrote in "what you cannot eat" and "what you would rather not"; how
many people you cook for; and the titles of recent ideas, so the same dinners do not
come round. The first of those is usually health information about someone in your
household, and it is sent for exactly one reason: an idea cannot keep a food out
without being told what it is. No name, email address or account is sent, because
there is none. The ideas come back to your browser and are kept there.</p>

<p>Anthropic processes what it is sent to return the result and does not train on
it.</p>

<p><strong>No reminders.</strong> The web version sends no notifications and no
email.</p>

<p><strong>Your license key.</strong> The web version opens only with a license
key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on
this app's page, it goes to that same server, which asks Gumroad whether the key is
good and stores nothing. If it is, your browser keeps the key in an encrypted cookie
that scripts on the page cannot read, and about once a day the server asks Gumroad
again, so that access ends when a purchase is refunded or a membership ends. The
cookie also counts the receipts read and the ideas asked for that day, so that one
key cannot be used without limit. The server keeps no list of keys or visitors.</p>

<p><strong>Payments</strong> are processed by Gumroad. Pantry never receives or
stores your payment details. carrierpress.com is served through Cloudflare, which
handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> open Account, then <strong>Erase Pantry from this
browser</strong>. Nothing about your kitchen is held anywhere else to delete.</p>
""",
)

# ── Paper Trail ─────────────────────────────────────────────────────────────
# tables: profiles documents records alerts reminder_sends. _shared model call.
APPS["papertrail"] = dict(
    # Copy genuinely changed: 2 October 2026; 16 November 2026 (the web version
    # section); 17 November 2026 (the Home section, from PaperTrail 6defc57
    # docs/privacy-policy.md).
    updated="17 November 2026",
    name="Paper Trail",
    summary="What Paper Trail keeps from the receipts, warranties and policies you photograph, and where those images go.",
    body="""
<p>Paper Trail turns the pile of paperwork into facts with dates, and warns you
before something lapses. This policy explains what is kept.</p>

<h2>Everything you photograph is sent to Anthropic to be read</h2>

<p>This is the part you are least likely to assume, so it is here rather than at
the bottom. The whole point of the app is reading documents, and that reading is
done by a large language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>. Every image you
add is sent in full.</p>

<p>Because the app takes whatever paperwork you have, that can be a wider range of
information than you intended in the moment: an insurance policy carries a policy
number, a receipt can carry the last four digits of a card, a warranty carries your
address. <strong>Photograph the document you want tracked, and cover anything on it
you would rather not send.</strong></p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether your subscription is active.</li>
  <li><strong>Every document image</strong> you add, kept so you can find the
  original again.</li>
  <li><strong>The structured record</strong> read out of each one: what it is, what
  it covers, and the dates that matter.</li>
  <li><strong>Alerts</strong> for expiry, and a record of reminders sent so the same
  one is not sent twice.</li>
  <li><strong>Your home, if you keep it here.</strong> The Home section is optional
  and starts only when you add something to it. It holds what you tell it or what a
  document you file says: the equipment in the house (its kind, make, model, serial,
  the year it was fitted, its filter size, its warranty date), the maintenance jobs
  scheduled for it, the jobs you mark done, and the work read off invoices and
  inspection reports (who did it, their phone number if printed, the date and the
  cost). An address, only if you type one in for the top of the service record.</li>
</ul>

<p><strong>The service record you hand over.</strong> When you choose to download or
share it, it is made on your device from the Home section and goes only where you
send it. It names contractors and costs, so read it before you send it.</p>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. Nothing is asked for as a field beyond what you choose to
photograph, and no payment card details ever reach us.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. There is no household or
shared view. We do not sell any of it, we do not send it to advertisers, and we do
not analyse your documents for anything except the dates you asked us to track.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Anthropic</strong> receives every document you photograph.</li>
  <li><strong>Supabase</strong> hosts the database and sends sign in codes.</li>
  <li><strong>Resend</strong> delivers reminder emails, and receives your email
  address and the contents of that reminder.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>The web version</h2>

<p>Paper Trail in a browser has no account and no database. Everything above about
accounts, sign in codes, Supabase, Resend, RevenueCat and stored images is about
the phone app.</p>

<p><strong>Your drawer stays in your browser.</strong> The records read from your
documents, the scans themselves (each photo or PDF, kept beside the dates read from
it), and everything in the Home section (your equipment, its jobs, its history and
any address you typed) are kept in that browser's storage for carrierpress.com, on
that device. They are not sent to us and not stored on any server. Another browser
or device cannot see them, and clearing the site's data in your browser erases them,
so Account offers <strong>Download a copy of my drawer</strong>, scans and the Home
section included.
<strong>Restore from a copy</strong> reads a downloaded copy in your browser and
adds what is not already there; it never replaces anything, and the file is not
sent anywhere.</p>

<p><strong>Documents you choose to have read.</strong> A photo or PDF you pick, or
an email you paste, is sent, through a small server of ours on Cloudflare, to
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a> to be read, and the
reading comes back to your browser. The whole document goes, including anything on
it you were not thinking about, such as an address or an account number. Neither we
nor that server keep the document or the reading. Photos are shrunk in your browser
before they leave.</p>

<p><strong>Reminders.</strong> The web version sends no reminders and no email.
When you choose <strong>Add to my calendar</strong>, your browser makes a calendar
file with the item's title, the vendor, the date and how it was read (for a house
job, its name, the equipment and the due date), and saves it to your device for you
to open in your own calendar. It is not sent to us.</p>

<p><strong>Your license key.</strong> The web version opens only with a license key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on this app's page, it goes to that same server, which asks Gumroad whether the key is good and stores nothing. If it is, your browser keeps the key in an encrypted cookie that scripts on the page cannot read, and about once a day the server asks Gumroad again, so that access ends when a purchase is refunded or a membership ends. The cookie also counts the documents read that day, so that one key cannot be used to read without limit. The server keeps no list of keys or visitors. <strong>Remove my key from this browser</strong>, on the app's page, deletes it.</p>

<p><strong>Payments</strong> are processed by Gumroad. Paper Trail never receives or stores your payment details. carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> open Account, then <strong>Erase my drawer from
this browser</strong>. Nothing about your drawer is held anywhere else to delete.
<strong>Lock Paper Trail in this browser</strong> forgets your key here and keeps
the drawer for when you enter it again.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, every document image, every record
and every alert, immediately and unrecoverably. If a document is the only copy you
have, save it elsewhere before you delete.</p>
""",
)

# ── Permit Path ─────────────────────────────────────────────────────────────
# Rewritten 7 December 2026. Permit Path has moved into Who Serves and no
# longer collects anything on its own. The old note (profiles, jurisdictions,
# permit_types, requirements, applications, application_steps) described the
# standalone app this page used to document.
APPS["permitpath"] = dict(
    updated="7 December 2026",
    name="Permit Path",
    summary="Permit Path no longer collects anything on its own. The Who Serves privacy policy now applies.",
    body="""
<p>Permit Path has moved into Who Serves. Permit Path no longer collects
anything on its own. The
<a href="/whoserves/privacy/">Who Serves privacy policy</a> now applies.</p>

<p>Use Who Serves in your browser at
<a href="/whoserves/app/">carrierpress.com/whoserves/app</a>. Help is on the
<a href="/whoserves/">Who Serves support page</a>.</p>

<h2>Permit checklists in Who Serves</h2>

<p>For an address in Volusia County, Florida, the web version can show a
building permit checklist. The boxes you tick and the two dates you may enter
(when the permit issued, and the last inspection that passed) are kept in your
browser's own storage for this site and are never sent anywhere, not to us and
not to Google. Clearing site data removes them.</p>
""",
)

# ── PillProof ───────────────────────────────────────────────────────────────
# tables: profiles households memberships recipients device_links pairing_codes
# medications schedules doses pairing_attempts. No model call.
# The person tracked is USUALLY NOT the payer. Health data about a third party.
APPS["pillproof"] = dict(
    # Copy genuinely changed: 16 November 2026 (the family Updates feed and
    # Appointments, and who recorded each dose: PillProof docs/privacy-policy.md
    # at 4035984); 20 November 2026 (the web version section, from PillProof
    # docs/privacy-policy.md at ae178d7, and AppGate 30f0473).
    updated="20 November 2026",
    name="PillProof",
    summary="What PillProof keeps about the person taking the medication, who is usually not the person paying for the app, and what the family writes to each other about them, on the phone and in a browser.",
    body="""
<p>PillProof records that a dose was taken, and is usually paid for by an adult
child on behalf of a parent. This policy explains what is kept and who can see it.</p>

<p><strong>In this version a dose is confirmed in the app, not by photographing the
pill.</strong> Each confirmation records the time and which account confirmed it, so
a carer confirming on someone's behalf is recorded as the carer rather than as the
person taking the medication. One reference photograph per medication is stored, so
the person taking it can see what the pill should look like.</p>

<h2>The person tracked is usually not the person who signed up</h2>

<p>This is the part that matters most, so it is here rather than at the bottom. If
you set PillProof up for a parent, you are creating a record of another adult's
medication and daily behaviour, and they are the subject of it.</p>

<p>They are an adult and it is their health information. <strong>Set this up with
them, not for them.</strong> A person old enough to take their own medication is old
enough to be told that the times they took it are being sent to somebody else, and
the app is designed to be visible on their device rather than hidden on it.</p>

<p>If the person cannot meaningfully agree to that, the decision you are making is a
legal one about capacity and authority, and it is not one this app can make or
verify for you.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether the subscription is active.</li>
  <li><strong>The household</strong>, its members, and who is the recipient.</li>
  <li><strong>The medications and schedules</strong>: names, doses and times.</li>
  <li><strong>Each dose</strong>: whether it was confirmed, and when, and who in the
  family recorded it.</li>
  <li><strong>Updates the family writes to each other</strong> about the person they
  care for, each marked as health, how they are, or day to day, with the name of
  whoever wrote it and whether somebody has done what it asked.</li>
  <li><strong>Appointments</strong>: what, when, where, any notes, and which family
  member said they would take them.</li>
  <li><strong>The name you choose to be shown to your family</strong>, if you set
  one. Your email address is never shown to other members of the household.</li>
  <li><strong>The device pairing</strong> between the two phones, and attempts to
  pair.</li>
</ul>

<h2>Photographs of pills</h2>

<p>A photograph of each tablet is kept so whoever gives it can see what it looks
like, and a dose can be recorded with a photograph, which is kept with that dose.
Those images are of medication rather than of a person. They are not sent to a
language model, are not used to identify anybody, and no face recognition of any
kind exists in this app.</p>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to an email
address. <strong>No location and no movement tracking of any kind</strong>, which is
deliberate: this app tells you a dose was taken, not where somebody is. No
diagnosis, no clinical notes, no insurance details and no payment card details.</p>

<h2>Who can see it</h2>

<p>Members of the household you set up, and nobody else using the app. Every table
checks the signed in account against the household before returning anything.
Updates and appointments are visible to the members of the household; they are not
shown on the phone of the person being cared for. There
is no clinician view, no pharmacy access and no sharing outside the household. We do
not sell any of it and we do not send it to advertisers.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database and sends the sign in codes.
<strong>RevenueCat</strong> sits between the app and the app store and tracks
whether your subscription is active, receiving the purchase events and an
identifier for your account. <strong>Apple</strong> handles the payment itself;
card details go to Apple and never to us.</p>

<h2>Deleting it</h2>

<p>Deleting the account removes the household, its members, the medications,
schedules and every dose record, immediately and unrecoverably. The recipient can
unpair their device at any time, which stops any further record being made.</p>

<h2>The web version</h2>

<p>PillProof in a browser, at carrierpress.com/pillproof/app, has no account, no
database and no second device. Everything above about accounts, the phone of the
person taking the medication, our storage provider, payments through Apple and
deleting an account is about the phone app. In the browser there is one device, the
carer's.</p>

<p><strong>Your records stay in your browser.</strong> The people you look after,
their medicines (name, dose and instructions as typed from the box) and the times
and days each is taken, each dose that fell due and what happened to it (taken, with
the time and the name chosen; skipped, with the reason and the name chosen; or not
marked), the updates you write, the appointments, and the names offered when
something is recorded are kept in that browser's storage for carrierpress.com, on
that device. Nothing you record is sent to us or stored on any server.</p>

<p><strong>Photos</strong> (a photo of each tablet, and any photo added when a dose is
recorded) are made smaller in your browser and kept in its own storage on that
device. They are pictures somebody chose to keep, not proof or verification of
anything, and they are not sent anywhere.</p>

<p>A dose recorded in the browser says whose word it is by the name chosen there,
such as "8:04am, Cal". It is never shown as coming from the phone of the person
taking the medication, because on the web there is none.</p>

<p><strong>The Updates feed is not shared live.</strong> Another browser or device
cannot see anything here. The family see what the carer chooses to send them:
Account offers a <strong>family summary</strong> (the medicines as typed, the last
seven days of doses as recorded, anything still needing doing and the appointments
coming up) to download as a text file or print. Once you send it to someone, it is
theirs.</p>

<p><strong>Your copy.</strong> Clearing the site's data in your browser erases
everything, so Account offers <strong>Download a copy</strong> (everything, photos
included, as one file saved to your device). <strong>Restore from a copy</strong>
reads a downloaded copy in your browser and adds what is not already there; it never
replaces anything, and the file is not sent anywhere.</p>

<p><strong>No AI, no reminders.</strong> PillProof on the web makes no AI calls and
sends no reminders or notifications of any kind. The only requests it makes are to
carrierpress.com: to check your license key is still current, and, when you lock it,
to forget the key.</p>

<p><strong>Your license key.</strong> The web version opens only with a license key,
from your Gumroad receipt or a Carrier Press Access key. When you paste it on this
app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad
whether the key is good and stores nothing. If it is, your browser keeps the key in
an encrypted cookie that scripts on the page cannot read, and about once a day the
server asks Gumroad again, so that access ends when a purchase is refunded or a
membership ends. The server keeps no list of keys or visitors.</p>

<p><strong>If the subscription lapses on the web,</strong> PillProof still opens in
that browser, today's list stays, and doses can still be marked taken or skipped,
and undone. A lapse never stops either, and nothing you recorded is removed. Anything
else that pauses until the key is current again says so in a single line.</p>

<p><strong>Payments</strong> are processed by Gumroad. PillProof never receives or
stores your payment details. carrierpress.com is served through Cloudflare, which
handles your IP address and each request the way any web host does.</p>

<p><strong>To erase it,</strong> open Account, then <strong>Erase PillProof from this
browser</strong>. That deletes everything PillProof kept in that browser, photos
included. We cannot recover it, because we never had it. It does not cancel your
Gumroad purchase; manage that from your Gumroad receipt. <strong>Lock PillProof in
this browser</strong> forgets your key there and keeps everything for when you enter
it again.</p>

<p>PillProof is not a medical device: it records, it does not advise. If something in
it looks wrong, the box and the pharmacist are right.</p>
""",
)

# ── Porchlight ─────────────────────────────────────────────
# tables: profiles porches listings reports. Functions: delete-account only.
# No model call. PUBLISHES COORDINATES OF A HOME, which no other app here does,
# so that leads. Read from 0001_init.sql 2026-09-07: porches holds lat/lng plus
# created_lat/created_lng, a landmark, five booleans and a required ends_at.
# There is NO address column anywhere in the schema. purge_expired_porches()
# DELETES rather than hides, so retention is a fact and not a promise.
APPS["porchlight"] = dict(
    name="Porchlight",
    updated="2 October 2026",
    summary="Porchlight puts the location of your front door on a public map, on purpose, for one night. Here is exactly what that means and what it does not.",
    body="""
<p>Porchlight is the opt-in map of which doors are giving out candy on Halloween,
and what they are offering. This policy explains what is published, what is kept,
and what is deliberately impossible here.</p>

<h2>Adding your porch publishes where you live</h2>

<p>This is the most important sentence on the page, so it is the first one.
When you add your porch, the location of your door appears on a map that every
other person using the app in your area can see, along with whatever you said you
are offering and the hours you gave. That is the entire product and it is not a
side effect.</p>

<p>It is the same signal a lit porch has sent to every stranger on the street for
a century, with more detail and a stop time attached. But a lightbulb is not
searchable and this is, so you should decide to publish deliberately rather than
discover it afterwards.</p>

<p><strong>Doing nothing publishes nothing.</strong> If you do not add your porch,
there is no row for your house and no way for anyone else to create one. A
household that wants to be left alone is not shown as declining or unavailable
&mdash; it simply is not on the map, indistinguishable from a house nobody asked.</p>

<h2>There is no way to mark a house as one to avoid</h2>

<p>No part of this app lets anyone say anything about a house other than their
own. There is no column that could hold it, no reporting reason that creates it
and no screen that would show it. This is refused rather than postponed: an
unverifiable public accusation attached to a private address is defamation with a
map reference, and it would be unmoderatable on the single night it was used.</p>

<h2>Your address is never stored, because it is never asked for</h2>

<p>There is no address field in this app and no address column in its database.
What is stored is a coordinate you placed yourself, plus a free-text landmark if
you chose to write one &mdash; the sort of thing neighbours already say to each
other, like &ldquo;the blue one with the big oak.&rdquo; You decide how specific
that is, and you can leave it empty.</p>

<h2>Your device location, and the one thing it is for</h2>

<p>When you add or move your porch, the app records where your device was standing
at that moment and refuses the pin if it is not within about sixty metres. That
check is the only reason location permission is requested, and it exists to stop
somebody pinning a neighbour's door &mdash; which is this product's worst possible
failure, because it points children at a house whose household never agreed to
open it.</p>

<p>Location is requested <strong>while you are using the app only</strong>. There
is no background location, no tracking, and no history of anywhere you went. The
coordinate is used at the moment you create the pin and to draw the map around
you, and nothing keeps a trail.</p>

<h2>The map does not exist in November</h2>

<p>Every porch requires a stop time; there is no way to publish one without an
end. Pins are <strong>deleted</strong> two days after their window closes, and
community listings thirty days after theirs. Deleted, not hidden: a hidden row is
still a record that a particular household expected children at a particular place
on a particular night, kept indefinitely for a purpose nobody agreed to.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong> and a display name, if you set one.</li>
  <li><strong>Your porch</strong> &mdash; its coordinate, your landmark text, which
  of the five offerings you ticked, an optional short note, and your hours. One
  household has one porch; adding it again edits the one you have.</li>
  <li><strong>Where your device stood</strong> when you created or moved that pin.</li>
  <li><strong>Community listings</strong>, for organisers who bought one.</li>
  <li><strong>Reports</strong>, so moderation works.</li>
</ul>

<h2>What is not stored</h2>

<p>No street address. No password, because there is not one &mdash; signing in is a
code sent to your email. No phone number. No payment details of any kind: the app
is free for households, permanently, and the only thing sold is a community listing
bought by an organiser through a web page rather than inside the app.</p>

<p>Nothing here is sent to a language model, and there is no advertising SDK, no
targeting, no auction and no impression tracking anywhere in this app. A paid
listing is content the organiser wrote, shown to everyone in range, ordered by
start time like everything else.</p>

<h2>Reporting</h2>

<p>Anyone can report a porch or a listing, and the first report hides it
immediately, before anybody has judged whether the report was right. That trade is
deliberate: a wrongly hidden porch means a household hands out less candy, and a
wrongly visible one means strangers at somebody's door.</p>

<p>Reports are private to the person who filed them. Nobody can read anybody
else's, so a report is never itself a public accusation.</p>

<h2>Blocking</h2>

<p>You can block whoever added a porch or a listing, which stops their pins
appearing for you. It is a different thing from reporting and it is worth being
exact about the difference. A report takes a pin off the map for everybody. A
block takes it off <em>your</em> map and nobody else's.</p>

<p>We store one row when you block somebody: your account, their account, and
the time. Only you can read it. The person you blocked is never told, the number
of times anyone has been blocked is never counted or shown, and nothing at all
about their pin changes for other families. You can undo a block at any time
from the account screen, and closing either account deletes the row.</p>

<p>This is not a way to mark a house as one to avoid. There is no such feature
here and there will not be one. Blocking publishes nothing about anybody; it
only subtracts somebody from your own view.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database and sends the sign in codes. That
is the whole list. We do not sell anything to anyone.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile and your porch immediately, and the
pin disappears from everyone's map. If you only want off the map, delete your porch
and keep the account &mdash; you do not have to close it to stop being listed.</p>
""",
)

# ── Potluck ─────────────────────────────────────────────────────────────────
# tables: profiles neighbourhoods invites memberships happenings rsvps items
# loans reports blocks. No model call. ADDRESS VERIFIED + neighbours see you.
APPS["potluck"] = dict(
    # Copy genuinely changed: 22 November 2026, the web version (Potluck
    # docs/privacy-policy.md and docs/WEB_API.md at 4fc24f6, AppGate 43e0371
    # src/potluck/). Before that, 16 November 2026 (recurring gatherings and the
    # October door map, Potluck cd0e916). The two "address" lines in What is
    # stored and Deleting it are corrected to the README's own rule: the app has
    # no address column, so it never stored one.
    updated="22 November 2026",
    name="Potluck",
    summary="What Potluck keeps about you and your address, exactly what your neighbours can see, and the one time it asks where you are.",
    body="""
<p>Potluck is neighbourhood-scale organising and lending, geofenced to a few
blocks. This policy explains what is kept and who sees it.</p>

<h2>Your neighbours see your name and what you offer</h2>

<p>This is the part that matters most, so it is here rather than at the bottom.
Everyone in your neighbourhood sees the display name you chose, anything you offer
to lend, and anything you organise or say you are coming to. That is the app
working as intended.</p>

<p>They do <strong>not</strong> see your email address, and they do not see your
street address. Where you live is used to decide which neighbourhood you belong to
and is not shown to other members.</p>

<h2>Why an address is needed at all</h2>

<p>Membership is address verified, because a neighbourhood tool that anyone could
join from anywhere is not a neighbourhood tool. <strong>We never receive your
address and never store it.</strong> The address lives on the invite, issued by the
neighbourhood association or municipal office that already holds it: they posted
the code to that address, and claiming the code is what proves you receive post
there. Your membership records the date it was verified and nothing else. There is
no address column in this app's database, which is deliberate, because a list of
names, faces and street addresses for a few blocks is exactly the database this
app's users should be most afraid of.</p>

<p>You can choose the display name your neighbours see. If you would rather they
did not see your full legal name, use something else.</p>

<h2>Your door on the October map, and the one time we ask where you are</h2>

<p>For October only, a household can add its own door to a map of doors handing out
treats on Halloween, with what it offers (allergy-safe treats, a bowl on the step, no
steps, no jump scares), the hours, and a description if it wants one. That point,
placed by the household itself, is the only map position anywhere in Potluck.</p>

<ul>
  <li><strong>Only verified neighbours in your neighbourhood can see it</strong>, the
  same people who can see your posts. Somebody you have blocked cannot see it.</li>
  <li><strong>Location is asked for once, when you save your door</strong>, to check
  you are standing within 60 metres of it. That is what stops somebody putting a pin
  on a neighbour's house. Looking at the map never asks. Nothing runs in the
  background and nothing keeps a trail of where you have been.</li>
  <li><strong>We keep the point of your door, not where your phone was.</strong> It is
  deleted two days after your hours end. There is no map in November.</li>
  <li><strong>The map is drawn by the app itself.</strong> No map company (Apple,
  Google or anyone else) is sent the location of any door.</li>
  <li><strong>There is no way to mark a house to avoid.</strong> Only doors that added
  themselves appear.</li>
</ul>

<h2>Reporting and blocking</h2>

<p>Moderation shipped with the first version rather than being added later. If you
report someone, what you wrote is visible to whoever reviews it, not to the person
reported. If you block someone, they are not told. A report about a door on the
October map hides it straight away, whatever the reason, until the neighbourhood's
steward looks.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address, display name and landmark if you set one</strong>,
  and the neighbourhood you belong to. Never your address.</li>
  <li><strong>Things you organise</strong>, who has said they are coming, and what
  people are bringing. For a gathering that repeats, which weeks you said you are
  coming.</li>
  <li><strong>Items you offer to lend</strong>, and the loans made.</li>
  <li><strong>Reports and blocks</strong>, so moderation works.</li>
  <li><strong>In October, your door</strong> on the map, if you add it, as above.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No phone number, no location tracking of any kind, and no payment
details. The one location check, when a household saves its October door, keeps
nothing about where the phone was. Potluck is free to neighbours.</p>

<h2 id="web">On the web version</h2>

<p>The web version at carrierpress.com/potluck/app works without an email address
or any account, and it has no October map, so it never asks where you are.</p>

<ul>
  <li><strong>Joining is by a door card.</strong> Whoever opened your street put a
  card with a code through your door. We keep a scrambled form of each code, so we
  can tell it has been used, and nothing about which house it went to. The street's
  organiser may keep their own note of which house got which card number; that note
  stays in their browser and never reaches us.</li>
  <li><strong>What the street keeps on our server</strong>, which Cloudflare runs for
  us: the street's name, each household's chosen name and landmark if they set one,
  what is posted, who said they are coming to what, the lending shelf and loans, and
  reports and blocks. The same rules as the app: neighbours see a name and a
  landmark, never an address; nobody, the organiser included, sees who reported
  something; only the two sides of a loan see it.</li>
  <li><strong>In your browser</strong>: a cookie that says which place on the street
  is yours and, for whoever paid, a cookie that says their key was checked. Both are
  encrypted. A happening you plan before your street is open stays in your browser
  until you post it.</li>
  <li><strong>Payment</strong> is through Gumroad, by the organiser only. We receive
  a licence key, never card details. To keep the street running for everyone, we
  keep the organiser's key, encrypted, and check it with Gumroad about once a
  day.</li>
  <li><strong>Leaving</strong> from the You tab removes your place, your yeses, your
  blocks and anything of yours not out on loan. Things you posted stay with your name
  on them, as in the app. When the last household leaves, the whole street is
  erased.</li>
  <li><strong>If the organiser removes your household,</strong> it is erased at once:
  your name, your landmark, your recovery code, everything you posted and any loans
  you were part of. Your browser and your recovery code then stop opening the
  street.</li>
  <li><strong>If the organiser's membership ends,</strong> the street stays readable
  and new posts pause. If nobody renews it, the whole street is erased 30 days after
  Potluck sees the membership has ended (Potluck checks at least once a week).</li>
</ul>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the app's database and sends the sign in codes.
On the web, <strong>Cloudflare</strong> runs the street and <strong>Gumroad</strong>
takes the organiser's payment. Nothing is sent to a language model or to any other
company, and we do not sell anything to anyone.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, your membership and
your door on the October map if you added one, immediately. Things you organised that other people came to remain in the
neighbourhood's record, without your name attached, because they were shared
events rather than only yours.</p>
""",
)

# ── Relay ───────────────────────────────────────────────────────────────────
# tables: profiles circles members invites updates medications appointments
# providers. No model call. Health data about a CARE RECIPIENT, shared to a circle.
APPS["relay"] = dict(
    updated="2 October 2026",
    name="Relay",
    summary="What Relay keeps about the person being cared for, and which members of the circle can see it.",
    body="""
<p>Relay replaces the seven sibling group chat with one typed feed about the person
everybody is caring for. This policy explains what is kept and who sees it.</p>

<h2>Most of what is stored is about someone else</h2>

<p>This is the part that matters most, so it is here rather than at the bottom. The
medications, appointments and updates in Relay describe the health of the person
being cared for, and that person is usually not the one who set the circle up.</p>

<p>If they can be asked, ask them. A care circle formed around somebody without
their knowledge is a decision about their autonomy, and it is not one this app can
make or verify for you. If they cannot be asked, the authority you are relying on is
a legal one that exists outside this app.</p>

<h2>Who in the circle sees what</h2>

<p>There are no private notes and no way to hide an update from one particular
sibling. Family members all see the same feed, which is deliberate: the app exists
so that the same facts reach everybody, and a feed with entries hidden from chosen
people would recreate the problem it was built to solve.</p>

<p><strong>There is one exception, and it is the only one.</strong> A helper, meaning
a paid carer or a neighbour rather than family, sees the medical, mood and
day-to-day updates and <strong>never sees financial updates at all</strong>. That is
enforced by the database rather than by hiding a tab, so it holds regardless of
which screen anyone opens. The role travels on the invite code, so it is set by
whoever invites, not chosen by whoever joins.</p>

<p><strong>Write updates on the assumption that every family member will read
them.</strong></p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether the subscription is active.</li>
  <li><strong>The circle</strong>, its members and the invites sent.</li>
  <li><strong>Every update</strong> posted, with who wrote it and when.</li>
  <li><strong>Medications, appointments and providers</strong> recorded for the
  person being cared for.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your
email address. No location tracking, no clinical records from any provider, no
insurance details and no payment card details. Relay holds what the family types,
not anything drawn from a medical system.</p>

<h2>Who can see it</h2>

<p>Members of the circle, and nobody else using the app. Every table checks the
signed in account against circle membership before returning anything. There is no
clinician view and no access for any provider named in it. We do not sell any of it
and we do not send it to advertisers. Nothing is sent to a language model.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database and sends the sign in codes.
<strong>RevenueCat</strong> sits between the app and the app store and tracks
whether your subscription is active, receiving the purchase events and an
identifier for your account. <strong>Apple</strong> handles the payment itself;
card details go to Apple and never to us.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your own membership and profile. Updates you posted
remain in the circle's feed, because a shared care record that developed gaps when
one sibling left would be unreliable for the people still using it. Deleting the
circle itself removes everything in it for everybody.</p>
""",
)

# ── Scope ───────────────────────────────────────────────────────────────────
# tables: profiles projects change_orders. draft-scope + draft-change-order call
# the model. Stores CLIENT name/email + acceptance records.
APPS["scope"] = dict(
    updated="2 October 2026",
    name="Scope",
    summary="What Scope keeps about your projects and your clients, and what a signed acceptance record contains.",
    body="""
<p>Scope takes a quote to a signed statement of work to a change order, for someone
working on their own. This policy explains what is kept.</p>

<h2>Your scope text is sent to Anthropic to be drafted</h2>

<p>This is the part you are least likely to assume, so it is here rather than at the
bottom. When you ask Scope to draft a statement of work or a change order, what you
wrote about the job is sent to a large language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, and the draft comes
back. If your description names the client or describes their business, that goes
with it.</p>

<p>Nothing is sent unless you ask for a draft.</p>

<h2>You are storing your clients' details</h2>

<p>A project holds a client's name and email address, and they did not install this
app or read this page. We treat that as your business record: we never contact your
clients, never market to them, never build any profile of them, and never sell or
share their details.</p>

<p>The one time we do reach a client is when <em>you</em> send them a document to
accept, because you asked us to.</p>

<h2>What an acceptance record contains</h2>

<p>When a client accepts a statement of work or a change order, Scope records that
acceptance so there is evidence the work was agreed. That record is kept with the
project and is the thing you would rely on in a dispute. It is yours, we do not
share it with anybody, and we take no position in any disagreement between you and a
client.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, your business name, default rate and
  currency, and whether your subscription is active.</li>
  <li><strong>Each project</strong>: client name and email, title, the scope itself,
  amounts and deposit, when it was sent and when accepted.</li>
  <li><strong>Each change order</strong>: what was requested, the line items, the
  change in price and days, and its acceptance.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your email
address. No bank connection and no card numbers. Scope records what a deposit was agreed
to be; it does not move the money and has nowhere to put a card.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Anthropic</strong> receives your scope text when you ask for a draft.</li>
  <li><strong>Supabase</strong> hosts the database and sends the sign in codes.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, every project and every change order,
immediately and unrecoverably. Acceptance records are often the only evidence of what
was agreed, so export anything you may need before you delete.</p>
""",
)

# ── Stuck ───────────────────────────────────────────────────────────────────
# tables: profiles learners sessions turns. tutor calls the model.
# A CHILD's work, and the PARENT sees the transcript by design.
APPS["bench"] = dict(
    # Written 22 November 2026 from Bench e82f4f4 (lib/history.ts, lib/gate.ts,
    # lib/phi.ts, gate/bench-desks.mjs) and AppGate 06abd4b (src/ai/bench.js).
    # Web only: there is no phone app, no account and no database.
    updated="22 November 2026",
    name="Agent Desk",
    summary="What Agent Desk sends to write a draft, and the fact that your drafts stay in your browser.",
    body="""
<p>Agent Desk is a set of AI desks for particular trades, used in a browser at
carrierpress.com/bench/app. It has no account, no sign in and no database. This
policy explains what leaves your browser and what does not.</p>

<h2>What you type is sent to Anthropic to write the draft</h2>

<p>When you run a job, the desk and the job you chose and what you typed into its
form go through a small server of ours on Cloudflare to
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, which writes the
draft. Whatever you put in the form goes, including any part of your book you paste.
Our server stores none of it. Anthropic does not use data submitted through its API
to train its models.</p>

<h2>Your drafts stay in your browser</h2>

<p>Each draft, with the form you filled in, is kept in that browser's storage for
carrierpress.com, on that device, up to the last 200. It is not stored on any server
of ours. Another browser or device cannot see it, and clearing the site's data in
your browser erases it, so Your work offers <strong>Download a copy</strong>.
<strong>Restore a copy</strong> reads a downloaded copy in your browser and adds what
is not already there; the file is not sent anywhere. <strong>Erase
everything</strong> removes every draft from that browser.</p>

<h2>Agent Desk sends nothing for you</h2>

<p>Agent Desk drafts. It never sends, posts, files or books anything on your behalf.
<strong>Open in my mail app</strong> and <strong>Ask the operator</strong> open a
message in your own mail program, unsent; nothing goes until you send it yourself.</p>

<h2>Information about other people</h2>

<p>A pitch email or an About the Author page can name people. Put in only what you
would be comfortable sending to us and to Anthropic, because that is where it goes
while the draft is written. A desk for a regulated trade refuses, in your browser and
before anything is sent, text that looks like a health detail, a Medicare number, a
Social Security number or a date of birth.</p>

<h2>Your license key</h2>

<p>Agent Desk opens only with a license key, from your Gumroad receipt or a Carrier Press
Access key. When you paste it on this app's page, it goes to our server on Cloudflare,
which asks Gumroad whether the key is good and stores nothing. If it is, your browser
keeps the key in an encrypted cookie that scripts on the page cannot read, and about
once a day the server asks Gumroad again, so that access ends when a purchase is
refunded or a membership ends. The cookie also counts the runs taken that day on each
desk, so that one key cannot be used without limit. When access ends, your drafts
stay readable and can still be downloaded, but new runs are paused. The server keeps
no list of keys or visitors.</p>

<h2>Payment</h2>

<p>Gumroad handles the payment. Card details go to Gumroad and never to us.</p>
""",
)


APPS["stuck"] = dict(
    # Copy genuinely changed: 2 October 2026; 20 November 2026 (the web version
    # section, from Stuck docs/privacy-policy.md at b59e3c1, and AppGate
    # src/ai/stuck.js).
    updated="24 November 2026",
    name="Stuck",
    summary="What Stuck keeps from a child's homework session, and the fact that a parent can read all of it, on the phone and in a browser.",
    body="""
<p>Stuck helps with homework by asking questions rather than giving answers. It is
built to ask, not tell: the tutor is instructed never to give any step of a child's
own problem, and it can slip, which is why a parent can read every session. This policy
explains what is kept and who reads it.</p>

<h2>A parent can read the whole transcript, and the child should know that</h2>

<p>This is the part that matters most, so it is here rather than at the bottom. Every
session is kept in full and the parent who owns the account can read it. That is
intentional, because a homework helper a parent cannot inspect is not one they can
trust.</p>

<p><strong>Tell the child.</strong> A young person who does not know their work is
being read is being watched rather than helped, and the app is meant to be the second
thing.</p>

<h2>The question is sent to Anthropic</h2>

<p>The tutoring is done by a large language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>. What the child types
is sent so a reply can come back. Whatever they write goes, including anything about
themselves they put in a message.</p>

<h2>This is information about a child</h2>

<p>We ask for as little as the app can work with: a name to tell one learner from
another, and a year or level so questions are pitched right. There is no date of
birth, no photograph, no school, no address and no contact detail for the child.</p>

<p>The child has no account of their own; the account belongs to the parent. We never
contact a child, and nothing about one is used for advertising in any form or sold to
anybody.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>The parent's email address</strong>, and whether the subscription is
  active.</li>
  <li><strong>Each learner</strong>, by the name and level given.</li>
  <li><strong>Each session</strong>, and every turn in it, as text.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to the
parent's email address. No grades, no school records and no payment card details.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Anthropic</strong> receives the text of each turn.</li>
  <li><strong>Supabase</strong> hosts the database and sends the sign in codes.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>Deleting it</h2>

<p>Deleting the account removes the profile, every learner and every session and
turn, immediately and unrecoverably.</p>

<h2>The web version</h2>

<p>Stuck in a browser, at carrierpress.com/stuck/app, has no account and no
database. Everything above about your account, our storage provider, payments
through Apple and deleting an account is about the phone app.</p>

<p><strong>No account, and the child's name stays in your browser.</strong> There is
no sign in and no email address. Each child you add is a first name and a grade
range, kept in that browser's storage for carrierpress.com, on that device. The
name is never sent anywhere, including with a question to the tutor.</p>

<p><strong>Sessions stay in your browser.</strong> What the child was stuck on in
their own words, every message in the conversation from both sides, what unlocked
it, the number of turns, and how many times the child asked for the answer are kept
in that browser's storage, on that device. They are not stored on any server of
ours. Another browser or device cannot see them, and clearing the site's data in
your browser erases them, so Account offers <strong>Download a copy</strong>.
<strong>Restore from a copy</strong> reads a downloaded copy in your browser and adds
what is not already there; it never replaces anything, and the file is not sent
anywhere.</p>

<p><strong>What is sent for each turn.</strong> The child's grade range, the subject
if one was given, the problem in the child's own words and the conversation so far
(up to the last sixty turns) go through a small server of ours on Cloudflare to
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, which writes the
next question. Nothing about your family is sent with it. Our server stores none of
it. Anthropic does not use data submitted through its API to train its models.</p>

<p><strong>Your license key.</strong> The web version opens only with a license key,
from your Gumroad receipt or a Carrier Press Access key. When you paste it on this
app's page, it goes to our server on Cloudflare, which asks Gumroad whether the key
is good and stores nothing. If it is, your browser keeps the key in an encrypted
cookie that scripts on the page cannot read, and about once a day the server asks
Gumroad again, so that access ends when a purchase is refunded or a membership
ends. The cookie also counts the turns taken that day, so that one key cannot be
used without limit. When access ends, everything in your browser stays readable and
can still be downloaded, but new problems are paused. The server keeps no list of
keys or visitors.</p>

<p><strong>Payments</strong> are processed by Gumroad. Stuck never receives or stores
your payment details. carrierpress.com is served through Cloudflare, which handles
your IP address and each request the way any web host does.</p>

<p><strong>To erase it,</strong> open Account, then <strong>Erase Stuck from this
browser</strong>. That deletes every child and every session Stuck kept in that
browser, at once. We cannot recover it, because we never had it. It does not cancel
your Gumroad purchase; manage that from your Gumroad receipt. <strong>Lock Stuck in
this browser</strong> only forgets the key here, and leaves everything else in
place.</p>
""",
)

# ── The Binder ──────────────────────────────────────────────────────────────
# tables: profiles vaults vault_sections. No model call. v1 is vault +
# checklist; staged release deferred to v1.1, so the policy must NOT promise it.
APPS["thebinder"] = dict(
    # Copy genuinely changed: 2 October 2026; 18 November 2026 (the web version
    # section, checked against TheBinder 20c622c); 30 November 2026 (ten
    # sections: the Agreements section, TheBinder 0a9993f).
    updated="30 November 2026",
    name="The Binder",
    summary="What The Binder holds, and an honest account of what it does and does not yet do when you die.",
    body="""
<p>The Binder is the if-something-happens file: the things the people you leave
behind will need to find. This policy explains what is kept.</p>

<h2>What this version does, and what it does not</h2>

<p>Stated plainly because the alternative would be misleading about the most
important thing in the product. <strong>This version is a vault and a checklist that
you keep.</strong> It does not yet release anything to anybody automatically, and
nothing is sent to a named person on your death in this version.</p>

<p>Automatic release to named people is not part of this version. So
<strong>somebody has to know this exists and how to get into it</strong>, or the
file will not be found. Tell at least one person.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether you have paid.</li>
  <li><strong>Your vault</strong>, and the sections in it, with whatever you have
  written into each.</li>
</ul>

<p>What goes in the sections is entirely your choice, and people put serious things
in a file like this. Treat it as one of the most sensitive records you keep, because
it probably is.</p>

<h2>Please do not put passwords in it</h2>

<p>Worth saying directly. The Binder is designed for the things a person needs to
know: where documents are, who to call, what you wanted. It is not a password
manager, is not built to the standard one is built to, and passwords stored here
would sit in ordinary database rows. Use a password manager for those, and use The
Binder to say which one you use.</p>

<h2>What is not stored</h2>

<p>No password for the app itself, because there is not one. Signing in is by a code
sent to your email address. We do not ask for a Social Security number, a will, an
account number or a payment card, and none of those are fields.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. There is no executor view and
no sharing feature in this version. We do not sell any of it, we do not send it to
advertisers, and nothing in it is sent to a language model.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database and sends the sign in codes.
This app has no in-app purchase in this version, so nothing about a payment or a subscription reaches Apple or anyone else.</p>

<h2>The web version</h2>

<p>The Binder in a browser has no account and no database. Everything above about
your email address, sign in codes, our database host and deleting an account is
about the phone app.</p>

<p><strong>Your binder stays in your browser, encrypted.</strong> Before anything
you write is saved, it is encrypted in your browser with a key worked out from your
passphrase. What is kept, in that browser's storage for carrierpress.com on that
device, is only the encrypted binder, the values needed to check a passphrase
against it, which of the ten sections have something saved and when each was last
saved (so the binder screen can show your progress before you unlock it), and the
date you last downloaded the encrypted copy, so the app can remind you when it is
old. Your passphrase and its key are never saved anywhere: they are held in
the page's memory while it is open, and reloading the page, or leaving it hidden
for two minutes, forgets them. Nothing you write is sent to us or to anyone else,
and no part of it reaches a server. Another browser or device cannot see it, and
clearing the site's data in your browser erases it. Browsers also delete what
websites save on their own: Safari does it after about a week of use without
visiting the page. That is why the encrypted copy you download is the real backup,
and why the app offers it when you finish a section. Once your binder is open, the
page asks your browser to keep its storage; the browser may say no.</p>

<p><strong>Nothing is released to anyone.</strong> The web version does not watch
for a death, holds no list of people to send anything to, and sends nothing to
anybody, automatically or otherwise. Tell one person you trust where the Binder is
and where the passphrase is written down.</p>

<p><strong>Copies.</strong> On Account, <strong>Download the encrypted copy</strong>
saves the encrypted binder as a file on your device; it opens only in The Binder,
with your passphrase. <strong>Restore from an encrypted copy</strong> reads such a
file in your browser and adds the sections that are not already there; it never
replaces one. If the binder in this browser has nothing written in it, the copy takes
its place, so a browser that lost your binder can take it back. The file is not sent
anywhere. <strong>Download a printable
copy</strong> saves a plain-text file of what you wrote, which is <em>not</em>
encrypted: anybody who finds that file or its printout can read it.</p>

<p><strong>No recovery.</strong> If you forget your passphrase, the binder cannot be
opened, by you or by us, because we never have it or the key.</p>

<p><strong>Your license key.</strong> The web version opens only with a license key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on this app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and stores nothing. If it is, your browser keeps the key in an encrypted cookie that scripts on the page cannot read, and about once a day the server asks Gumroad again, so that access ends if a purchase is refunded. The key never expires otherwise. The server keeps no list of keys or visitors. <strong>Remove my key from this browser</strong>, on the app's page, or <strong>Forget my Gumroad key in this browser</strong> in the app, deletes it.</p>

<p><strong>Payments</strong> are processed by Gumroad. The Binder never receives or stores your payment details. carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> open Account, then <strong>Erase the binder from
this browser</strong>. Nothing in your binder is held anywhere else to delete.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, the vault and everything written in
it, immediately and unrecoverably. There is no copy anywhere else, which is the point
of it and also the risk.</p>
""",
)

# ── Third Place ─────────────────────────────────────────────────────────────
# tables: profiles gatherings attendances. No model call. Explicitly NOT dating.
APPS["thirdplace"] = dict(
    updated="2 October 2026",
    name="Third Place",
    summary="What Third Place keeps about the gatherings you host or attend, and what other people there can see.",
    body="""
<p>Third Place is for recurring, low-commitment, in-person gatherings: one tap to say
you are coming, and an honest count of who actually turns up. This policy explains
what is kept.</p>

<h2>This is not a dating app, and it is not built like one</h2>

<p>Said plainly because the distinction changes what exists here. There is no
matching, no swiping, no algorithm pairing you with anybody, no private messaging and
no profile for anyone to browse. You see gatherings, and you say whether you are
coming.</p>

<h2>What other people see</h2>

<p>The host of a gathering sees who has said they are coming, by display name. Other
attendees see the same count and names. Nobody sees your email address, and there is
no way for another user to contact you inside the app.</p>

<p>You choose the display name, so if you would rather not show your full name,
use something else.</p>

<h2>The attendance count is honest, including about you</h2>

<p>The app records whether people who said they were coming actually came, because a
regular count that ignores no-shows is not useful to a host. That means your own
attendance history is visible to the host of a gathering you keep saying yes to.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address and display name</strong>, and whether a host
  subscription is active if you host.</li>
  <li><strong>Gatherings</strong>: what, where and when, as the host entered them.</li>
  <li><strong>Attendances</strong>: who said they were coming, and who came.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your email
address. <strong>No location tracking of any kind</strong>: a gathering has a place
because the host typed one, and your phone is never asked where you are. No phone
number, no photographs and no payment card details.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database and sends the sign in codes.
This app has no in-app purchase in this version, so nothing about a payment or a subscription reaches Apple or anyone else.
Nothing is sent to a language model, we do not sell anything, and we do not send
anything to advertisers.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile and your attendances, immediately.</p>

<p><strong>Gatherings you hosted remain, and your host name remains on them.</strong>
The name was recorded on the gathering when you created it, so that a run club does
not lose its organiser's name the day that person leaves, and deleting your account
does not remove it. They were other people's evenings too. <strong>If you would
rather a gathering stopped, turn it off before you delete your account</strong>, so
that nobody arrives to an empty room.</p>
""",
)

# ── Threshold ───────────────────────────────────────────────────────────────
# tables: profiles children child_platforms guides progress change_alerts.
# No model call. Sets up parental controls; CHILD data; NO monitoring.
APPS["threshold"] = dict(
    # Copy genuinely changed: 15 November 2026 (the web version section);
    # 16 November 2026 (the Agreement paragraph, Threshold docs/privacy-policy.md
    # at a92f0df, and erasing takes every agreement too).
    updated="16 November 2026",
    name="Threshold",
    summary="What Threshold keeps to set up parental controls for one child, and why it never sees what that child does.",
    body="""
<p>Threshold walks you through every parental control across a phone, a console, a
tablet and the apps on them, for one child's age, in one sitting. This policy
explains what is kept.</p>

<h2>It does not monitor your child, and it cannot</h2>

<p>This is the most important thing on the page. Threshold tells you which settings
to change and where they are. It has no connection to your child's device, no
connection to any account of theirs, and no access to anything they do.</p>

<p>It does not see their messages, their browsing, their screen time, their location
or their friends. It cannot, because it is never connected to any of it. What you get
is a guide and a record of what you have set up.</p>

<h2>What we hold about the child</h2>

<p>As little as the app can work with: a name to tell one child's setup from
another's if you have more than one, and an age, because the age is what determines
which settings are recommended.</p>

<p>No date of birth, no photograph, no school, no contact detail, no device
identifier and no account name for any platform. The child has no account here, we
never contact them, and nothing about them is sold or used for advertising in any
form.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether you have paid for this child.</li>
  <li><strong>Each child</strong>: the name and age you entered.</li>
  <li><strong>Which platforms</strong> you said they use, and your progress through
  each guide.</li>
  <li><strong>Alerts</strong> for when a platform changes its settings, so a guide you
  completed can be revisited.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your email
address. <strong>No credentials for any platform.</strong> Threshold never asks for
your child's logins or your own, because it changes nothing on your behalf; you make
each change yourself, on the device.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database and sends the sign in codes.
<strong>RevenueCat</strong> sits between the app and the App Store and tracks whether
your purchase is active; it receives the purchase events and an identifier for your
account. <strong>Apple</strong> handles the payment itself, and card details go to
Apple and never to us. Nothing is sent to a language model or to any platform named
in a guide.</p>

<h2>The web version</h2>

<p>Threshold in a browser has no account and no database. Everything above about
accounts, sign in codes and our database is about the phone app.</p>

<p><strong>Your record stays in your browser.</strong> The children you add (a first
name and an age range), the devices and apps you pick for each, what you marked done,
and which change notices you dismissed are kept in that browser's storage for
carrierpress.com, on that device. They are not sent to us and not stored on any
server. The guides are part of the app itself, so reading one sends nothing. Another
browser or device cannot see your record, and clearing the site's data in your browser
erases it, so Account offers <strong>Download a copy of my record</strong>.
<strong>Restore from a copy</strong> reads a downloaded copy in your browser and adds
what is not already there; it never replaces anything, and the file is not sent
anywhere.</p>

<p><strong>The Agreement.</strong> For a child of 13 or over, the Agreement section
keeps the rules you and your teenager suggest and agree to, the check-ins either of
you writes, a history of who did what and when, and a short fingerprint of the code
each of you picked (not the code). Your teenager says they are 13 or over; we do not
ask for or keep a date of birth. All of it stays in the same browser storage as the
rest of your record, is never sent to us, and goes into <strong>Download a copy of my
record</strong> with everything else. Threshold collects nothing from your teenager's
devices: no messages, browsing, location, app list or screen time.</p>

<p><strong>Your license key.</strong> The key checks are the only requests the web version makes, and they carry nothing about your children. The web version opens only with a license key, from your Gumroad receipt or a Carrier Press Access key. When you paste it, on this app's page or on a child's unlock card, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and how many children it pays for, and stores nothing. If it is good, your browser keeps the key in an encrypted cookie that scripts on the page cannot read, and about once a day the server asks Gumroad again, so that access ends when a purchase is refunded. The browser's own record keeps only a short fingerprint of each key (not the key) and how many children it pays for, so a key entered twice counts once. The server keeps no list of keys or visitors. <strong>Remove my key from this browser</strong>, on the app's page, deletes the cookie.</p>

<p><strong>Payments</strong> are processed by Gumroad. Threshold never receives or stores your payment details. carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> open Account, then <strong>Erase this record from
this browser</strong>. Every child, every mark and every agreement go at once; the key fingerprints
stay, so the children you paid for are still paid for if you add them again. Nothing
about your record is held anywhere else to delete. <strong>Lock Threshold in this
browser</strong> forgets your key here and keeps the record for when you enter it
again.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, every child and all progress,
immediately and unrecoverably. The settings you changed on real devices stay changed;
they were never ours to undo.</p>
""",
)

# ── Titrate ─────────────────────────────────────────────────────────────────
# tables: profiles doses symptom_logs weights. No model call. GLP-1. The registry
# risk note: never a dose recommendation.
APPS["titrate"] = dict(
    # Copy genuinely changed: 2 October 2026; 15 November 2026 (the web version section).
    updated="15 November 2026",
    name="Titrate",
    summary="How Titrate handles GLP-1 dose, symptom and weight records, and the line it will not cross.",
    body="""
<p>Titrate handles what a GLP-1 prescription does not: side effects logged against
dose changes, protein targets sized to your weight, and a written record to take to
the next appointment. <strong>It will not tell you whether a symptom is normal.</strong>
That is a judgement for the person who prescribed the medication, and the app is
built to refuse it rather than approximate it. This policy explains what is kept.</p>

<h2>This is health information, and it is treated that way</h2>

<p>Your doses, your symptoms and your weight are information about your body and
about a medication you are taking. There is no useful way to soften that, so the rest
of this page is specific rather than reassuring.</p>

<h2>It never recommends a dose</h2>

<p>Worth stating on the privacy page because it limits what the app is for. Titrate
records the dose your prescriber set and what happened at it. It does not suggest
increasing, decreasing or skipping anything, and nothing in it is medical advice.
Dose decisions belong to you and your prescriber.</p>

<h2>Weight is stored, and that is worth a sentence</h2>

<p>Weight is one of the more sensitive things a person tracks, and people using a
GLP-1 have often had a long relationship with being weighed. It is kept because
change over time is the point of the record. It is never shown to anyone else, never
compared to anybody, and never used to advertise anything to you.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and a subscription status field that is unused in this version.</li>
  <li><strong>Each dose</strong>: what was taken and when.</li>
  <li><strong>Each symptom log</strong>: what you felt, how strongly, and on what day.</li>
  <li><strong>Weights</strong> you record, with their dates.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your email
address. No prescriber's details, no pharmacy, no prescription number, no insurance
information and no payment card details.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. There is no clinician view, no
telehealth integration and no sharing feature. Nothing is sent to a language model, we
do not sell any of it, and no employer or insurer has any route to it.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database and sends the sign in codes.
This app has no in-app purchase in this version, so nothing about a payment
or a subscription reaches Apple or anyone else.</p>

<h2>The web version</h2>

<p>Titrate in a browser has no account and no database. Everything above about
accounts, sign in codes and our database is about the phone app.</p>

<p><strong>Your record stays in your browser.</strong> The doses you record, the
symptoms you log with any notes, your weights and your choice of pounds or kilograms
are kept in that browser's storage for carrierpress.com, on that device. They are not
sent to us and not stored on any server. Another browser or device cannot see them,
and clearing the site's data in your browser erases them, so the You tab offers
<strong>Download a copy of my record</strong>. <strong>Restore from a copy</strong>
reads a downloaded copy in your browser and adds what is not already there; it never
replaces anything, and the file is not sent anywhere.</p>

<p><strong>Your license key.</strong> The key check is the only request the web version makes, and it carries nothing you have logged. The web version opens only with a license key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on this app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and stores nothing. If it is, your browser keeps the key in an encrypted cookie that scripts on the page cannot read, and about once a day the server asks Gumroad again, so that access ends when a purchase is refunded or a subscription ends. The server keeps no list of keys or visitors. <strong>Remove my key from this browser</strong>, on the app's page, deletes it.</p>

<p><strong>Payments</strong> are processed by Gumroad. Titrate never receives or stores your payment details. carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> use the You tab, then <strong>Erase my record from
this browser</strong>. Nothing about your record is held anywhere else to delete.
<strong>Lock Titrate in this browser</strong> forgets your key here and keeps the
record for when you enter it again.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile and every dose, symptom log and weight,
immediately and unrecoverably.</p>
""",
)

# ── Trade Desk ──────────────────────────────────────────────────────────────
# tables: profiles customers jobs line_items invoices stripe_events.
# No model call. Stores CUSTOMER data + Stripe.
APPS["tradedesk"] = dict(
    # Copy genuinely changed: 16 November 2026 (scope and change orders, from
    # Scope, and Anthropic for drafting them: TradeDesk docs/privacy-policy.md
    # at f4d5f87); 19 November 2026 (the web version section, from TradeDesk
    # docs/privacy-policy.md at 2bfb99c, and AppGate src/ai/tradedesk.js); 23
    # November 2026 (decisions and the weekly update, TradeDesk be7d0a4).
    updated="23 November 2026",
    name="Trade Desk",
    summary="What Trade Desk keeps about your jobs and your customers, who handles the money, and what is sent to draft a scope or a change order or to answer a code question.",
    body="""
<p>Trade Desk is field service for one person with a van: under a minute of admin per
job, usable with gloves on. This policy explains what is kept.</p>

<h2>You are storing your customers' details</h2>

<p>A job is at somebody's property. Trade Desk holds your customers' names, their
contact details and their addresses, and they did not install this app or read this
page.</p>

<p>We treat that as your business record. We never contact your customers, never
market to them, never build any profile of them, and never sell or share their
details with anybody. The only time we reach a customer is when you send them an
invoice, because you asked us to.</p>

<h2>Money is handled by Stripe, not by us</h2>

<p>When a customer pays an invoice, that payment goes through
<a href="https://stripe.com/privacy">Stripe</a>. Card numbers never reach our
servers and we never store them. We keep a record that an invoice was paid and when,
which is what a ledger needs.</p>

<h2>It works offline, and syncs when it can</h2>

<p>Trade Desk is built to work in a basement with no signal, so jobs are recorded on
your device first and sent to our servers when a connection returns. Between those
two moments the record exists only on your phone.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and whether your subscription is active.</li>
  <li><strong>Your customers</strong>: names, contact details and addresses you enter.</li>
  <li><strong>Each job</strong>, its line items, and what was done.</li>
  <li><strong>The scope of a job and its change orders</strong>, if you use them:
  your notes, the drafted document, and the name a customer typed to sign one.</li>
  <li><strong>Invoices</strong>, and whether they were paid.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your email
address. No card numbers, no bank credentials, and no location tracking: a job has an
address because you typed one, and your phone is never asked where you are.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Stripe</strong> processes payments and holds the card details.</li>
  <li><strong>Supabase</strong> hosts the database and sends the sign in codes.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
  <li><strong><a href="https://www.anthropic.com/legal/privacy">Anthropic</a></strong>
  drafts a scope or a change order, and only when you tap Draft. It receives that
  job's title, your customer's name if you entered one, the quoted lines, and the
  notes or request you typed. It does not receive your customer's address, phone or
  email, and what it is sent is not used to train anything.</li>
</ul>

<p>In the phone app, nothing else is sent to a language model.</p>

<h2>The web version</h2>

<p>Trade Desk in a browser, at carrierpress.com/tradedesk/app/, has no account and no
database of ours. Everything above about accounts, syncing, our database host, Stripe,
Apple and RevenueCat is about the phone app.</p>

<p><strong>Everything stays in your browser.</strong> Your customers, jobs, line
items, invoices, scopes, change orders and the names typed to sign them, the decisions
and promises you log on a job and when each was logged, struck or kept, the payments
you mark as received, your business name, default tax rate, payment instructions and
invoice count, and your last 20 code questions with their answers are kept in that
browser's storage for carrierpress.com, on that device. They are not sent to us and
not stored on any server, and nothing is queued to send. Another browser or device
cannot see them, so Account offers <strong>Download a copy</strong>, one file of
everything, and <strong>Restore from a copy</strong>, which reads that file in your
browser and, after asking, replaces what is there with it. The file goes wherever you
save it; we never see it.</p>

<p><strong>Drafting and code answers.</strong> When you tap Draft on a scope or a
change order, the job's title, your customer's name if you entered one, the quoted
lines, and the notes or request you typed are sent, through a small server of ours on
Cloudflare, to <a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, and the
draft comes back to your browser. When you ask a code question, the question, the NEC
edition and the state you chose go the same way. Your customer's address, phone and
email are never sent. Neither we nor that server keep any of it, and what is sent is
not used to train anything.</p>

<p><strong>The weekly update.</strong> The update to your customer is written in your
browser from the decisions you logged. It is sent only by you, from your own email or
phone, and nothing about it reaches us.</p>

<p><strong>No card link.</strong> The web version does not use Stripe. The payment
instructions you write in Account print on the invoice, and your customer pays you
directly.</p>

<p><strong>Your license key.</strong> The web version opens only with a license key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on this app's page, it goes to that same server, which asks Gumroad whether the key is good and stores nothing. If it is, your browser keeps the key in an encrypted cookie that scripts on the page cannot read, and about once a day the server asks Gumroad again, so that access ends when a purchase is refunded or a membership ends. The cookie also counts the drafts and code answers asked for that day, so that one key cannot be used without limit. The server keeps no list of keys or visitors. <strong>Remove my key from this browser</strong>, in Account, deletes it.</p>

<p><strong>Payments</strong> for the web version are processed by Gumroad. Trade Desk never receives or stores your payment details. carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> clear this site's data in your browser's settings.
That erases everything Trade Desk kept there, and nobody can bring it back, because
we never had a copy. Download a copy first if you need your invoices for your
records.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, every customer, job, scope, change
order and invoice, immediately and unrecoverably. You may need invoices for your own tax records, and
this app has no export, so keep whatever you need before you delete: an individual
invoice can be shared from the job it belongs to. Stripe keeps its own record of
payments, under its terms rather than ours.</p>
""",
)

# ── Vet Pocket ──────────────────────────────────────────────────────────────
# tables: profiles pets weights treatments triages. triage calls the model.
# Animal health. The ER-or-wait call is the risk surface.
APPS["vetpocket"] = dict(
    # Copy genuinely changed: 2 October 2026; 17 November 2026 (the web version
    # section, from VetPocket docs/privacy-policy.md at ad3bf4a).
    # 28 November 2026: web first (author decisions 2026-11-28): the browser version
    # leads, the account sections are named as the iPhone app's.
    updated="28 November 2026",
    name="Vet Pocket",
    summary="What Vet Pocket keeps about your pet, what happens when you ask whether to go to the emergency vet, and the limits of that answer.",
    body="""
<p>Vet Pocket keeps your pet's records and helps you judge whether something is an
emergency visit or can wait until morning, with a cost range on each path. It is on
sale now in a browser, at carrierpress.com; the iPhone app is not out yet. This
policy explains what is kept in each, starting with the browser.</p>

<h2>What you describe is sent to Anthropic</h2>

<p>This is the part you are least likely to assume, so it is here rather than at the
bottom. When you ask whether to go now or wait, what you typed about your pet's
symptoms is sent to a large language model run by
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a>, and the assessment
comes back.</p>

<p>Nothing is sent unless you ask for one. Recording a weight or a treatment sends
nothing: in a browser it stays in that browser, and in the iPhone app it stays on our
database.</p>

<h2>It is not a veterinarian, and it never is</h2>

<p>On the privacy page because it bounds what the app is. Vet Pocket helps you decide
whether to make a call. It does not diagnose, does not prescribe, and is not a
substitute for a vet. If you think your animal is in danger, go, and do not wait for
an app to agree with you.</p>

<h2>Vet Pocket in your browser</h2>

<p>Vet Pocket in a browser has no account and no database. Everything under The
iPhone app, below, about accounts, our database host, notifications on the phone,
Apple and RevenueCat is about the phone app.</p>

<p><strong>Your pets' records stay in your browser.</strong> Your pets, their
weights, treatments and due dates, every triage, and the area you type in are kept
in that browser's storage for carrierpress.com, on that device. They are not sent
to us and not stored on any server. Another browser or device cannot see them, and
clearing the site's data in your browser erases them, so Account offers
<strong>Download a copy</strong>. <strong>Restore from a copy</strong> reads a
downloaded copy in your browser and adds what is not already there; it never
replaces anything, and the file is not sent anywhere.</p>

<p><strong>A triage.</strong> When you ask, the animal's species, breed, age, sex and
neutered status if recorded, its recorded conditions and medication, its last three
weights, what you typed, how long, and the area you typed are sent, through a small
server of ours on Cloudflare, to
<a href="https://www.anthropic.com/legal/privacy">Anthropic</a> to be read, and the
answer comes back to your browser. Neither we nor that server keep any of it.</p>

<p><strong>Reminders.</strong> The web version sends no reminders. When you choose
<strong>Add every due date to my calendar</strong>, your browser makes a calendar
file with each pet's name, the treatment and its due date, and saves it to your
device for you to open in your own calendar. It is not sent to us.</p>

<p><strong>Your license key.</strong> The web version opens only with a license key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on this app's page, it goes to that same server, which asks Gumroad whether the key is good and stores nothing. If it is, your browser keeps the key in an encrypted cookie that scripts on the page cannot read, and about once a day the server asks Gumroad again, so that access ends when a purchase is refunded or a membership ends. The cookie also counts the questions asked that day, so that one key cannot be used without limit. The server keeps no list of keys or visitors. <strong>Remove my key from this browser</strong>, on the app's page, deletes it.</p>

<p><strong>Payments</strong> are processed by Gumroad. Vet Pocket never receives or stores your payment details. carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> open Account, then <strong>Erase everything from
this browser</strong>. Nothing about your pets is held anywhere else to delete.
<strong>Lock Vet Pocket in this browser</strong> forgets your key here and keeps
everything for when you enter it again.</p>

<h2>The iPhone app</h2>

<p>The iPhone app is not out yet. When it is, it has an account, and it stores:</p>

<ul>
  <li><strong>Your email address</strong>, and whether your subscription is active.</li>
  <li><strong>Each pet</strong>: the details you entered about them.</li>
  <li><strong>Weights and treatments</strong>, with their dates.</li>
  <li><strong>Each triage</strong>: what you described and what came back.</li>
</ul>

<h2>What the iPhone app does not store</h2>

<p>No password, because there is not one. Signing in is by a code sent to your email
address. No veterinary practice records, no pet insurance details, no microchip
number and no payment card details.</p>

<h2>Who can see it in the iPhone app</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. There is no vet view, and no
practice or insurer has any route to it. We do not sell any of it and we do not send
it to advertisers.</p>

<h2>Who else is involved in the iPhone app</h2>

<ul>
  <li><strong>Anthropic</strong> receives what you describe when you ask for a triage.</li>
  <li><strong>Supabase</strong> hosts the database and sends the sign in codes.</li>
  <li><strong>RevenueCat</strong> sits between the app and the app store and
  tracks whether your subscription is active. It receives the purchase events and
  an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>Deleting your iPhone app account</h2>

<p>Deleting your account removes your profile and every pet, weight, treatment and
triage, immediately and unrecoverably.</p>
""",
)

# ── Waitlist ────────────────────────────────────────────────────────────────
# tables: profiles checkins module_progress instrument_items. No model call.
# MENTAL HEALTH, for people waiting for a first appointment. Highest duty of care
# on the page: it must say what happens in a crisis, because nothing does.
APPS["waitlist"] = dict(
    updated="2 October 2026",
    name="Waitlist",
    summary="How Waitlist handles what you record about your mental health while you wait for a first appointment, and what it does not do in a crisis.",
    body="""
<p>Waitlist is structured self-guided CBT and a fortnightly check, for the months
between a referral and a first appointment. This policy explains what is kept.</p>

<h2>Nobody is watching this, including in a crisis</h2>

<p>This is the most important thing on the page and it comes first. Waitlist is not
monitored by a clinician or by anybody else. <strong>No one reads your check-ins. No
alert is raised if your scores get worse, and nothing you write here reaches a crisis
service.</strong></p>

<p>That is a deliberate design: the app exists for a period when nobody is looking
after you, and pretending otherwise would be worse than saying so. But it means that
if you are in crisis, this app is not the thing to use. Contact your local emergency
number or a crisis line. It is not able to help, and it will not know.</p>

<h2>This is mental health information, and it is treated that way</h2>

<p>What you record here is about your mental health at a difficult time. There is no
useful way to soften that, so the rest of this page is specific rather than
reassuring.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, and a subscription status field that is unused in this version.</li>
  <li><strong>Each check-in</strong>: your answers to the questions asked, and the
  date.</li>
  <li><strong>Your progress</strong> through the CBT modules, and anything you wrote
  inside an exercise.</li>
</ul>

<h2>What is not stored</h2>

<p>No password, because there is not one. Signing in is by a code sent to your email
address. No name, no date of birth, no address, no phone number, no GP or clinic, no
referral details, no diagnosis and no payment card details. The app has nowhere to put
any of them, and that is on purpose.</p>

<h2>Who can see it</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before returning anything. There is no clinician view, no
service can request access, and there is no sharing feature of any kind.</p>

<p>Nothing you write is sent to a language model. <strong>We do not sell any of it, we
do not send it to advertisers, and no employer or insurer has any route to it.</strong>
If you take a summary to your first appointment, you take it; we send nothing to
anybody.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database and sends the sign in codes.
This app has no in-app purchase in this version, so nothing about a payment
or a subscription reaches Apple or anyone else.</p>

<h2>Deleting it</h2>

<p>Deleting your account removes your profile, every check-in and all module progress,
immediately and unrecoverably. If you want to show a clinician how the months went,
save it before you delete rather than after.</p>
""",
)


# ── Added 2026-09-12 ────────────────────────────────────────────────────────
# Both read out of the app's own migrations and functions on 2026-09-12, to the
# same standard as the 2026-09-06 batch. Two things are deliberately NOT
# claimed, because they are not true:
#   * Homeroom stores a reminder preference but NO function sends mail. The copy
#     says the setting is kept, not that email is sent.
#   * Signal Check has subscription COLUMNS but no billing code at all, so its
#     copy does not mention payment.
# Both pages exist because the apps link a privacy URL that was returning 404.

APPS["homeroom"] = dict(
    name="Homeroom",
    # Copy genuinely changed: 2 October 2026; 19 November 2026 (the web version
    # section, from Homeroom docs/privacy-policy.md at 10589c1).
    updated="19 November 2026",
    summary="What Homeroom keeps about your children, where their schoolwork is stored, and who can reach it, on the phone and in a browser.",
    body="""
<p>Homeroom is a homeschool record for one family. Almost everything in it is
about a child, so this policy leads with that rather than working up to it.</p>

<h2>This is a record about named children</h2>

<p>You enter your children yourself. For each one Homeroom keeps the name you
typed, a date of birth, a grade label, and whether they are currently active.
Against each child it keeps attendance dates and hours, any note you added,
the work you logged with its subject, title and description, and a reading log.</p>

<p>None of it is shared with anyone. There is no other parent, no teacher, no
classroom and no directory in this app. It is a filing cabinet, not a network.</p>

<h2>Uploaded documents are private, on purpose</h2>

<p>Work samples, filed affidavits and evaluator letters go into a private
storage area, not a public one. That distinction is the point: in several states
those documents carry a home address and a parent's signature, and a public
bucket would make them readable by anyone who ever saw the link. Only your
signed in account can read yours.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>Your email address</strong>, your timezone, your state, and the
  school year you are recording.</li>
  <li><strong>Each child</strong>, with the name, date of birth and grade you
  entered.</li>
  <li><strong>Attendance, work and reading</strong> logged against a child.</li>
  <li><strong>Files you upload</strong>, in private storage.</li>
  <li><strong>A reminder preference</strong>, meaning whether you want one and at
  what hour. Homeroom stores that setting today and does not currently send
  reminder email. If that changes, this page changes with it.</li>
  <li><strong>Whether your subscription is active</strong>, and when the period
  ends.</li>
</ul>

<h2>What is not stored, and where nothing goes</h2>

<p>No address, no phone number, no payment details. Purchases happen through the
App Store and card details never reach this app. Nothing you write is sent to an
AI model: Homeroom does not use one.</p>

<h2>Who can see your records</h2>

<p>You, and nobody else using the app. Every table checks the signed in account
against the owner of the row before it returns anything, so another family
cannot reach your children's records even if they go looking.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong>Supabase</strong> hosts the database that holds your children's
  records and the documents you upload, and sends the sign in codes.</li>
  <li><strong>RevenueCat</strong> sits between the app and the App Store and
  tracks whether your subscription is active. It receives the purchase events
  and an identifier for your account.</li>
  <li><strong>Apple</strong> handles the payment itself. Card details go to Apple
  and never to us.</li>
</ul>

<h2>Deleting it</h2>

<p>Account, then delete. It removes the account itself, and your children,
attendance, work, reading log and uploaded files go with it. It cannot be
undone and we cannot recover it for you. Deleting the account does not cancel
an App Store subscription, which is billed by Apple: cancel that in your device
Settings.</p>

<h2>The web version</h2>

<p>Homeroom in a browser, at carrierpress.com/homeroom/app, has no account and no
database. Everything above about your account, Supabase, RevenueCat, Apple,
uploaded documents and deleting an account is about the phone app.</p>

<p><strong>Your records stay in your browser.</strong> Your state and school year,
your students, their attendance, the work samples with any photo or PDF you add,
the reading log, the courses and the requirements you tick are kept in that
browser's storage for carrierpress.com, on that device. Photos are made smaller in
your browser before they are kept; PDFs are kept as they are, up to 10 MB. None of
it is sent to us or stored on any server. Another browser or device cannot see it,
and clearing the site's data in your browser erases it, so Account offers
<strong>Download a copy</strong> (everything, photos and PDFs included, as one file
saved to your device). <strong>Restore from a copy</strong> reads a downloaded copy
in your browser and adds what is not already there; it never replaces anything,
and the file is not sent anywhere.</p>

<p><strong>No AI, and nothing sent anywhere.</strong> Homeroom on the web makes no
AI calls of any kind: the state rules are part of the app. It sends no records
anywhere. The transcript, the calendar file (Add to my calendar, on The year) and
your copy are made in your browser and saved to your device; once you send a
transcript to someone or open the calendar file in your calendar, their terms
apply to it.</p>

<p><strong>Your license key.</strong> The web version opens only with a license
key, from your Gumroad receipt or a Carrier Press Access key. When you paste it on
this app's page, it goes to a small server of ours on Cloudflare, which asks
Gumroad whether the key is good and stores nothing. If it is, your browser keeps
the key in an encrypted cookie that scripts on the page cannot read, and about
once a day the server asks Gumroad again, so that access ends when a purchase is
refunded, a membership ends or a school-year pass runs out. When that happens, what
you recorded stays in your browser and can still be read and downloaded, but new
entries are paused. The server keeps no list of keys or visitors.</p>

<p><strong>Payments</strong> are processed by Gumroad. Homeroom never receives or
stores your payment details. carrierpress.com is served through Cloudflare, which
handles your IP address and each request the way any web host does.</p>

<p><strong>To delete it,</strong> open Account, then <strong>Erase Homeroom from
this browser</strong>. Nothing about your children is held anywhere else to delete.
Your state may expect you to keep these records, so download a copy first.
<strong>Lock Homeroom in this browser</strong> forgets your key here and keeps
everything for when you enter it again.</p>
""",
)

APPS["signalcheck"] = dict(
    name="Signal Check",
    updated="2 October 2026",
    summary="What Signal Check keeps for a parent and a teenager, why the teenager has their own account, and what each of them can see.",
    body="""
<p>Signal Check is an agreement between one parent and one teenager. Both of
them are users of it, and this policy is written to be read by either.</p>

<h2>The teenager has their own account</h2>

<p>Not a profile underneath the parent's. That is deliberate and it is the
reason the rest of this page reads the way it does: a separate account is what
makes "you can see exactly what they see" true rather than a promise, and it is
also what lets a teenager leave.</p>

<h2>You can each see everything in your own pair</h2>

<p>This is the part that matters most, so it is here rather than at the bottom.
Within a pair, both people see the same things: every term that has been
proposed, its current state, and every check in either of you has written. There
is no private side. Neither of you has a view the other cannot open.</p>

<p>Outside the pair, nothing is visible to anyone. There is no feed, no other
families, no search.</p>

<h2>Nobody can agree on your behalf</h2>

<p>A term becomes binding only when each person accepts it as themselves. That
rule is enforced by the database rather than by the app, which matters: a rule
that lives only in the phone is a suggestion, and an earlier version let a
parent record the teenager's agreement without the teenager ever seeing it. It
is now refused at the point of writing. You may agree on your own behalf and on
nobody else's.</p>

<h2>Age, and why no birthday is kept</h2>

<p>Signal Check is for 13 and over. We ask rather than verify, and we do not
store a date of birth, because keeping one would mean collecting the thing the
question is there to avoid.</p>

<h2>What is stored</h2>

<ul>
  <li><strong>An email address and a display name</strong> for each of you.</li>
  <li><strong>The pair</strong>, who is in it, which of you is the parent and
  which the teenager, and when it was ended if it has been.</li>
  <li><strong>Invite codes</strong>, and when they were used.</li>
  <li><strong>Terms</strong>: the text, who proposed it, who has accepted it, and
  any date it is set to loosen on.</li>
  <li><strong>Check ins</strong>: what was written and who wrote it.</li>
</ul>

<h2>What is not stored, and where nothing goes</h2>

<p>No date of birth, no address, no phone number, no location, no payment
details. Signal Check does not take payment. Nothing either of you writes is
sent to an AI model: Signal Check does not use one. There is no advertising and
no tracking.</p>

<h2>Who else is involved</h2>

<p><strong>Supabase</strong> hosts the database described above, the one that
enforces the pairing rule rather than leaving it to the app, and it sends the sign
in codes. Signal Check takes no payment, so no payment processor is involved at
all.</p>

<h2>Deleting it</h2>

<p>Either of you can delete your own account from inside the app, and doing so
ends your side of the pair. It cannot be undone and we cannot recover it for
you.</p>
""",
)


# ── Added 2026-09-12, second pass ───────────────────────────────────────────
# These two are unlike every other entry here: neither has a Supabase project,
# an account, or a server. Read out of the code on 2026-09-12.
#   * HomeRule makes exactly ONE outbound call, to the US Census geocoder, and
#     it is named. The first audit grep missed it, because the call reads
#     `(fetchImpl ?? fetch)(url)` and the literal string "fetch(" never appears.
# Quiet was ALMOST added here by mistake and is deliberately absent. It already
# has a page, generated from the APPS["quiet"] entry in make_privacy.py, and that
# copy is accurate: verified 2026-09-12 that the app has no network code, no
# host, no analytics. A duplicate entry here would have silently overridden it on
# the next --force, because privacy_content is merged OVER make_privacy's dict.
# The earlier sweep that reported Quiet as having "no privacy URL" was measuring
# the APP, which does not reference one. That is not the same as the page being
# missing.

APPS["whoserves"] = dict(
    name="Who Serves",
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    summary="Who Serves has no account and no server. Your address goes to one named place, and nothing about you goes anywhere else.",
    body="""
<p>Who Serves tells you which governments have authority over an address and who
currently holds office in them. There is no account and no sign in, and the only server of ours is the key check for the web version, described below. Almost everything here is about the one exception.</p>

<h2>Your address goes to one place, and it is named</h2>

<p>To work out which districts contain an address, the address you type is sent
to the United States Census Bureau geocoder at
<code>geocoding.geo.census.gov</code>. That is a public federal service and it is
the only place your address is ever sent. It is how the lookup works and there is
no version of the feature without it. Where a state has redrawn its
legislative districts, as Mississippi has, the app asks that same service a second
time so it can read the right map; the address goes to nowhere else.</p>

<p>We do not control that service and we do not receive a copy of what you sent
it. What the Census Bureau logs is governed by the Census Bureau, not by us.</p>

<h2>The lookup itself keeps nothing</h2>

<p>Searching for an address does not save it. Nothing is written as a side
effect of looking something up, and there is nowhere for it to be written to,
because there is no account and no database of ours anywhere.</p>

<h2>Saving an address is your decision, and it stays with you</h2>

<p>Who Serves lets you keep a small number of addresses so you do not have to
retype them. That is a separate, deliberate act, and what it writes stays on your
own device. There is no account to attach it to, and it is not sent anywhere.</p>

<p>So the promise is precise rather than sweeping: we never keep your address.
You can, and only you. On the phone they are kept in the app's own storage until
you delete them or the app. On the web they live in your browser's own storage
for this site and disappear when you clear site data.</p>

<h2>What else the app keeps on your device</h2>

<p>A few small records, none of which holds an address or anything you looked
up, except as stated next: whether your subscription is active and until when,
so the app does not have to ask Apple every time it opens; the latest copies of
the two public officeholder lists described below, with the time each was
fetched; and the rating note described further down.</p>

<p>The exception is for subscribers who have saved an address. For each saved
address the app keeps, beside it on the same device, a note of the names on the
public officeholder lists for each seat when you last looked that address up.
The next time you look it up, the app compares the new result with that note and
shows what reads differently. The note holds public names and the saved address
you chose to keep, nothing else. It is removed when you forget the address,
delete all your saved addresses, or delete the app. The comparison happens only
while the app is open; nothing runs in the background and nothing is sent
anywhere.</p>

<h2>Who holds office, and how the list stays current</h2>

<p>The officeholder records, the districts and the sources they came from ship
inside the app itself. Because officeholders change between app updates, the app
also downloads newer copies of its officeholder lists when they exist, from
<code>carrierpress.com/whoserves/data/officeholders.json</code> and
<code>carrierpress.com/whoserves/data/statewide.json</code>. Those are plain
downloads of public files. They send no address, no identifier and nothing you
have looked up, and they are the same files for everyone.</p>

<p>Official portraits are shown as published by the government sites they come
from, so your device fetches each picture from that site, the way any web page
loads an image. We have no way of knowing which officials you looked at, because
nothing reports back to us.</p>

<h2>On the web version</h2>

<p>At carrierpress.com/whoserves/app/ the subscription is sold by
<a href="https://gumroad.com/privacy">Gumroad</a>, which handles that payment.
When you paste the license key from your Gumroad receipt, the page sends
<strong>that key, and only that key</strong>, to Gumroad to check it. No address
and nothing you looked up goes with it. Because a subscription can end, the page
keeps the key in your browser's own storage for this site and checks it with
Gumroad again about once a day; clearing site data removes it.</p>

<h2>What there is none of</h2>

<p>No account. No password. The app itself has no analytics, no crash reporting, no advertising, no
tracking and no third party SDK of any kind. No payment details: on iPhone subscriptions
are bought through Apple, and we never see your card, your Apple ID or anything
about you beyond whether the subscription is active on this device. On the web,
Gumroad takes the payment and we receive only what Gumroad tells any seller
about a sale. Your device's location is never requested,
and an address is only ever one you typed.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<h2>The key check on the web</h2>

<p>The web version opens only with a license key. When you paste your key on this app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and stores nothing. Nothing else of yours goes with it.</p>

<p>If the key is good, your browser keeps it in an encrypted cookie that scripts on the page cannot read, with the times Gumroad last answered. The cookie goes to the same server whenever you open the app, and about once a day the server asks Gumroad about the key again, so that access ends when a subscription does. The server keeps no list of keys or visitors. The app may also keep the key in your browser's own storage, as this page describes. <strong>Remove my key from this browser</strong>, on the app's page, deletes both.</p>

<p>carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<h2>Deleting it</h2>

<p>To remove saved addresses, tap <strong>Delete saved addresses from this
device</strong> at the bottom of the app's main screen; it needs no
subscription. Deleting the app, or clearing its data, removes everything above.
There is nothing held on our side to ask us to delete, and nothing for us to
recover if you change your mind.</p>
""",
)


# ── Cast ─────────────────────────────────────────────────────────────────────
# Rewritten 2026-10-05 from ~/Projects/Cast/player for the subscription and
# per-book model (author 2026-10-04). Facts, each read from the code:
#   storage (lib/storage.ts header, lib/store-core.ts, lib/neural/prefs.ts):
#     "progress:<stem>", "settings.speed", "voice.engine", "voice.narrator",
#     "books.owned", "yourbooks.until", "yourbooks.plan", the retired
#     "unlocked", "feedback.review" (lib/feedback.ts)
#   added books (lib/library.ts): the picked EPUB is read and compiled, the
#     script kept as Documents/books/<id>.json, the copied file deleted
#   network, exactly two calls besides the App Store:
#     lib/neural/kokoro.ts downloads the Kokoro model once from the
#     sherpa-onnx GitHub release; expo-updates (app.config.js `updates`)
#     asks u.expo.dev at launch for a newer JS bundle
#   no music: the bed is silence since Cast 44ffc19 (2026-10-04)
# Web version added 2026-10-15 (carrierpress.com/cast/app/), read from the code:
#   lib/script-source.web.ts fetches scripts/<stem>.opening.json, and
#     <stem>.full.bin once unlocked, from this site; nothing else is fetched
#   lib/voices.ts casts only voices the browser marks localService (on device)
#   lib/webLicense.web.ts sends only the license key to Gumroad's verify
#     endpoint and keeps "web.unlocked" in the browser; the key is not kept
#   no natural voices on the web until Cast 883d6a3 (2026-11-20); added books
#     sit in IndexedDB (lib/library-fs.web.ts); progress and settings in localStorage
# Re-read from the code 2026-11-21 (Cast 883d6a3, web/voices/worker.js,
#   lib/neural/kokoro.web.ts): natural voices on the web, on the listener's
#   choice; Kokoro q8 model (~90 MB) and the 28 voice .bin files from
#   huggingface.co, kept in Cache Storage ("transformers-cache",
#   "kokoro-voices"); onnxruntime-web wasm from cdn.jsdelivr.net when the
#   engine loads; localStorage "voice.web.ready"; clips are blob URLs,
#   revoked as played; book text stays in the browser
# Re-read from the code 2026-11-04 (web sale open, 84 books): the browser's
#   localStorage holds progress:<stem>, settings.speed, music.bookends,
#   web.books, web.member (key + last good check), web.member.lapsed;
#   a key is checked against the shelf product, then the membership product
APPS["cast"] = dict(
    name="Cast",
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    summary="What Cast keeps about you, which is where you are in each book, your listening settings, the books you add and what you have bought, all on your phone, or in your browser on the web version.",
    body="""
<p>Cast performs books with a narrator and separate voices for the characters.
It plays the Carrier Press books on its shelf, and EPUB files of your own that
you add. Books play with no signal, and nothing about what you listen to leaves
your phone.</p>

<p>Using Cast in a browser? <a href="#web">Go to the web version</a>, which has
its own section below. The sections before it describe the iPhone app.</p>

<h2>There is no account</h2>

<p><strong>You do not sign in, because there is nothing to sign in to.</strong>
This app has no database of ours, no cloud sync and no backend.</p>

<h2>The voices are made on your phone</h2>

<p>Cast reads with natural voices generated on your iPhone by an open source
speech model (Kokoro), or with the iPhone's own voices if you choose them.
<strong>The text of a book is never sent anywhere to be read aloud.</strong>
No speech service, no language model online and no server of ours is involved,
so nobody learns which book you are listening to or how far you got.</p>

<h2>Books you add</h2>

<p>When you add an EPUB, Cast reads it on your phone, works out who speaks each
line, and keeps that prepared script in the app's own storage so the book plays
again later. The copy of the file it was handed is deleted once it has been
read. <strong>A book you add is never uploaded</strong>, and we never see its
title or its text. Tapping Remove deletes it and your place in it.</p>

<h2>What is stored, on your device</h2>

<ul>
  <li><strong>Where you are in each book</strong>, as a line number and the time
  you were last there, so a book opens where you left it.</li>
  <li><strong>Your listening settings</strong>: the reading speed, natural or
  iPhone voices, the narrator you picked, and whether music plays at the start
  and end of a book.</li>
  <li><strong>The natural voice model</strong>, once you download it, so the
  voices work offline.</li>
  <li><strong>The books you added</strong>, as described above.</li>
  <li><strong>Natural voice lines already made</strong> for the book you are
  listening to, and a short list of the next lines to make, so the voices keep
  going with the screen locked. They are replaced as you listen and removed
  with the book.</li>
  <li><strong>What you have bought</strong>: which books, and whether your
  subscription is active and until when, so the app does not have to ask the
  App Store every time it opens.</li>
  <li><strong>When the app last asked for a rating</strong>, described
  below.</li>
</ul>

<p>That is the whole list. No name, no email address, no location and no
listening history beyond that one line number and time per book is asked for or
kept. <strong>None of it is ever uploaded</strong>, because there is nowhere to
upload it to.</p>

<h2>What Cast connects to</h2>

<ul>
  <li><strong>The App Store</strong>, to show prices, to buy a book or the
  subscription, to restore purchases, and at launch to pick up a purchase or
  renewal it has not seen yet. Apple handles the payment and tells the app only
  that the purchase exists. We never see your card or your Apple Account.</li>
  <li><strong>GitHub, once</strong>, to download the natural voice model the
  first time you use it. It is an ordinary file download: nothing about you or
  your books is sent, and after that the voices work offline.</li>
  <li><strong>Expo's update service</strong>, at launch, to ask whether a
  newer version of the app's code is ready, which is how fixes reach you
  between App Store releases. The request carries the app's version, the
  update it is running and a random number made for this install, which says
  nothing about who you are or what you listen to.</li>
</ul>

<p>Like any download, these services see your phone's internet address when
it connects. The app itself has no analytics, no crash reporting, no advertising and no
tracking software of any kind.</p>

<h2>The subscription</h2>

<p>Cast: Your own books lets the books you add play in full, monthly or
yearly, and may begin with a free trial. It renews automatically through your
Apple Account until you cancel it in your iPhone's Settings, under your Apple
Account and Subscriptions. Books on the Cast shelf are bought one at a time,
each a one-time purchase of a license to listen to the full book.</p>

<h2 id="web">On the web version</h2>

<p>At carrierpress.com/cast/app/ Cast plays the shelf in your browser, with no
account and no sign in. Cast keeps no database, its only server is the key check described below, and it has no
analytics, no crash reporting, no advertising and no tracking software of its own.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<p><strong>The natural voices are made in your browser.</strong> The web
version can play the same natural voices as the iPhone app, made by your own
browser on your device. The first time you choose them, your browser downloads
the voice model (about 90 MB) and the voice files from Hugging Face
(huggingface.co), and each time the voices start it loads the speech engine's
files from jsDelivr (cdn.jsdelivr.net), which your browser may already have
cached. These are ordinary file downloads: nothing about you or your books is
sent, though like any download those services see your internet address. The
browser keeps the model and the voice files in its cache for this site, with a
note that they are ready, so later visits load them from there. <strong>The
text of a book is never sent anywhere to be read aloud</strong>: each line is
turned into speech inside your browser, and the sound is kept only while it
plays.</p>

<p>Until the natural voices are downloaded, or if you choose, the web version
reads with the computer voices your browser provides, and it uses only the
voices your browser marks as working on your device, so the text of a book is
not sent to an online speech service. If your browser has no voice of that
kind, it falls back to the browser's own default voice, which in some browsers
is an online one.</p>

<p>When you open a book, your browser downloads that book's file from this
site, the way any page loads a file; the opening first, and the rest of the
book only once it is unlocked. The music at the start and end of a book comes
from this site in the same way. This site is hosted on GitHub Pages, and we
receive no record of which books are opened.</p>

<p><strong>Books you add on the web stay in that browser.</strong> When you
add an EPUB, the page reads it and finds the characters inside your browser;
the book is never uploaded. What it keeps is the cast script it made, in that
browser's own storage for this site (IndexedDB), and not the file you chose.</p>

<p>On the web, books from the shelf are sold one at a time, and the membership
that opens the books you add is sold separately, both by
<a href="https://gumroad.com/privacy">Gumroad</a>, which handles those payments.
Buying happens on Gumroad's own pages, and what you enter there goes to Gumroad
under its privacy policy. We never see your card.
When you paste a key from your Gumroad receipt, the page sends <strong>that
key, and only that key</strong>, to Gumroad to check it: first as a key for a
shelf book and, if Gumroad does not know it, as a membership key. Nothing about
what you listen to or the books you add goes with it, though like any service
Gumroad sees your internet address when the page connects. A book's key is not
kept afterwards; the browser remembers only which books it unlocked. A membership
key <strong>is</strong> kept in that browser, because a membership can end:
the page sends it to Gumroad again about once a day while you use it, and
forgets it if the membership has ended or Gumroad refuses it. It then keeps a
small note that this happened, so it can tell you why.</p>

<p>What that browser stores for this site, and nothing else: your place in each
book as a line number and the time you were last there; your reading speed and
whether music plays; which books a key has opened; the membership key with the
time it last checked out, and that note; the books you added; and the natural
voice files, if you downloaded them, with the note that they are ready. Clearing this
site's data in your browser removes all of it, and a key can be pasted again
afterwards. It does not follow you to another browser. In some private windows
the books you add last only for the visit.</p>

<p>The waiting list on the Cast page is separate from the web version and says
how it works where you join it. Write to the company opens your own mail app
with a message addressed to support@carrierpress.com; nothing is sent unless you
send it.</p>

<h2>The key check on the web</h2>

<p>The web version opens only with a license key. When you paste your key on this app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and stores nothing. Nothing else of yours goes with it.</p>

<p>If the key is good, your browser keeps it in an encrypted cookie that scripts on the page cannot read, with the times Gumroad last answered. The cookie goes to the same server whenever you open the app, and about once a day the server asks Gumroad about the key again, so that access ends when a subscription does. The server keeps no list of keys or visitors. The app may also keep the key in your browser's own storage, as this page describes. <strong>Remove my key from this browser</strong>, on the app's page, deletes both.</p>

<p>carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<h2>Deleting it</h2>

<p>There is no account to close. <strong>Deleting the app removes everything
above</strong>: your place in every book, your settings and the books you
added. On the web, clearing this site's data does the same. We hold no copy. If your iPhone backs up to iCloud or a computer, that
backup includes Cast's data, as it does any app's, and stays under your Apple
Account. Your purchases are held by Apple rather
than by us, so reinstalling and tapping Restore purchases brings them back
without paying again. Deleting the app does not cancel a subscription; cancel
it in Settings.</p>
""",
)


# ── Cast, iPhone-only ────────────────────────────────────────────────────────
# Published 8 December 2026. StoreKit only: no Gumroad, no license keys, no
# web checkout. Emitted to /cast/privacy/ios/ by make_privacy.IOS_PAGES.
# The publisher line (Carrier Labs LLC) is set there, and only for this page.
# The shared /cast/privacy/ page stays the web policy and is not rewritten.
APPS["cast-ios"] = dict(
    name="Cast",
    updated="8 December 2026",
    summary="What the Cast iPhone app keeps about you, which is where you are in each book, your listening settings, the books you add and what you have bought, all on your phone.",
    body="""
<p>Cast performs books with a narrator and separate voices for the characters.
It plays the Carrier Press books on its shelf, and EPUB files of your own that
you add. Books play with no signal, and nothing about what you listen to leaves
your phone.</p>

<p>This page describes the iPhone app. The web version, at
<a href="https://carrierpress.com/cast/app/">carrierpress.com/cast/app/</a>,
is a separate product with its own
<a href="https://carrierpress.com/cast/privacy/">privacy policy</a>.</p>

<h2>There is no account</h2>

<p><strong>You do not sign in, because there is nothing to sign in to.</strong>
This app has no database of ours, no cloud sync and no backend.</p>

<h2>The voices are made on your phone</h2>

<p>Cast reads with natural voices generated on your iPhone by an open source
speech model (Kokoro), or with the iPhone's own voices if you choose them.
You can also choose to hear a book in one narrator voice, or, on a supported
iPhone, in your Personal Voice.
<strong>The text of a book is never sent anywhere to be read aloud.</strong>
No speech service, no language model online and no server of ours is involved,
so nobody learns which book you are listening to or how far you got.</p>

<p>The first time you choose the natural voices, Cast asks before it downloads
the voice model (about 130 MB, once) from GitHub. After that, the voices work
with no signal.</p>

<p>If you choose Your voice, iPhone asks you to allow Cast to use your
Personal Voice. That voice stays on this iPhone. Cast does not send it
anywhere, and it is used only to read the book you are playing.</p>

<h2>Books you add</h2>

<p>When you add an EPUB, Cast reads it on your phone, works out who speaks each
line, and keeps that prepared script in the app's own storage so the book plays
again later. The copy of the file it was handed is deleted once it has been
read. <strong>A book you add is never uploaded</strong>, and we never see its
title or its text. Tapping Remove deletes it and your place in it.</p>

<h2>What is stored, on your device</h2>

<ul>
  <li><strong>Where you are in each book</strong>, as a line number and the time
  you were last there, so a book opens where you left it.</li>
  <li><strong>Your listening settings</strong>: the reading speed, natural or
  iPhone voices, the narrator you picked, whether a book plays in one voice,
  whether you chose Your voice, and whether a short piece of music plays at
  the start and end of a book.</li>
  <li><strong>The natural voice model</strong>, once you download it, so the
  voices work offline.</li>
  <li><strong>The books you added</strong>, as described above.</li>
  <li><strong>Natural voice lines already made</strong> for the book you are
  listening to, and a short list of the next lines to make, so the voices keep
  going with the screen locked. On the charger, the phone may prepare further
  lines while Cast is closed. They are replaced as you listen and removed
  with the book.</li>
  <li><strong>What you have bought</strong>: which books, and whether your
  subscription is active and until when, so the app does not have to ask the
  App Store every time it opens.</li>
  <li><strong>When the app last asked for a rating</strong>, described
  below.</li>
</ul>

<p>That is the whole list. No name, no email address, no location and no
listening history beyond that one line number and time per book is asked for or
kept. <strong>None of it is ever uploaded</strong>, because there is nowhere to
upload it to.</p>

<h2>What Cast connects to</h2>

<ul>
  <li><strong>The App Store</strong>, to show prices, to buy a book or the
  subscription, to restore purchases, and at launch to pick up a purchase or
  renewal it has not seen yet. Apple handles the payment and tells the app only
  that the purchase exists. We never see your card or your Apple Account.</li>
  <li><strong>GitHub, once</strong>, to download the natural voice model the
  first time you choose it. It is an ordinary file download: nothing about you
  or your books is sent, and after that the voices work offline.</li>
  <li><strong>Expo's update service</strong>, at launch, to ask whether a
  newer version of the app's code is ready, which is how fixes reach you
  between App Store releases. The request carries the app's version, the
  update it is running and a random number made for this install, which says
  nothing about who you are or what you listen to.</li>
</ul>

<p>Like any download, these services see your phone's internet address when
it connects. The app itself has no analytics, no crash reporting, no advertising and no
tracking software of any kind.</p>

<h2>The subscription</h2>

<p>Cast: Your own books lets the books you add play in full, monthly or
yearly, and may begin with a free trial. It renews automatically through your
Apple Account until you cancel it in your iPhone's Settings, under your Apple
Account and Subscriptions. Books on the Cast shelf are bought one at a time,
each a one-time purchase of a license to listen to the full book. Purchases
are sold by Apple through the App Store, not by us and not on a website.</p>

<h2>Deleting it</h2>

<p>There is no account to close. <strong>Deleting the app removes everything
above</strong>: your place in every book, your settings and the books you
added. We hold no copy. If your iPhone backs up to iCloud or a computer, that
backup includes Cast's data, as it does any app's, and stays under your Apple
Account. Your purchases are held by Apple rather than by us, so reinstalling
and tapping Restore purchases brings them back without paying again. Deleting
the app does not cancel a subscription; cancel it in Settings.</p>

<h2>The rating prompt and Contact support</h2>

<p>After something in the app has gone well, it may now and then ask Apple to
show the App Store's own rating sheet. So that it asks rarely, it keeps one small
note on your device: how many times things have gone well, the last two days they
did, and the app version it last asked on. Nothing you entered is in that note,
and it never leaves the device. Whatever you choose in the rating sheet is handled
by Apple.</p>

<p>Contact support opens your own mail app with a message addressed to
support@carrierpress.com. The subject line carries the app's name, its version
and your phone's system version, so we know which build you mean. Nothing is sent
unless you send it, and the app is not told whether you did.</p>
""",
)


# ── Endorsed ──────────────────────────────────────────────────────────────────
# Written 2026-10-15 from ~/Projects/Cleared (working name). Facts, from the code:
#   storage: "progress:<pack>" (lib/storage.ts), "unlocked" (lib/purchases.ts),
#     "web.unlocked" (lib/webLicense.web.ts), "feedback.review" (lib/feedback.ts)
#   network: the App Store (expo-iap) on iPhone; on the web, the license key to
#     Gumroad's verify endpoint; videos load from youtube-nocookie.com ONLY
#     after the reader taps one (components/Video*.tsx)
#   no account, no server, no analytics, no permissions
APPS["endorsed"] = dict(
    name="Endorsed",
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    summary="What Endorsed keeps about you: your practice progress and whether you unlocked it, on your device or in your browser.",
    body="""
<p>Endorsed helps you study for the CDL and other transport licenses: study
guides, practice questions, a pre-trip inspection examiner, and videos from
government agencies.</p>

<h2>There is no account</h2>

<p><strong>You do not sign in, because there is nothing to sign in to.</strong>
This app has no database of ours, no cloud sync and no backend.</p>

<h2>What is stored, on your device</h2>

<ul>
  <li><strong>Your practice progress</strong>: which questions you have answered
  right, and which you last answered wrong, for each pack.</li>
  <li><strong>Whether the app is unlocked</strong>, so it opens without asking
  the store each time.</li>
  <li><strong>When the app last asked for a rating.</strong></li>
</ul>

<p>That is the whole list. None of it says who you are, and
<strong>none of it is ever uploaded</strong>.</p>

<h2>What Endorsed connects to</h2>

<ul>
  <li><strong>On iPhone, the App Store</strong>, to show the price, to unlock
  and to restore. Apple handles the payment and tells the app only that the
  purchase exists.</li>
  <li><strong>On the web version</strong>, at carrierpress.com/endorsed/app/,
  the unlock is sold by <a href="https://gumroad.com/privacy">Gumroad</a>,
  which handles that payment. When you paste the license key from your Gumroad
  receipt, the page sends <strong>that key, and only that key</strong>, to
  Gumroad to check it. The key is not kept; the browser remembers only that it
  is unlocked.</li>
  <li><strong>YouTube, only when you tap a video.</strong> Videos are from
  government agencies and play from youtube-nocookie.com. Nothing is loaded
  from YouTube until you tap one; when you do, YouTube (Google) sees your
  device's internet address, as with any video you watch.</li>
</ul>

<p>The app itself has no analytics, no crash reporting, no advertising and no tracking
software of any kind.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<h2>The key check on the web</h2>

<p>The web version opens only with a license key. When you paste your key on this app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and stores nothing. Nothing else of yours goes with it.</p>

<p>If the key is good, your browser keeps it in an encrypted cookie that scripts on the page cannot read, with the times Gumroad last answered. The cookie goes to the same server whenever you open the app, and about once a day the server asks Gumroad about the key again, so that access ends when a subscription does. The server keeps no list of keys or visitors. The app may also keep the key in your browser's own storage, as this page describes. <strong>Remove my key from this browser</strong>, on the app's page, deletes both.</p>

<p>carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<h2>Deleting it</h2>

<p>Deleting the app removes everything above. On the web, clearing this site's
data in your browser does the same. A purchase on iPhone is held by Apple, so
reinstalling and tapping Restore purchase brings it back.</p>
""",
)


# ── Downpour ─────────────────────────────────────────────────────────────────
# WEB ONLY since 2026-10-16 (author), so this page describes the browser build at
# /downpour/app/ and nothing else. Rewritten 2026-11-04 from Downpour mobile/ at
# master, sentence by sentence against the web path:
#   localStorage (carrierpress.com, one origin): `unlocked:downpour` and
#     `unlocked:downpour:access` (lib/purchases.ts, lib/webLicense.web.ts),
#     `settings` (lib/prefs.ts), `rains` (lib/rains.ts), `carrierPressLicense`
#     (membership key only, lib/webLicense.web.ts, shared on purpose).
#     `feedback.review` is never written on the web (lib/feedback.ts returns
#     first), so make_privacy.py leaves the rating section off this page.
#   network: api.gumroad.com/v2/licenses/verify (key + product id), api.met.no
#     (camera coordinates, up to 12 a look, Rain Window only), the
#     youtube-nocookie.com player (Rain Window only, RainWindow.web.tsx).
#   no analytics, no ads, no permissions prompt (wake lock and clipboard write
#     need none).
APPS["downpour"] = dict(
    name="Downpour",
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    summary="What the Downpour web app keeps in your browser, and the three outside services it can talk to: Gumroad for a license key, MET Norway and YouTube for Rain Window.",
    body="""
<p>Downpour makes rain for tabletop game masters, in your browser, at
<a href="/downpour/app/">carrierpress.com/downpour/app</a>. Every drop is computed
in the browser as it falls, so no sound is streamed or downloaded while you
listen.</p>

<h2>There is no account</h2>

<p><strong>You do not sign in, because there is nothing to sign in to.</strong>
Downpour has no database of ours and no cloud sync. The pages are plain files
served by GitHub Pages, which, like any web host, sees the address your browser
connects from when it sends them.</p>

<h2>What stays in your browser</h2>

<p>These sit in your browser's own storage for this site, and only there:</p>

<ul>
  <li><strong>Whether Downpour is unlocked here</strong>, and whether a
  membership is the reason.</li>
  <li><strong>The settings you last used</strong>: the rain you shaped, the Night
  Arc, the volume and the fade timer, so it opens the way you left it.</li>
  <li><strong>The rains you save</strong>: the name you gave each one and how it
  is shaped.</li>
  <li><strong>A Carrier Press Access key, only if you unlocked with one</strong>,
  with the dates Gumroad last answered about it. A membership can end, so the
  page checks this key again about once a day while you use it. Every Carrier
  Press web app on this site reads the same entry, because one membership opens
  them all.</li>
</ul>

<p>A one-time Downpour key is not kept. It is checked once, and the browser
remembers only that it is unlocked.</p>

<p>None of it is uploaded to us. The one thing that ever leaves is a license key, on its way to be checked, as described under The key check on the web. Your saved rains do not follow your key to another
browser.</p>

<p>Downpour asks for no permissions: not your microphone, your camera, your
location or your notifications. It copies text to your clipboard only when you
press Copy, and it asks the browser to keep the screen awake while the rain
plays.</p>

<h2>Who else is involved</h2>

<ul>
  <li><strong><a href="https://gumroad.com/privacy">Gumroad</a></strong> sells the
  unlock and takes the payment, so we never see your card. We receive only what
  Gumroad tells any seller about a sale. When you paste a license key, the page
  sends <strong>that key and the product's ID</strong> to Gumroad to check it, and
  nothing else: not your rains and not your settings.</li>
  <li><strong><a href="https://api.met.no/">MET Norway</a></strong> answers the
  weather question, and only when you open Rain Window. The page asks about the
  cameras' locations, up to twelve at a look, never yours. The request comes from
  your browser, so MET Norway sees its address, as any website would.</li>
  <li><strong><a href="https://policies.google.com/privacy">YouTube</a></strong>
  shows each Rain Window camera in its own player, from youtube-nocookie.com,
  muted. Nothing from YouTube loads until you open Rain Window. Once it does,
  Google handles that player under its own policy, and it sees your browser's
  address like any video you watch. Nothing about the camera you looked at comes
  back to us.</li>
</ul>

<p>Downpour has no analytics, no crash reporting, no advertising and no tracking
software of its own.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<h2>Writing to us</h2>

<p>Write to the maker opens your own mail app with a message addressed to
support@carrierpress.com. The subject line carries Downpour's name and version.
Nothing is sent unless you send it, and the page is not told whether you did. If
you do, we have your email and whatever you wrote, and use them to answer you.</p>

<h2>The key check on the web</h2>

<p>The web version opens only with a license key. When you paste your key on this app's page, it goes to a small server of ours on Cloudflare, which asks Gumroad whether the key is good and stores nothing. Nothing else of yours goes with it.</p>

<p>If the key is good, your browser keeps it in an encrypted cookie that scripts on the page cannot read, with the times Gumroad last answered. The cookie goes to the same server whenever you open the app, and about once a day the server asks Gumroad about the key again, so that access ends when a subscription does. The server keeps no list of keys or visitors. The app may also keep the key in your browser's own storage, as this page describes. <strong>Remove my key from this browser</strong>, on the app's page, deletes both.</p>

<p>carrierpress.com is served through Cloudflare, which handles your IP address and each request the way any web host does.</p>

<h2>Deleting it</h2>

<p>Delete a saved rain with its own Delete button. To remove everything, clear
this site's data in your browser's settings. That also clears what the other
Carrier Press web apps keep here, because they share carrierpress.com. Downpour
then opens fresh, with no rains and no unlock, and pasting your key from the
Gumroad receipt brings the unlock back without paying again. There is no account
to close and nothing of yours on a server of ours to remove. Gumroad keeps its own
record of your purchase.</p>
""",
)

# ── Spellbright ─────────────────────────────────────────────────────────────
# Written 2026-11-22 from Spellbright 356216d (web only; no phone app, no
# account, no server of its own) and AppGate 2bf544a:
#   storage (AsyncStorage = the browser's localStorage on the web):
#     spellbright.profile.v1    {age: 4..12 | "grown-up", name: makeName()}
#     spellbright.spelling.v1   {words, updated, results{tries, right, streak}}
#     spellbright.adventure.v1  {cleared: [stop ids]}
#   no TextInput except the grown-ups' spelling list (app/spelling.tsx);
#   names are generated (lib/profile.ts makeName), never typed.
#   network: the app's own files and voice clips from carrierpress.com
#     (lib/voice.ts clipUrl, /spellbright/app/voice/af_heart/...), the browser's
#     speech voice for anything without a clip (lib/speech.ts; lib/voice.ts
#     prefers "Natural"/"Google" voices, which some browsers run online),
#     /__gate/status?slug=spellbright before any ad script (lib/adBreak.ts),
#     Google's adsbygoogle.js and its ad requests when no live key
#     (data-tag-for-age-treatment="1", data-tag-for-child-directed-treatment="1",
#     requestNonPersonalizedAds = 1; read back tfat=1, npa=1 on 2026-11-22).
#   the key is entered on /apps/spellbright/ (assets/appgate.js): the gate's
#     cp_pass_spellbright cookie (encrypted, HttpOnly), and appgate.js keeps a
#     copy of the key in localStorage. Its "Remove my key" clears the cookie and
#     the unlocked flags, so the page does not promise it clears the copy.
#   No analytics, no crash reporting, no chat, no matching (app/silly.tsx:
#     "Never with strangers"; board and Silly Sentences are robots or this device).
# The page does not say whether ads are switched on: that waits on Google.
# Spelling groups added 2026-11-23 from Spellbright cfb87a4 and AppGate
# b818f00/f4a5d63 (src/spellbright/): a child's device sends the group code to
# /__gate/spellbright/join and later /group (cookie cp_group_spellbright: the
# code, when checked, whether paid; encrypted, HttpOnly); the gate's store
# holds plans (key hash, encrypted key, paid or not), groups (code, plan hash,
# name, words, dates), joins (code, day, count; 14 days), misses (hour, count;
# a day) and writes. JOIN_LIMIT keys on the address for 60 seconds. Grown-up:
# cp_owner_spellbright (the plan key, encrypted, HttpOnly). On the device:
# spellbright.group.v1 {name, words, updated, live, gone, fetchedAt}.
# Added 2026-11-23 from Spellbright ebfce80 and AppGate abd1de8: the group's
# note (groups.note, set by the grown-up, shown to children); cheers (table
# cheers: code, day, emoji, n; 14 days; once a day per device per group via
# the cookie's `cheered` map); the cookie keeps up to 6 joined codes (`known`);
# spellbright.savedgroups.v1 [{code, name}] on the device; Send the code uses
# the grown-up's own share sheet, mail or messages app (navigator.share,
# mailto:, sms:), nothing sent by us; the code slips print in the browser.
APPS["spellbright"] = dict(
    name="Spellbright",
    # 28 November 2026: visit counts on the web named (author decisions 2026-11-28).
    updated="28 November 2026",
    summary="What the Spellbright word game keeps in your browser, how its ads work for children, and what a membership changes.",
    body="""
<p>Spellbright is a word game for children aged 4 to 12, played in a browser at
<a href="/spellbright/app/">carrierpress.com/spellbright/app</a>. This policy says
what it keeps, where it keeps it, and how the ads in the free game work.</p>

<h2>No account, no chat, no strangers</h2>

<p>There is no sign in, no email address and no password. A child never types a
name: the first screen asks only how old the player is, and the game gives them a
made-up name such as Purple Comet 42. There is no chat and no way to message
anyone. Every game is played against the game's own robots or with people on the
same device, and Spellbright never connects one player to another.</p>

<h2>What stays in your browser</h2>

<p>These are kept in that browser's own storage for carrierpress.com, on that
device, and nowhere else:</p>

<ul>
  <li><strong>The player</strong>: the age picked (a number from 4 to 12, or
  Grown-up) and the made-up name. Never a birthday.</li>
  <li><strong>This week's spelling words</strong>, if a grown-up adds them: the
  words, the day the list last changed, and for each word how many times it was
  tried, how many times it was right and how many times in a row.</li>
  <li><strong>The adventure map</strong>: which stops have been cleared.</li>
  <li><strong>Spelling groups</strong>, if the device joins any (up to six): each
  group's name and code, so a child can switch between them, and the words and note
  of the group playing now.</li>
</ul>

<p>None of it is sent to us or to anyone else (a group's code is the one thing a
device sends, below). Another browser or device cannot
see it. In a private window it lasts only until the window closes.</p>

<h2>Reading aloud</h2>

<p>Words and their meanings are read aloud from recorded clips: sound files the
game fetches from carrierpress.com as it needs them, the way a page fetches a
picture. Nothing about the player goes with the request. A word without a
recording is read by a voice your browser provides, and the game picks the most
natural English voice the browser has. In some browsers the most natural voices
are online services run by the browser's maker, which then receives the text
being read.</p>

<h2>The ads in the free game</h2>

<p>The free game shows a short ad now and then, served by Google (AdSense H5
Games Ads).</p>

<p><strong>When.</strong> Only at a natural break, after a finished puzzle, round or
game. Never during a turn, never in front of Help, never in spelling practice and
never on a grown-ups screen. None in the first two minutes after the game opens,
and never two within three minutes. If an ad does not load, the game carries
on.</p>

<p><strong>Marked for a child, and not personalised.</strong> Google's ad script is
loaded with Google's tag for child treatment switched on, and the game asks Google
for ads that are not personalised. Together these tell Google that the ad is shown
in a game for children and must not be chosen from a profile of the person
playing.</p>

<p><strong>What Google receives.</strong> When ads are shown, the browser loads
Google's script from Google's servers and asks Google for an ad. Like any request
to any website, that shows Google the browser's address and the details a browser
sends with every request, and Google handles them under
<a href="https://policies.google.com/privacy">its own privacy policy</a>. The game
gives Google nothing it keeps: not the age, the name, the spelling words or the
adventure map.</p>

<p><strong>No ads with a membership.</strong> Before Google's script is loaded, the
game asks our own server one question: does this browser hold a live Spellbright
key, or a Carrier Press Access key on the Apps or All Access tier? The answer is
yes or no. If yes, Google's script is never loaded and nothing is asked of Google.
If the membership ends, the ads come back and the game keeps working.</p>

<h2>The key check</h2>

<p>The membership's license key is entered on Spellbright's page,
carrierpress.com/apps/spellbright. It goes to a small server of ours on Cloudflare,
which asks Gumroad whether the key is good and stores nothing. If it is, your
browser keeps the key in an encrypted cookie that scripts on the page cannot read,
and about once a day the server asks Gumroad again, so that the ads come back when
a membership ends or a purchase is refunded. The server keeps no list of keys or
visitors. The page also keeps a copy of the key in your browser's storage, so it
does not have to be pasted twice. <strong>Remove my key from this browser</strong>,
on Spellbright's page, deletes the cookie; clearing the site's data, below, removes
the rest.</p>

<h2>Spelling groups</h2>

<p>A teacher, homeschool parent or tutor with a group plan can make spelling
groups. Each group has a name, up to 30 words and an 8-character code.</p>

<p><strong>What a child's device sends.</strong> To join, the code the child types,
and nothing else: no name, no age, no account and no email. Our server answers with
the group's name and words, and the browser keeps the code in an encrypted cookie
that scripts on the page cannot read, so it can fetch the words again when the
grown-up changes them. Practice results never leave the device. The address a
join comes from is used for one minute to limit wrong tries, and we keep no record
of it.</p>

<p><strong>Cheers.</strong> After practising, a child can send the group one of
five emoji, once a day. Only the emoji goes: our server adds one to that group's
count for the day. The cookie remembers which day this device last sent one, for
each group, and nothing else.</p>

<p><strong>What our server keeps.</strong> For each group: its code, its name, its
words, the grown-up's note, when it was made and when the words last changed, how
many devices joined it each day and how many of each cheer it got each day (both
kept for 14 days, as numbers only). For each group plan: a
fingerprint of its license key, an encrypted copy of the key so the server can ask
Gumroad once a day whether the plan is still paid, and the answer. It also counts
wrong codes per hour, from everyone together, to stop guessing. Nothing about a
child is kept: not a name, an age, a score or anything that tells one device from
another.</p>

<p><strong>What the grown-up sees.</strong> Their groups, codes, words and notes, how
many devices joined each group this week, and how many of each cheer it got. Never
who joined, who sent a cheer, or how anyone did. A note can't contain a link, an
email address or a phone number, and goes through the same word check as the
spelling words.</p>

<p><strong>Sending the code.</strong> "Send the code" opens the grown-up's own
share sheet, email or messages app with a message they can read and change, and
they choose who gets it. Spellbright sends nothing and never sees who it goes to.
The printed code slips are made in the grown-up's own browser. The
grown-up's browser keeps the plan key in an encrypted cookie that scripts on the
page cannot read.</p>

<p><strong>Removing it.</strong> Leaving a group, in Spellbright, deletes the
code from the device and its cookie, and the device's own list comes back when no
group is left. Deleting a group removes its
code, name, words, note and counts from our server. To have a plan's record removed too,
ask through <a href="/spellbright/">Spellbright's support page</a>.</p>

<p><strong>Payments</strong> are processed by Gumroad. Spellbright never receives or
stores your payment details. carrierpress.com is served through Cloudflare, which
handles your IP address and each request the way any web host does.</p>

<h2>Nothing else</h2>

<p>Spellbright has no analytics, no crash reporting and no tracking software of
its own. Apart from loading its own pages and files, the voice clips, the key
question, a spelling group's code and words, and the ads described above, it makes
no requests. The grown-ups screen
has a link to Spellbright's page on carrierpress.com, and nothing is sent when it
opens.</p>

<p>On the web, carrierpress.com, this app's own pages included, counts visits with Cloudflare Web Analytics. For each page it sees the page address, the page you came from, your browser and device type, and how long the page took to load. It sets no cookies, and it does not see anything you type or save in the app.</p>

<p>One exception: a spelling group's join link carries the group's code in its address, so the visit count can see it. A player's name and age never go in the address.</p>

<h2>Children</h2>

<p>Spellbright is made for children, and it asks a child for nothing but an age,
and in a spelling group, the group's code.
We never contact a child, nothing the game keeps about a child is sent to an
advertiser, and none of it is sold to anybody.</p>

<h2>Deleting it</h2>

<p>A grown-up can remove a word from the spelling list, which also removes its
results. To remove everything, clear this site's data in your browser's settings:
that deletes the player, the spelling list, the adventure map and any group. It also clears
what the other Carrier Press web apps keep here, because they share
carrierpress.com. There is no account to close and nothing of yours on a server of
ours to remove. Gumroad keeps its own record of a purchase.</p>
""",
)
