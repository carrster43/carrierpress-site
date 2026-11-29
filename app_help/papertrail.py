# Paper Trail help pages (draft 2026-11-29), in the shape of CANCEL_PAGES in
# ~/Projects/carrierpress-site/make_app_help.py. Written guidance; every
# statement about the app is in CLAIMS with its evidence, and every rule,
# figure and retention period is in SOURCES. No em or en dashes.

HUB_LABEL = "How to keep track of receipts and warranties"
HUB_PATH = "/apps/papertrail/help/"
HUB_NAME = "Track receipts and warranties"

CTA = ("Photograph a receipt, a warranty or a policy, or paste the confirmation email, and Paper Trail reads "
       "the vendor, the amount and the date that matters, with the scan kept beside it. A tap puts each date "
       "in your own calendar, and where a date was hard to read it asks you before it reminds you. Its Home "
       "section keeps the house's equipment, its upkeep and a service record to hand over when you sell.")
CTA_LABEL = "See Paper Trail"

FINE = ("Company and product names are their owners' trademarks. Paper Trail is made by Carrier Labs LLC. This "
        "page is general information, not legal or tax advice: for your own situation, check with the IRS, your "
        "insurer or a tax professional.")

PAGES = [
    {"slug": "", "kicker": "Paper Trail: free guide",
     "h1": "How to keep track of receipts and warranties",
     "title": "How to Keep Track of Receipts and Warranties | Paper Trail",
     "desc": "A simple way to keep receipts, warranties and insurance policies so you can find each one, and "
             "know the date it matters, before that date has passed.",
     "lede": "Most people do keep their receipts. What gets lost is the date that mattered: the last day to "
             "return something, the day a warranty runs out, the day a policy renews and charges again. A "
             "system that works keeps the paper and that date together and tells you in time. Here is one you "
             "can set up by hand in an afternoon.",
     "sections": [
        ("1. Sort by what the date means", [
            "Every document worth keeping has one date that decides what you do, and it means something "
            "different on each kind of paper. Write that date on the front, or in the file name, the day the "
            "document arrives.",
            ("ul", ["A receipt: the last day to return the item. It is often not printed, so check the store's "
                    "posted policy when you buy and note the date then",
                    "A warranty: the day cover ends. If it gives only a length, such as 24 months, count from "
                    "the purchase date on the receipt",
                    "An insurance policy: the renewal date. Many policies renew and charge automatically, so "
                    "this is the date to shop around or let it run",
                    "A manual: usually no date at all, but it holds the model number, the serial number and "
                    "the filter or part sizes you will want later"])]),
        ("2. Keep the receipt with the warranty", [
            "The receipt is what proves the warranty applies to you. It shows when you bought the item and "
            "that you are the original owner, so the FTC suggests saving it with the warranty itself. If you "
            "bought online, print or download the warranty rather than relying on the seller's page staying "
            "up.",
            "Give each document a name you will recognize months from now. \"Dishwasher warranty, model and "
            "store\" is easy to find in a list; \"scan 0412\" is not."]),
        ("3. Put each date in your calendar ahead of time", [
            "A date only helps if something reminds you before it. Add an all-day event, with an alert, far "
            "enough ahead to act:",
            ("ul", ["Return windows: about three days before the last day. Any earlier and the reminder is "
                    "easy to dismiss and forget",
                    "Warranties: about a month before cover ends, which leaves time to find the receipt and "
                    "start a claim",
                    "Policy renewals: about six weeks before, long enough to get competing quotes back"]),
            "Put the vendor and the exact date from the document in the event's notes, so the reminder "
            "carries what you need."]),
        ("4. Check the date against the paper", [
            "A date copied by hand, or worked out from a purchase date and a length, can be wrong by a day or "
            "a month. Before you act on a reminder, look at the document itself. If the paper is faded or the "
            "date is ambiguous (is 03/04 March or April?), call the company and ask."]),
        ("5. Keep a copy somewhere else", [
            "A drawer can flood or burn with the house around it. Photograph or scan the documents that "
            "matter and keep the copies away from home as well: insurance regulators suggest a workplace, a "
            "safe deposit box, a relative's home or online storage for a home inventory and policy copies, "
            "and the same places suit receipts and warranties."]),
     ]},
    {"slug": "how-long-to-keep-receipts", "kicker": "Paper Trail: free guide",
     "h1": "How long to keep receipts and tax records",
     "title": "How Long to Keep Receipts and Tax Records | Paper Trail",
     "desc": "How long the IRS says to keep tax records (three years for most, longer in some cases), and how "
             "long to keep receipts for warranties, returns and your home.",
     "lede": "There is no single number, because a receipt can do several jobs. It can back up a tax return, "
             "prove a warranty, support a return to the store or document what you spent on your home. Each "
             "job has its own clock, and the receipt should stay until the longest one has run out.",
     "sections": [
        ("Tax records: three years for most returns", [
            "The IRS says to keep the records behind a return until the period of limitations for that return "
            "runs out. For most people that is three years from the date the return was filed, and a return "
            "filed early is treated as filed on its due date. So the records behind a return due in April "
            "2026 should be kept until at least April 2029."]),
        ("When the IRS says to keep them longer", [
            ("ul", ["3 years from filing, or 2 years from the date you paid the tax if that is later, when you "
                    "file a claim for a credit or refund after filing",
                    "6 years if income you should have reported was left off and it is more than 25% of the "
                    "gross income shown on the return",
                    "7 years if you claim a loss from worthless securities or a bad debt deduction",
                    "Indefinitely if you do not file a return, or if a return is fraudulent",
                    "At least 4 years for employment tax records, if you employ someone",
                    "Property records until the period of limitations expires for the year you sell or "
                    "otherwise dispose of the property"])]),
        ("Receipts for things you own", [
            "Outside taxes, the useful rule is to keep a receipt for as long as it can still do something "
            "for you.",
            ("ul", ["Until the return window closes, for anything you might take back",
                    "For the whole warranty, for anything under warranty, together with the warranty itself",
                    "Until the claim is fully settled, if you reported a fault during the warranty: the FTC "
                    "says a defect reported in time that is not properly fixed must still be corrected, even "
                    "after the warranty ends",
                    "For the life of the item, for anything valuable enough to list on an insurance claim"]),
            "Receipts and invoices for work on your home follow the home's own clock, which can run for "
            "decades. That has a page of its own in this guide."]),
        ("Check before you shred", [
            "The IRS adds a caution worth repeating: when records are no longer needed for taxes, check "
            "whether you need them for something else before you throw them out. An insurance company or a "
            "lender may ask you to keep them longer than the IRS does."]),
        ("A once a year clear out", [
            "Pick a day after you file each year. Take out the folder for the oldest tax year whose return "
            "was due more than three years ago, set aside anything that falls under the longer periods above "
            "and anything about property you still own, and shred the rest. Before you do, take out any "
            "receipt that is still covering a warranty or a valuable item, and move it to where you keep "
            "those."]),
     ]},
    {"slug": "home-records-to-keep", "kicker": "Paper Trail: free guide",
     "h1": "What home records to keep, and for how long",
     "title": "What Home Records to Keep, and for How Long | Paper Trail",
     "desc": "The home records worth keeping: purchase and improvement records for taxes, manuals and "
             "warranties, a service history, and an inventory for your insurer.",
     "lede": "A house generates paper for as long as you own it, and some of it matters most on the day you "
             "sell, which may be decades away. Four kinds of record are worth keeping on purpose. The rest can "
             "go once its job is done.",
     "sections": [
        ("1. The purchase and every improvement", [
            "When you sell, the gain is worked out from your home's basis: broadly what you paid, plus certain "
            "settlement fees and closing costs, plus the cost of improvements. Records of those are what "
            "prove it. The IRS says to keep them until three years after the due date of your tax return for "
            "the year you sell the home.",
            "Improvements are work that adds value or extends the home's life. IRS Publication 523 lists "
            "examples:",
            ("ul", ["Additions, such as a bedroom, a deck or a garage",
                    "Systems, such as a heating system, central air conditioning or wiring",
                    "Exterior work, such as a new roof, new siding, or storm windows and doors",
                    "Plumbing, such as a water heater or a septic system",
                    "Interior work, such as a kitchen modernization or new flooring",
                    "Grounds, such as landscaping, a driveway or a fence"]),
            "Routine repairs and upkeep, such as painting or fixing a leak, do not add to basis. Many sellers "
            "owe no tax on the sale, because up to $250,000 of gain ($500,000 for a married couple filing "
            "jointly) can be excluded when the ownership and use tests are met. Keep the records anyway: they "
            "matter most when the gain comes close to that line, and nobody knows the price in advance."]),
        ("2. Equipment: manuals, warranties and model numbers", [
            "For each major piece of equipment, keep the manual, the warranty, the receipt and a note of the "
            "year it was fitted.",
            ("ul", ["Water heater, furnace, air conditioning and any heat pump",
                    "Roof and gutters, with the year they were installed",
                    "Washer and dryer, sump pump, septic system, smoke and carbon monoxide alarms",
                    "The model and serial numbers, and consumable sizes such as the furnace filter, the "
                    "detail you need on the day the manual cannot be found"]),
            "The year matters more than it looks: knowing a water heater went in twelve years ago tells you "
            "to plan for a replacement instead of waiting for a failure."]),
        ("3. A service record: who fixed what, and when", [
            "Keep every invoice for work on the house, and make a running list beside them: the date, what "
            "was done, to which piece of equipment, who did it, their phone number and what it cost. It tells "
            "the next technician what has been tried, it backs up a warranty claim that depends on regular "
            "service, and it is one of the few things a buyer cannot get any other way."]),
        ("4. Insurance: the policy and a home inventory", [
            "Keep the current policy with its renewal date marked, and a home inventory to go with it. "
            "Insurance regulators suggest photographing or filming every room, listing valuable items, keeping "
            "receipts for repairs and new purchases with the inventory, updating it every year and whenever "
            "you buy something new, and storing a copy away from the house."]),
        ("When you sell", [
            "Hand the buyer what belongs with the house: the manuals, any warranties that transfer (the terms "
            "say whether they do), and a copy of the service record. Keep your own purchase and improvement "
            "records, and the closing papers from the sale, for the tax return that reports it."]),
     ]},
    {"slug": "warranty-claim", "kicker": "Paper Trail: free guide",
     "h1": "How to make a warranty claim, and what to keep",
     "title": "How to Make a Warranty Claim, and What to Keep | Paper Trail",
     "desc": "What to keep so a warranty claim goes smoothly, when to report a fault, your rights on "
             "independent repair, and what to do if a claim is refused.",
     "lede": "A warranty is only worth what you can prove. The claims that go smoothly are the ones where the "
             "owner can produce the warranty, the receipt and a clear account of the fault, and reported it "
             "before the cover ran out.",
     "sections": [
        ("Before anything breaks", [
            ("ul", ["Keep the warranty. If you bought online, print or download it",
                    "Keep the receipt with it: it shows the purchase date and that you are the original owner",
                    "Check whether the warranty asks you to return a registration card to qualify for "
                    "service. Some do, so read the terms",
                    "Note the model and serial number, usually on a label on the back or underneath",
                    "Mark the day cover ends in your calendar, about a month early"])]),
        ("Read what it covers", [
            "The FTC's advice is to assume anything a warranty does not list is not covered. Check which parts "
            "and repairs it names, whether it promises a repair, a replacement or a refund, how long it lasts, "
            "and whether misuse or changes to the product are excluded.",
            "An extended warranty or service contract is a separate purchase, not the warranty that came with "
            "the product. It can cover the same repairs over the same period, so compare the two before "
            "paying for one."]),
        ("Report the fault before the cover ends", [
            "Timing matters more than most people realize. The FTC says that if you report a defect during the "
            "warranty period and it is not fixed properly, the company must still correct it, even if the "
            "warranty expires in the meantime. So report a fault as soon as you notice it, in writing if you "
            "can, and keep a copy with the date on it."]),
        ("Independent repair and other brands' parts", [
            "Under the federal Magnuson-Moss Warranty Act, a company cannot void your warranty or deny "
            "coverage just because you used a part made by another company or had the product serviced "
            "somewhere other than an authorized shop. The exceptions are when the company provides those parts "
            "or that service free, or has a waiver from the FTC. It can still refuse to cover damage that the "
            "other part or the other repair actually caused."]),
        ("If the claim is refused", [
            ("ol", ["Contact the seller first",
                    "If that does not settle it, write to the manufacturer at the address in the warranty. "
                    "Send it by certified mail with a return receipt, and keep a copy",
                    "Allow the company to try a repair: it may have the right to fix the product before it "
                    "owes a refund",
                    "If it still is not resolved, report it to the FTC at ReportFraud.ftc.gov and to your "
                    "state attorney general"]),
            "Remember the protection you did not have to sign for. State law usually gives an implied "
            "warranty that a product does what it is supposed to do, even without a written warranty, unless "
            "it was sold \"as is\" where the state allows. In some states an implied warranty lasts up to four "
            "years."]),
     ]},
]

# Every statement the pages make about what Paper Trail does. The four pages'
# sections are general guidance and make no app claims; only CTA does.
CLAIMS = [
    ("Photograph a receipt, warranty or policy (camera, or a chosen photo or PDF)",
     "PaperTrail/lib/capture.web.ts:13"),
    ("Photograph / choose a photo or PDF buttons on Add", "PaperTrail/app/(tabs)/capture.tsx:162"),
    ("Or paste the confirmation email", "PaperTrail/app/(tabs)/capture.tsx:190"),
    ("Pasted email text is read and filed", "PaperTrail/app/(tabs)/capture.tsx:103"),
    ("Reads the vendor, the amount and the dates off the document",
     "PaperTrail/app/(tabs)/capture.tsx:133"),
    ("The date that matters per kind: return window, cover end, renewal",
     "PaperTrail/supabase/functions/extract-document/vocabulary.mjs:17"),
    ("The scan is kept beside the date it was read from",
     "PaperTrail/lib/data.web.ts:71"),
    ("The scan is shown in the Drawer with the record", "PaperTrail/app/(tabs)/drawer.tsx:225"),
    ("A tap puts a date in your own calendar (per document)", "PaperTrail/app/(tabs)/capture.tsx:291"),
    ("A tap puts every date in your calendar (Account)", "PaperTrail/components/Reminders.web.tsx:57"),
    ("Calendar entries are all-day events on the reminder day, with an alarm",
     "PaperTrail/lib/calendar.ts:99"),
    ("Where a date was hard to read it asks before it reminds (confidence floor)",
     "PaperTrail/lib/alerts.ts:66"),
    ("Unconfirmed low-confidence date gets a confirm decision, not a reminder",
     "PaperTrail/lib/alerts.ts:110"),
    ("Needs a look list asks to confirm hard-to-read dates", "PaperTrail/app/(tabs)/shelf.tsx:177"),
    ("No calendar event for an unconfirmed date (same policy)", "PaperTrail/lib/calendar.ts:11"),
    ("Home section keeps the house's equipment", "PaperTrail/app/(tabs)/home.tsx:36"),
    ("Home section builds the upkeep schedule when equipment is added",
     "PaperTrail/app/(tabs)/home.tsx:301"),
    ("Upkeep jobs seeded per equipment kind", "PaperTrail/lib/schedule.ts:93"),
    ("Service record of who fixed what", "PaperTrail/app/(tabs)/home.tsx:329"),
    ("Service record to hand over at sale (download on the web)", "PaperTrail/app/(tabs)/home.tsx:361"),
    ("Handover document contents: equipment, work, schedule, contractors",
     "PaperTrail/lib/handover.ts:35"),
]

SOURCES = [
    # Tax record retention: 3 / 2 / 6 / 7 years, indefinitely, 4 years employment,
    # property records, early return treated as filed on due date, check other
    # purposes (insurer, creditors) before discarding.
    "https://www.irs.gov/businesses/small-businesses-self-employed/how-long-should-i-keep-records",
    # Recordkeeping: keep property records until the period of limitations expires.
    "https://www.irs.gov/taxtopics/tc305",
    # Home basis (settlement fees, closing costs, improvements), improvement
    # examples, repairs vs improvements, $250,000 / $500,000 exclusion, keep
    # records until 3 years after the due date of the return for the year of sale.
    "https://www.irs.gov/publications/p523",
    # Save warranty and receipt (purchase date, original owner), registration card
    # sometimes required, assume unlisted items are not covered, extended warranty
    # is separate, defect reported in period must be corrected, dispute steps,
    # certified mail, ReportFraud.ftc.gov, implied warranties up to four years.
    "https://consumer.ftc.gov/articles/warranties",
    # Magnuson-Moss: cannot void a warranty solely for third-party parts or
    # independent repair; can deny for damage they caused.
    "https://consumer.ftc.gov/consumer-alerts/2022/07/ftc-says-companies-warranty-restrictions-were-illegal",
    "https://www.ftc.gov/news-events/blogs/business-blog/2019/03/nixing-fix-warranties-mag-moss-restrictions-repairs",
    # Home inventory: photos or video of every room, valuables, receipts with the
    # inventory, update yearly and with new items, store a copy at another location.
    "https://content.naic.org/article/what-you-need-know-when-filing-homeowners-claim",
]
