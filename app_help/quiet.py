# Quiet help pages, drafted 2026-11-29 for make_app_help.py (same shape as CANCEL_PAGES).
# Every statement about what Quiet does is listed in CLAIMS with its evidence in
# ~/Projects/Quiet (checked against commit e40c48a). Claims are about the WEB build,
# the one that is sold today. No prices, trials or free tiers are mentioned anywhere.
# No em or en dashes.

HUB_LABEL = "How to keep a private journal nobody else can read"
HUB_PATH = "/apps/quiet/help/"
HUB_NAME = "Keep a private journal"

CTA = ("Quiet is a journal that stays in your browser, on your device, with no account and no copy on any "
       "server. Write a line, add a photo or record a voice memo, date it the day it happened, and find it "
       "again by searching the way you remember it, like the lake last summer.")
CTA_LABEL = "See Quiet"

FINE = ("Quiet is made by Carrier Labs LLC. In a browser, Quiet keeps your journal in this site's storage on "
        "that device and nowhere else. Clearing the browser's data for carrierpress.com, or uninstalling the "
        "browser, deletes it, so export regularly: the export is the only other copy.")

PAGES = [
    {"slug": "", "kicker": "Quiet: free guide",
     "h1": "How to keep a private journal nobody else can read",
     "title": "How to Keep a Private Journal Nobody Else Can Read | Quiet",
     "desc": "Where a journal is stored decides who can read it. Five plain steps to keep a private journal "
             "private, on paper, on a computer or in a browser.",
     "lede": "A journal is only as private as the place it is kept. Three questions settle it: where the words "
             "are stored, who else can open that place, and what happens to them if the device is lost. Here "
             "is how to answer each one, five steps you can do today.",
     "sections": [
        ("1. Decide where the words live", [
            "Every journal lives somewhere, and each place has its own door.",
            ("ul", ["A paper notebook: private as long as the drawer is, and gone if the notebook is",
                    "A document on your own computer: private to anyone who cannot sign in to that computer",
                    "An app with an account: a copy usually sits on the company's servers, so read its "
                    "privacy policy to see who can open it",
                    "A journal kept only on your device: nothing to sign in to and nothing on a server, so "
                    "the device itself is the only door"]),
            "None of these is wrong. The point is to choose on purpose, knowing which door you are locking."]),
        ("2. Lock the device it lives on", [
            "Whatever you choose, the lock on the device does most of the work.",
            ("ul", ["Set a passcode on your phone and a password on your computer, and have the screen lock "
                    "after a few minutes",
                    "On a shared computer, give yourself your own user account, or at least your own browser "
                    "profile, so your journal is not in a browser someone else uses",
                    "Sign out of anything you journal in when you hand a device to someone else"])]),
        ("3. Keep it out of the places that copy things", [
            "Many private words leak not through a break in but through a helpful copy.",
            ("ul", ["Notes apps and document folders that sync to an account put a copy wherever that "
                    "account is signed in, including a family tablet",
                    "A photo of a handwritten page lands in your camera roll, and from there in any photo "
                    "backup that is turned on",
                    "Email drafts sent to yourself sit in your mailbox for as long as you keep it",
                    "Shared folders and shared albums show new files to everyone they are shared with"]),
            "Check where each of these sends things before you write anything there you would not want "
            "copied."]),
        ("4. If you write in a browser, know what clears it", [
            "A journal kept in a browser is stored by that browser for that website, on that device. It "
            "does not follow you to another browser or another computer, and a few things can erase it.",
            ("ul", ["A private or incognito window usually forgets everything when it closes, so never "
                    "journal in one",
                    "Clearing cookies and site data in the browser's settings removes the site's stored data, "
                    "journal included",
                    "When a device runs low on space, a browser may clear stored data from sites you have used "
                    "least recently, unless the site has been granted persistent storage",
                    "Safari, with cross site tracking prevention on, can delete a site's stored data after "
                    "seven days of browsing without visiting it"]),
            "Quiet asks the browser to keep its storage rather than clear it when space runs low, and its "
            "Settings say whether the browser agreed. The browser has the final say, which is why the next "
            "step matters."]),
        ("5. Keep one copy you control", [
            "A journal that lives in one place can be lost in one moment: a lost phone, a cleared browser, a "
            "spilled coffee. Make a copy now and then and keep it somewhere you choose, such as a USB drive "
            "or a second computer. The guide to backing up a private journal walks through it."]),
     ]},
    {"slug": "daily-journal-habit", "kicker": "Quiet: free guide",
     "h1": "How to keep a daily journal you will actually keep",
     "title": "How to Start a Daily Journal Habit That Lasts | Quiet",
     "desc": "A daily journal lasts when each entry is small. How to start with one sentence a day, tie it to "
             "a routine, and catch up on a missed day without starting over.",
     "lede": "Most journals stop in the second week, and not for lack of things to say. They stop because each "
             "entry was meant to be a page. A journal you keep for years is built from entries small enough "
             "to write on a tired night.",
     "sections": [
        ("Make the entry one sentence", [
            "Set the bar at one sentence about what happened today. Not how the day should have gone, not a "
            "summary of the week: one thing that happened. Some nights you will write more. The habit only "
            "needs the one.",
            ("ul", ["Name a person, a place or a thing, because those are what you will search for later",
                    "Write it plainly, the way you would tell a friend",
                    "Stop when the sentence is done, even if you could go on"])]),
        ("Tie it to something you already do", [
            "A new habit holds up when it rides on an old one. Pick a moment that already happens every "
            "day and put the sentence right after it.",
            ("ul", ["After the first coffee, before opening anything else",
                    "On the bus or train home",
                    "When you plug your phone in for the night"]),
            "Keep the journal one tap away at that moment: on the first screen of your phone, or a bookmark "
            "in your browser's toolbar."]),
        ("Date each entry the day it happened", [
            "If you write about Tuesday on Thursday, file it under Tuesday. Later you will look for things by "
            "when they happened, not by when you got round to writing them down. In Quiet, every entry has a "
            "day you can set: Today and Yesterday sit at the top, and a calendar reaches any earlier day."]),
        ("Missed a day? Write yesterday's line", [
            "A missed day is not a broken streak, it is one sentence you can still write. Tomorrow, write "
            "yesterday's line first and today's second. If a whole week went by, write one line for the "
            "week and carry on. The habit you are building is coming back, not never missing."]),
        ("Read back once a week", [
            "Once a week, read the last seven entries. It takes a minute, and it is where a journal starts "
            "to pay you back: you notice what keeps coming up and remember things you had already forgotten. "
            "Search helps here too. In Quiet you can type a name, a month or a season, and it shows what it "
            "understood under the search box, so a misread search is easy to spot."]),
     ]},
    {"slug": "journal-prompts", "kicker": "Quiet: free guide",
     "h1": "Simple journal prompts for a few minutes a day",
     "title": "Simple Journal Prompts for a Few Minutes a Day | Quiet",
     "desc": "Short, practical journal prompts for the days you do not know what to write: about the day, "
             "about the people in it, and about what you will want to remember.",
     "lede": "A blank page is hardest when the day felt ordinary. A prompt gives you somewhere to start, and "
             "ordinary days are often the ones you are gladdest to have written down. Pick one, answer it in a "
             "sentence or two, and you are done.",
     "sections": [
        ("Prompts about the day", [
            ("ul", ["What is one thing that happened today that did not happen yesterday?",
                    "What did you eat, and who did you eat it with?",
                    "What was the weather like, and what did you do because of it?",
                    "What took longer than you expected?",
                    "What is one thing you finished?"])]),
        ("Prompts about the people in it", [
            ("ul", ["Who did you talk to today, and what was it about?",
                    "What did someone say that you want to remember word for word?",
                    "Who made today easier?",
                    "Who have you not heard from in a while?"])]),
        ("Prompts for the future you", [
            "Some details seem too small to write until they are the only thing you want to know. These "
            "are the ones people go looking for years later.",
            ("ul", ["Where are you sitting as you write this?",
                    "What are you reading, watching or listening to this week?",
                    "What does a normal weekday look like for you right now?",
                    "What did something cost today that might surprise you in ten years?",
                    "What are you looking forward to?"])]),
        ("Prompts for a photo or a voice memo", [
            "Not every entry has to be typed. A photo with one line under it, or a short voice memo, can say "
            "more than a paragraph. Quiet keeps a photo or a voice memo as an entry of its own, with words "
            "beside it if you add them.",
            ("ul", ["Photograph something ordinary from your day and write one line about why",
                    "Record a minute about where you are and what you can hear",
                    "Photograph a page, a ticket or a receipt you would otherwise throw away"]),
            "Add a few words to every photo or memo. Words are what a search finds."]),
        ("How to use a list like this", [
            "Keep three or four prompts you like and ignore the rest. Rotate them, or use the same one every "
            "day for a month: the answers become a record of their own. Write the answer, not the question, "
            "so the entry reads as yours when you come back to it."]),
     ]},
    {"slug": "back-up-a-private-journal", "kicker": "Quiet: free guide",
     "h1": "How to back up a private journal without a cloud account",
     "title": "How to Back Up a Private Journal Without the Cloud | Quiet",
     "desc": "A journal kept on one device needs a copy you control. How to export it, where to keep the "
             "copy, how often to make one, and how to check it actually opens.",
     "lede": "Keeping a journal off the cloud means it lives in exactly one place, and one place can be lost: "
             "a phone left in a taxi, a browser whose data is cleared, a drive that fails. The answer is not "
             "an account. It is a copy you make yourself and keep where you choose.",
     "sections": [
        ("What a good copy looks like", [
            "A good backup is one you can still open in twenty years without the app that made it.",
            ("ul", ["Plain text for the words, which opens in any program on any computer",
                    "Photos and recordings as ordinary files, not locked inside a database",
                    "Files named by date, so the folder makes sense on its own",
                    "Everything in one file, such as a zip, so nothing gets left behind"]),
            "Quiet's Export everything makes exactly that: one zip holding Journal.txt, with every entry "
            "oldest first, plus folders of photos and voice memos named by the day they are about. Export "
            "words only makes a single plain text file. Either one downloads to your device, and Quiet keeps "
            "no copy of the export."]),
        ("Make a copy on a schedule", [
            "A backup is only as good as its date. Pick a rhythm you will keep, every two weeks or on the "
            "first of each month, and put it in your calendar.",
            "Quiet keeps count for you: Settings shows the date of the last full export, and if two weeks "
            "or more have passed, or nothing has been copied out yet, the main screen says so with a link to "
            "Export everything."]),
        ("Where to keep the copy", [
            ("ul", ["A USB drive or external disk kept at home, away from the device the journal is on",
                    "A second computer you own",
                    "Two places is better than one, if the journal matters a great deal to you"]),
            "If your computer can encrypt a USB drive with a password, use it, so the copy is as private as "
            "the original. Avoid emailing the export to yourself or dropping it into a shared folder, which "
            "puts a copy in exactly the places you chose to avoid."]),
        ("Check that the copy opens", [
            "Once, right after your first export, open the zip on another computer. Open Journal.txt and "
            "read a few entries, then open one photo and one recording. A backup you have never opened is a "
            "hope, not a backup."]),
        ("Bring it back when you need it", [
            "In Quiet in a browser, Settings, then Restore from an export, reads an Export everything zip you "
            "choose, in the browser, and adds what is not already there. Entries already in the journal are "
            "kept exactly as they are: nothing is replaced or deleted, so running it twice does no harm. The "
            "words only text file cannot be restored, so keep the zip."]),
     ]},
]

CLAIMS = [
    # Where the journal is kept, and what can erase it (web build)
    ("The journal stays in the browser, on the device, with no account and no copy on any server",
     "Quiet/app/(tabs)/settings.tsx:395-398"),
    ("Photos and memos are kept in this site's IndexedDB on this device, next to the journal's SQLite file; "
     "nothing in the storage code touches the network; the only request is the key check at the door",
     "Quiet/lib/files.web.ts:11-15"),
    ("The journal does not follow you to another browser or device; clearing the browser's data for "
     "carrierpress.com, or uninstalling the browser, deletes it; the export is the only other copy (FINE)",
     "Quiet/app/(tabs)/settings.tsx:672-676"),
    ("Nothing is uploaded, said where you type", "Quiet/app/(tabs)/today.tsx:168-169 with Quiet/lib/where.ts:9"),
    ("Quiet asks the browser to keep its storage rather than clear it when space runs low (navigator.storage.persist)",
     "Quiet/app/_layout.tsx:39-48,82"),
    ("Settings says whether the browser agreed to keep Quiet's storage",
     "Quiet/app/(tabs)/settings.tsx:88-91,640-643"),
    ("A private window cannot keep a journal (said by the app when it cannot open)",
     "Quiet/app/_layout.tsx:98-99"),
    ("On a shared computer, use your own browser profile (the app says so next to Lock this browser)",
     "Quiet/app/(tabs)/settings.tsx:416-418"),
    # Writing
    ("You can write a line, add a photo or record a voice memo", "Quiet/app/compose.tsx:429,489-511"),
    ("A photo or voice memo is an entry of its own, with words beside it if you add them",
     "Quiet/lib/db.ts:76-80 (kind note/voice/photo, body) and Quiet/app/compose.tsx:429 ('Add some words')"),
    ("Each entry has a day you can set: Today and Yesterday at the top, a calendar for earlier days, no future days",
     "Quiet/components/DayPicker.tsx:9-19 and Quiet/app/compose.tsx:417"),
    # Search
    ("Search in plain words like the lake last summer; seasons and months understood",
     "Quiet/lib/query.ts:1-2,81-89,130-133 and landing examples Quiet/README.md (query section)"),
    ("Search shows what it understood under the search box", "Quiet/lib/query.ts:364-366 and Quiet/app/(tabs)/search.tsx:240-245"),
    # Export
    ("Export everything: one zip with Journal.txt plus photos and voice memos named by day",
     "Quiet/lib/exportText.ts:7-16,27-39 and Quiet/lib/files.web.ts:163-198"),
    ("Journal.txt lists every entry oldest first, in plain text", "Quiet/lib/exportText.ts:41-72"),
    ("Export words only: one plain text file", "Quiet/lib/files.web.ts:175-177"),
    ("Either export downloads to the device; Quiet keeps no copy of the export",
     "Quiet/lib/files.web.ts:205-229 and Quiet/app/(tabs)/settings.tsx:647"),
    ("Settings shows the date of the last full export", "Quiet/app/(tabs)/settings.tsx:136-141,639 and Quiet/lib/format.ts:142-148"),
    ("If two weeks or more have passed, or nothing has been copied out yet, the main screen says so with a link to Export everything",
     "Quiet/app/(tabs)/today.tsx:171-182 and Quiet/lib/format.ts:131,154-159 (14 days; shown once there are 3 or more entries with no export)"),
    # Restore
    ("Settings, Restore from an export reads an Export everything zip you choose, in the browser, and adds what is not already there",
     "Quiet/app/(tabs)/settings.tsx:154-163,620-634 and Quiet/lib/files.web.ts:244-269"),
    ("Entries already there are kept exactly as they are: nothing replaced or deleted; running it twice adds nothing twice",
     "Quiet/lib/restore.ts:10-14 and Quiet/app/(tabs)/settings.tsx:185"),
    ("The words only text file cannot be restored; choose the zip", "Quiet/lib/restore.ts:59-60"),
]

SOURCES = [
    # Private windows usually delete stored data at the end of the session; eviction under storage
    # pressure is least recently used origin first and skips origins granted persistence; Safari's
    # seven day rule with cross site tracking prevention on.
    "https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria",
    # navigator.storage.persist(): the browser decides whether to grant it.
    "https://developer.mozilla.org/en-US/docs/Web/API/StorageManager/persist",
    # Clearing cookies and site data in a browser's settings removes a site's stored data.
    "https://support.google.com/chrome/answer/2392709",
]
