# Trade Desk help pages, drafted 2026-11-29 for make_app_help.py (_guide shape).
# Every statement about what the app does is listed in CLAIMS with the line
# that does it. Legal and tax points are checked against SOURCES.
# No em or en dashes anywhere in this file.

HUB_LABEL = "How to write a contractor invoice, step by step"
HUB_PATH = "/apps/tradedesk/help/"
HUB_NAME = "Write a contractor invoice"

CTA = ("Trade Desk keeps every job in one place: its lines and tax totalled in whole cents, a numbered "
       "invoice raised from the job, the scope and the change orders your customer signs by typing their "
       "name, and a dated record of who decided what. It runs in your browser, from the van or the kitchen "
       "table.")
CTA_LABEL = "See Trade Desk"

FINE = ("Trade Desk is made by Carrier Labs LLC. This guide is general information, not legal or tax advice. "
        "Contract, lien, sales tax and electronic signature rules vary by state, so check the rules where "
        "you work, or ask a professional about your own situation.")

PAGES = [
    {"slug": "", "kicker": "Trade Desk: free guide",
     "h1": "How to write a contractor invoice",
     "title": "How to Write a Contractor Invoice, Step by Step | Trade Desk",
     "desc": "What goes on a contractor invoice, how to number it, how to work out sales tax, and how to "
             "keep track of what you are owed, in steps you can do by hand.",
     "lede": "An invoice is the last document on a job and the one a customer reads most closely. A clear one "
             "answers every question before it is asked, and it doubles as your record at tax time. Here is "
             "what goes on it and how to put one together by hand.",
     "sections": [
        ("1. What every contractor invoice needs", [
            ("ul", ["Your business name and how to reach you: phone, email, mailing address, and your license "
                    "number if you hold one",
                    "The word Invoice and a number from your own sequence",
                    "The date you issued it and the date payment is due",
                    "The customer's name, and the job address or a job title they will recognize",
                    "One line for each piece of work or material: what it was, how many, the price each, "
                    "and the amount",
                    "The subtotal, the sales tax where it applies, and the total",
                    "Any deposit or payment already received, and the balance still due",
                    "How to pay you: who checks are made out to, your transfer details, whatever you take"]),
            "Write the due date as a date (Due December 14) rather than as terms (Net 14). A customer can "
            "put a date in a calendar."]),
        ("2. Number every invoice, and never reuse a number", [
            "Use one sequence and count up. If an invoice turns out to be wrong after it has gone out, do "
            "not edit it and send it again under the same number. Mark it void, keep the voided copy, and "
            "issue a fresh invoice with the next number. A gap with a voided invoice behind it explains "
            "itself; two different invoices with the same number do not.",
            "Moving from a paper invoice book? Carry on from your last number rather than starting again at "
            "1, so your records read as one unbroken series."]),
        ("3. Write lines a customer can check", [
            ("ul", ["Show labor as hours and a rate (6.5 hours at $95.00) rather than one lump sum",
                    "Name materials the way the box or the supplier's receipt names them",
                    "Put each agreed change on its own line, so the customer sees the original price and "
                    "every addition they signed for",
                    "Keep a line for haul away, permits or trip charges if you charge for them, so nothing "
                    "appears only in the total"])]),
        ("4. Work out sales tax once, on the taxable total", [
            "Which of your lines are taxable, and at what rate, is set by your state and sometimes your county "
            "or city. Tax laws vary by location, so check with your state's tax authority before you decide.",
            "Then add up the taxable lines and multiply that subtotal by the rate once, rounding to the cent. "
            "On $1,238.00 of taxable lines at 8.25%, the tax is $102.135, which rounds to $102.14. Taxing each "
            "line separately and adding the results can land a few cents away from what the customer works "
            "out from the subtotal, and a few cents is enough to get an invoice questioned.",
            "If you work across county or city lines, note the rate on each job as you quote it, so a quote "
            "you gave last month keeps the rate it was given at."]),
        ("5. Send it the day the work is done, then follow it", [
            "An invoice sent the same day arrives while the work is fresh in the customer's mind. Keep a list "
            "of every invoice that is out, what is still owed on each, and how many days past due it is. "
            "When money comes in, write it against the invoice with the date and how it was paid, whether "
            "it settles the whole balance or part of it.",
            "Keep a copy of every invoice you send, voided ones included. The IRS names invoices among the "
            "supporting documents that show the amounts and sources of a business's gross receipts."]),
     ]},
    {"slug": "change-orders", "kicker": "Trade Desk: free guide",
     "h1": "What goes in a change order, and how to get it signed",
     "title": "What Goes in a Change Order, and How to Get It Signed",
     "desc": "What a change order is, what to write on one, how to check it against the scope, and why the "
             "customer's yes should come before the extra work starts.",
     "lede": "Most job disputes are not about the work that was promised. They are about the work that was "
             "added on a Tuesday, agreed out loud and never written down. A change order turns \"while you're "
             "here, could you also\" into a price both of you agreed to before the work was done.",
     "sections": [
        ("What a change order is", [
            "The Federal Trade Commission describes a change order as a written authorization to the "
            "contractor to make a change or addition to the work in the original contract, one that can "
            "affect the cost and the schedule. It sits beside the original agreement. It does not replace "
            "it, and the original price stays what it was."]),
        ("What to put on one", [
            ("ul", ["The job it belongs to, and the date",
                    "What the customer asked for, in their own words if you can, written down when they "
                    "asked",
                    "What changes, in plain language: what you will add, remove or do differently",
                    "Each added cost as its own line, and the total",
                    "How many days it adds to the schedule, if any",
                    "The customer's signature or typed name, and the date they agreed"]),
            "Keep it short. A change order that reads like a single clear sentence and a price is signed "
            "quickly; one padded with apologies reads like a bigger ask than it is."]),
        ("Check the scope before you price it", [
            "Some requests are already in the job. If the scope the customer signed includes the work, say "
            "so and charge nothing: billing twice for work already sold costs more trust than one missed "
            "charge ever earns. If the scope lists the work as not included, that line is your reason for "
            "the change order, and the conversation is short."]),
        ("Get the yes before you do the work", [
            "Agree the price before you start the extra work. A signature asked for afterwards is a "
            "negotiation; a signature given beforehand is a record.",
            "Federal law says a signature or contract may not be denied legal effect solely because it is "
            "electronic, so a typed name and a date can serve as a signature. Contract requirements still "
            "vary by state, and some states set their own rules for home improvement work, so check the "
            "rules where you work."]),
        ("Then put it on the bill, or keep the no", [
            "A signed change order goes on the invoice as its own lines. If the invoice for the job has "
            "already gone out, leave it as it was sent and bill the change separately: rewriting a document "
            "the customer may already be paying from causes more trouble than it saves.",
            "If the customer says no, keep the declined change order too. The record that a change was "
            "offered, priced and turned down is worth having if the question comes back."]),
     ]},
    {"slug": "scope-of-work", "kicker": "Trade Desk: free guide",
     "h1": "How to write a scope of work for a small job",
     "title": "How to Write a Scope of Work for a Small Job | Trade Desk",
     "desc": "The four parts of a scope of work for a small trade job: what is included, what is not, what "
             "the price assumes, and the timeline and payment terms.",
     "lede": "A scope of work is a short page that says what the price covers. On a small job it is often the "
             "only written agreement there is, and the part that matters most is the part people leave out: "
             "what is not included.",
     "sections": [
        ("The four parts of a scope", [
            ("ul", ["Included: each piece of work you will do, and the materials you will supply, named by "
                    "brand, model and size where it matters",
                    "Not included: the things a customer might reasonably assume are part of it, such as "
                    "patching and painting after, hauling the old unit away, or the permit",
                    "This price assumes: the conditions the price depends on, such as clear access, the "
                    "existing wiring or plumbing being sound, or the customer supplying the fixtures",
                    "Timeline and payment: the expected start and finish, and when each payment is due"]),
            "The FTC's advice to homeowners asks for the same things in a written contract: what the "
            "contractor will and will not do, a list of materials, start and completion dates, and every "
            "promise made in conversation."]),
        ("Write the exclusions first", [
            "Scope arguments are rarely about what was promised. They are about what was never mentioned. "
            "Before you write what you will do, list what a reasonable customer might expect that you are not "
            "doing. Clean up and trash hauling are the classic examples; so is the drywall you open to reach "
            "a pipe. Every exclusion you write now is a change order you can raise later without an "
            "argument."]),
        ("Put what was said into words", [
            "Anything you promised while walking the job belongs on the page: the brand you said you would "
            "use, the day you said you could start, the old fixture you said you would leave in the garage. "
            "A promise that lives only in a conversation is remembered differently by each of you."]),
        ("Have the customer sign the version they read", [
            "Ask the customer to sign or type their name with the date, and keep that exact version. If "
            "you change the wording before they sign, it is a new version, and the signature should go on the "
            "new one. Once it is signed, leave it alone: changes after signing are what change orders are "
            "for.",
            "If a customer signs at their own home, the FTC's Cooling-Off Rule may give them three days to "
            "cancel and require you to tell them so in writing. It has narrow exceptions, such as a genuine "
            "emergency repair where the customer waives the right in a signed, dated statement of their own, "
            "and states add rules of their own, so check what applies to your work."]),
     ]},
    {"slug": "job-records", "kicker": "Trade Desk: free guide",
     "h1": "How to keep job records as a one-person trade business",
     "title": "How to Keep Job Records for a One-Person Trade Business",
     "desc": "What to keep for every trade job, how to log decisions so they hold up later, a weekly update "
             "customers can check, and how long the IRS says to keep records.",
     "lede": "Good job records are not a filing cabinet. They are the answer to three questions you will be "
             "asked one day: what did we agree, what did you charge, and were you paid. Here is what to keep, "
             "and a way to keep it that takes minutes a week.",
     "sections": [
        ("What to keep for every job", [
            ("ul", ["The scope of work, as signed",
                    "Every change order, signed or declined",
                    "Every invoice, voided ones included",
                    "Every payment received, with the date and how it was paid",
                    "Receipts for the materials you bought for the job",
                    "A dated log of decisions and promises made along the way"]),
            "The FTC tells homeowners to keep the same file from their side: the contract, the change orders, "
            "the correspondence, a record of payments, and a log of calls and conversations. When both of "
            "you keep one, yours should be the more complete."]),
        ("Log decisions the day they are made", [
            "For each decision, write what was decided, who decided it, how they said it (in person, on the "
            "phone, by text, by email or in writing), and the day. Note what it moved: the price, the "
            "number of days, anything else. Note which version of the plan was in force when it was made.",
            "Never rewrite an entry. If one is wrong, cross it through with the reason and write the right "
            "one beneath it. A log that has never been edited is one both sides can rely on, and the crossed "
            "out entry shows you were honest about the mistake.",
            "Promises belong in the same log: \"tile choice from the customer by Friday\". Mark each one kept "
            "when it is, so you can see at a glance what you are still waiting on."]),
        ("Send a short update every week", [
            ("ul", ["What was decided this week, with the day and who decided it",
                    "Any changes signed, with the amount",
                    "What was done as promised",
                    "What you are still waiting on, and from whom",
                    "Where the job stands and what the price is now"]),
            "End it by asking the customer to reply if anything is not how they remember it. A customer who "
            "has read the record every Friday has had every chance to correct it, and a correction in week "
            "two is far easier than one in week six."]),
        ("How long to keep them", [
            ("ul", ["Three years from when you filed the return, in most cases",
                    "Six years if you left out income of more than 25% of the gross income on the return",
                    "Seven years if you claim a deduction for a bad debt",
                    "At least four years for employment tax records, if you have employees"]),
            "Those are the IRS periods for tax records. Contract and lien deadlines are set by state law and "
            "are separate, so keep a job's file for as long as either could matter."]),
        ("Keep a second copy somewhere else", [
            "A record kept in one place is one spilled coffee, one lost phone or one cleared browser away "
            "from gone. Once a week, make a copy and put it somewhere other than the device you work on."]),
     ]},
]

CLAIMS = [
    # CTA
    ("Lines and tax are totalled in whole cents",
     "TradeDesk/lib/money.ts:11-20"),
    ("(not claimed) Tax is worked once on the taxable subtotal, not line by line",
     "TradeDesk/lib/money.ts:79-105"),
    ("A numbered invoice is raised from the job, copying its lines and amounts as they stand",
     "TradeDesk/lib/localInvoices.ts:83-136"),
    ("The scope is signed by the customer typing their name, recorded with the date and the version",
     "TradeDesk/lib/scope.ts:146-150; TradeDesk/lib/scopeStore.ts:112-119; TradeDesk/components/JobScope.tsx:102-115"),
    ("Change orders are signed by the customer typing their name",
     "TradeDesk/lib/scopeStore.ts:196-205; TradeDesk/components/JobScope.tsx:554"),
    ("A dated record of who decided what on each job (what, who, how, day)",
     "TradeDesk/lib/decisions.ts:42-65; TradeDesk/lib/decisionStore.ts:32-64; TradeDesk/app/job/[id].tsx:302"),
    ("It runs in your browser (web build, jobs kept in the browser)",
     "TradeDesk/lib/localSettings.ts:3-11; TradeDesk/README.md:26-28"),
    # Nothing in PAGES claims app behaviour; the CTA box is the only app copy on each page.
    # The following behaviour exists and informed the guidance, but is NOT claimed on the pages:
    ("(not claimed) Invoices number on issue, a voided invoice keeps its number, and the start number can be set once",
     "TradeDesk/lib/localInvoices.ts:56-79, 202-219; TradeDesk/app/(tabs)/account.web.tsx:263"),
    ("(not claimed) Due date is fixed at 14 days after issue",
     "TradeDesk/lib/localInvoices.ts:28, 113"),
    ("(not claimed) Payment instructions print on every invoice; payments recorded in part or full",
     "TradeDesk/lib/invoiceDocument.ts:66, 99-102; TradeDesk/lib/localInvoices.ts:227-241"),
    ("(not claimed) Money screen: owed to you, came in this month, days late",
     "TradeDesk/app/(tabs)/money.tsx:84, 89, 130"),
    ("(not claimed) Change order drafted from the request, or marked already covered with no charge",
     "TradeDesk/lib/scope.ts:57-82; TradeDesk/lib/drafting.ts:60-77; TradeDesk/components/JobScope.tsx:438"),
    ("(not claimed) A signed change order goes onto a draft invoice once; an invoice that has gone out is left as sent",
     "TradeDesk/lib/scope.ts:166-179; TradeDesk/lib/scopeStore.ts:223-258"),
    ("(not claimed) Declined change orders stay on the record",
     "TradeDesk/lib/scopeStore.ts:207-212; TradeDesk/components/JobScope.tsx:561"),
    ("(not claimed) Scope has Included / Not included / This price assumes / timeline / payment",
     "TradeDesk/lib/types.ts:90-97; TradeDesk/lib/scope.ts:199-211"),
    ("(not claimed) Each scope draft is a new version and a signed scope is never overwritten",
     "TradeDesk/lib/scopeStore.ts:89-103"),
    ("(not claimed) Decision entries are never edited, only struck with a reason; promises marked kept once",
     "TradeDesk/lib/decisionStore.ts:12-15, 71-101"),
    ("(not claimed) Weekly update: Decided, Changes signed, Done as promised, Still waiting on, price now, reply if wrong",
     "TradeDesk/lib/decisions.ts:301-378; TradeDesk/components/Decisions.web.tsx:131-144"),
    ("(not claimed) Download a copy of everything as the backup",
     "TradeDesk/lib/backup.ts:4-20; TradeDesk/app/(tabs)/account.web.tsx:291-300"),
]

SOURCES = [
    # Invoices as supporting documents for gross receipts
    "https://www.irs.gov/businesses/small-businesses-self-employed/what-kind-of-records-should-i-keep",
    # 3 / 6 (25%) / 7 (bad debt) / 4 (employment tax) year periods
    "https://www.irs.gov/businesses/small-businesses-self-employed/how-long-should-i-keep-records",
    # "Tax laws vary by location and business structure"; check your state tax authority
    "https://www.sba.gov/business-guide/manage-your-business/pay-taxes",
    # FTC Hiring a Contractor (change order definition, contract contents, keep records, contract
    # requirements vary by state, mechanic's lien laws vary by state)
    "https://www.govinfo.gov/content/pkg/GOVPUB-FT-PURL-gpo73201/pdf/GOVPUB-FT-PURL-gpo73201.pdf",
    "https://consumer.ftc.gov/articles/how-avoid-home-improvement-scam",
    # Cooling-Off Rule: 3 days, written notice, exceptions incl. repairs the buyer asked for
    "https://consumer.ftc.gov/articles/buyers-remorse-ftcs-cooling-rule-may-help",
    # ESIGN Act, 15 U.S.C. 7001(a): not denied legal effect solely because electronic
    "https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap96-subchapI-sec7001.htm",
]
