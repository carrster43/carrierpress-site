# Books for One (slug soleledger): written help pages, same shape as
# CANCEL_PAGES in make_app_help.py. Drafted 2026-11-29. Every statement about
# the app is in CLAIMS with its evidence; every rule, figure, date and form
# number is in SOURCES.

HUB_LABEL = "How to pay quarterly estimated taxes, step by step"
HUB_PATH = "/apps/soleledger/help/"
HUB_NAME = "Quarterly estimated taxes"

CTA = ("Books for One keeps a self-employed person's books. Add a receipt or a 1099 as a photo or PDF and it "
       "fills in the entry on its numbered Schedule C line; enter the yearly estimated tax figure from your "
       "preparer or your own return and it splits it across the four federal dates and tracks what you have "
       "paid. Each 1099 is set beside your own ledger, and a Rentals section keeps each rental unit on its "
       "own Schedule E lines.")
CTA_LABEL = "See Books for One"

FINE = ("General information, not tax or legal advice. Rules, thresholds and dates change; check the IRS form "
        "or page named, or a tax professional, for your own situation. Product and company names are their "
        "owners' trademarks. Books for One is made by Carrier Labs LLC and is not affiliated with the IRS. It "
        "applies no tax rule to you and does not file a return.")

KICKER = "Books for One: free guide"

PAGES = [
    {"slug": "", "kicker": KICKER,
     "h1": "How to pay quarterly estimated taxes when you work for yourself",
     "title": "Quarterly Estimated Taxes for the Self-Employed | Books for One",
     "desc": "Who has to pay estimated tax, where the yearly figure comes from, the four due dates (the last "
             "is in January), how to pay, and how a late payment is counted.",
     "lede": "Nobody withholds tax from a freelancer's invoice, so the tax is paid in four installments during "
             "the year instead of all at once in April. The system is simpler than it looks: one yearly figure, "
             "four dates, and a record of what you sent. These are the five steps, all of which you can do by "
             "hand.",
     "sections": [
        ("1. Check whether you need to pay", [
            "The 2026 Form 1040-ES gives the general rule. You must usually pay estimated tax if both of these "
            "are true:",
            ("ul", ["You expect to owe at least $1,000 for the year after subtracting withholding and "
                    "refundable credits",
                    "Your withholding and refundable credits will come to less than the smaller of 90% of this "
                    "year's tax or 100% of last year's tax (last year's return must cover all 12 months)"]),
            "Higher earners use 110% instead of 100%: on the 2026 form that applies when last year's adjusted "
            "gross income was more than $150,000, or $75,000 if married filing separately. Farmers and "
            "fishermen have their own rules.",
            "Remember the second tax. Net earnings from self-employment of $400 or more also carry "
            "self-employment tax for Social Security and Medicare, figured on Schedule SE, and the IRS says "
            "estimated payments can cover it."]),
        ("2. Get one yearly figure from a reliable source", [
            "Everything else follows from the total you plan to pay across the year. There are three common "
            "places to get it:",
            ("ul", ["Your tax preparer, who can work it out from your return and this year's income",
                    "The worksheet in Form 1040-ES, which walks through this year's expected income, "
                    "deductions and self-employment tax",
                    "Last year's return: paying the smaller of 90% of this year's tax or 100% of last year's "
                    "(110% for the higher earners above), on time across the four dates, generally avoids the "
                    "underpayment penalty"]),
            "If your income arrives unevenly, say most of it in the autumn, the annualized income installment "
            "method in Publication 505 can lower the early payments. Using it means filing Form 2210 with "
            "Schedule AI along with your return. Write the yearly figure down, and where it came from."]),
        ("3. Put the four dates in your calendar", [
            "The year is split into four periods of unequal length, and each has its own due date. For the "
            "2026 tax year:",
            ("ul", ["Income from January 1 to March 31: due April 15, 2026",
                    "April 1 to May 31: due June 15, 2026",
                    "June 1 to August 31: due September 15, 2026",
                    "September 1 to December 31: due January 15, 2027"]),
            "The pattern holds every year: April, June, September, and January of the following year. The "
            "January payment is the easiest one to miss, because it belongs to a year that has already ended. "
            "When a due date falls on a Saturday, Sunday or legal holiday, a payment on the next business day "
            "is on time.",
            "One option for the last payment: you can skip the January 15, 2027 payment if you file your 2026 "
            "return by February 1, 2027 and pay the whole balance with it."]),
        ("4. Pay, and keep proof of every payment", [
            "The IRS takes estimated payments several ways:",
            ("ul", ["Your IRS Online Account, which also shows your payment history",
                    "IRS Direct Pay, from a checking or savings account, at no cost",
                    "EFTPS, with no fee, once you have enrolled",
                    "A debit card, credit card or digital wallet, through a processor that charges a fee",
                    "A check or money order payable to United States Treasury, mailed with that quarter's "
                    "Form 1040-ES voucher, with \"2026 Form 1040-ES\" and your Social Security number written "
                    "on it"]),
            "For each payment keep the date, the amount, and the confirmation number or check number. Form "
            "1040-ES has a small record table for exactly this. You will need the total when you file, and the "
            "dates if a penalty notice ever asks."]),
        ("5. Know how a late or short payment is counted", [
            "Payments are not tagged to the quarter you had in mind. The Form 2210 instructions say payments "
            "are applied first to any underpayment on an earlier installment. So if you missed April and then "
            "paid in June, the June money covers April first, and June is still short. Catching up on the "
            "earliest missed date is the way back to even.",
            "Estimated tax to your state is a separate payment with its own rules and, in some states, its "
            "own dates. Your state's tax agency publishes them."]),
     ]},

    {"slug": "schedule-c-records", "kicker": KICKER,
     "h1": "What records to keep for Schedule C, and for how long",
     "title": "What Records to Keep for Schedule C, and for How Long",
     "desc": "What a receipt needs to show, which costs need more than a receipt, how to sort costs onto "
             "Schedule C lines as you go, and how long the IRS says to keep it.",
     "lede": "Good records do two jobs. They make the return quick to prepare, because every figure already "
             "has a home, and they answer the question an examiner would ask about any line. Neither job needs "
             "special software, only a habit and a few rules about what to keep.",
     "sections": [
        ("What a good record shows", [
            "The IRS says a supporting document should identify the payee, the amount paid, proof of payment, "
            "the date, and a description of what was bought that shows it was for the business. One piece of "
            "paper often cannot do all of that, so keep them in pairs:",
            ("ul", ["The receipt or invoice, which says what was bought",
                    "The card or bank statement line, which proves it was paid",
                    "A few words of your own on what it was for, written when you still remember"])]),
        ("Income needs records too", [
            "Keep your invoices, deposit records, receipt books, and every 1099 you receive. Income is "
            "reportable whether or not a form arrives, so your own record of what came in is the one that "
            "counts, and the forms are something to check it against.",
            "A separate bank account for the business, which the IRS recommends in Publication 334, makes "
            "both halves easier: everything in it is business, and the statement is already a ledger."]),
        ("Sort each cost onto its Schedule C line as you go", [
            "Schedule C, Part II, has a numbered line for each kind of expense. Sorting as you go turns tax "
            "season into adding up. Lines a freelancer often uses:",
            ("ul", ["Line 8, advertising",
                    "Line 10, commissions and fees",
                    "Line 11, contract labor, for people you paid to do work",
                    "Line 17, legal and professional services",
                    "Line 18, office expense",
                    "Line 22, supplies",
                    "Lines 24a and 24b, travel and deductible meals"]),
            "If you are not sure where something goes, leave it marked as unsure rather than guessing. An "
            "open question is easy to settle with a preparer; a cost on the wrong line is harder to spot."]),
        ("Four kinds of cost that need more than a receipt", [
            ("ul", ["Anything used partly for personal life: a phone, a laptop, internet service. Publication "
                    "334 says to separate the personal part from the business part, so note the business "
                    "share and how you arrived at it.",
                    "Equipment that will last: property expected to last more than a year is generally "
                    "depreciated rather than deducted at once, though elections such as section 179 can "
                    "change that. Keep the purchase invoice and the date you started using it, and ask your "
                    "preparer which way to treat it.",
                    "Meals: business meals are generally 50% deductible. Record the full amount, who was "
                    "there and the business reason; the percentage is applied on the return.",
                    "Car use: a mileage log with the date, destination, business purpose and miles of each "
                    "trip, plus the total miles for the year. Commuting between home and a regular workplace "
                    "is not deductible. Publication 463 says a record made at or near the time is worth more "
                    "than one written later."])]),
        ("How long to keep it", [
            "The IRS periods, from its page on keeping records:",
            ("ul", ["3 years in most cases",
                    "6 years if you left out income that was more than 25% of the gross income on the return",
                    "7 years for a claim of a loss from worthless securities or a bad debt deduction",
                    "Indefinitely if a return was never filed",
                    "At least 4 years for employment tax records, if you have employees",
                    "Records for property, such as equipment, until the limitation period ends for the year "
                    "you dispose of it"]),
            "A scanned copy kept somewhere backed up is easier to keep for six years than a shoebox."]),
     ]},

    {"slug": "1099-does-not-match", "kicker": KICKER,
     "h1": "Your 1099 does not match your records? How to check it",
     "title": "1099 Does Not Match Your Income? How to Check It",
     "desc": "Why a 1099-NEC or 1099-K often shows a different total from what you received, which gaps are "
             "normal, and how to get a wrong form corrected.",
     "lede": "A 1099 is the payer's account of what they paid you, and it is often a little different from "
             "yours. Most gaps have an ordinary explanation. The one worth catching is a form that says you "
             "earned more than you did, because left alone it means paying tax on money you never received.",
     "sections": [
        ("1. Total what each payer actually paid you", [
            "For each form, add up the payments from that payer in your own records for the same calendar "
            "year. Use the date the money was paid, and the name exactly as it appears on the form, since a "
            "business may report under a legal name you have never seen on an invoice. Then put the two "
            "figures side by side."]),
        ("2. If the form says more than you received", [
            "Work through the usual causes:",
            ("ul", ["Fees. The gross amount on a 1099-K is not reduced for fees, refunds, credits, shipping or "
                    "discounts. Your records of those are what let you account for the difference, and fees you "
                    "paid to do the work are generally a business expense.",
                    "Timing. A payment sent at the end of December can reach your account in January, so the "
                    "payer's year and yours can differ by a payment. Ask your preparer how to treat it.",
                    "The same work on two forms. Card and payment app payments are meant to be reported on a "
                    "1099-K, not on a 1099-NEC, according to the IRS instructions for those forms. If a "
                    "client sent a 1099-NEC for work they paid through an app that also sent a 1099-K, the "
                    "same dollars appear twice, and one of the forms needs correcting.",
                    "A plain mistake: a wrong amount, a payment that was not yours, or a duplicate form."])]),
        ("3. If you received more than the form says", [
            "That is usually fine. Income is reportable whether or not a form arrives, and payers only have to "
            "send one above a threshold:",
            ("ul", ["Form 1099-NEC: $600 for payments made before 2026, $2,000 for payments made in 2026, "
                    "adjusted for inflation after that",
                    "Form 1099-K from a payment app or online marketplace: when payments exceed $20,000 across "
                    "more than 200 transactions, though they may send one below that, and some states set a "
                    "lower threshold. Card processors report with no threshold."]),
            "So a missing form is rarely something to chase. The income still goes on the return."]),
        ("4. Get a wrong form corrected", [
            "Contact the payer named as the filer on the form and ask for a corrected one; for a 1099-K, the "
            "IRS says plainly that it cannot correct the form for you. Payers have to send a 1099-NEC by "
            "January 31, so a missing or wrong one is worth raising in early February.",
            "If a correction does not come in time, the IRS advises not delaying your return. Keep the original "
            "form, the corrected one if it comes, and your emails with the payer, along with the records that "
            "show what you actually received."]),
     ]},

    {"slug": "landlord-records", "kicker": KICKER,
     "h1": "Record keeping for a small landlord, one unit at a time",
     "title": "Record Keeping for Small Landlords: Schedule E Basics",
     "desc": "How to keep rental records by property for Schedule E: what counts as rent, how deposits work, "
             "repair or improvement, and the papers worth keeping for years.",
     "lede": "One rental, or a duplex and the apartment over the garage, is a small business with its own "
             "form. Schedule E asks for each property separately, so the simplest system is the one that "
             "keeps each unit apart from the start.",
     "sections": [
        ("Keep each property apart", [
            "Schedule E, Part I, has a column for each property, A, B and C, with the rent and every expense "
            "listed by line for each one. Keep the records the same way: a folder or a ledger for each unit, "
            "and rental money kept apart from any freelance or business income, which goes on a different "
            "schedule."]),
        ("What counts as rent", [
            ("ul", ["Rent received in the year, on Schedule E line 3",
                    "Advance rent, such as last month's rent paid at signing, in the year you receive it, "
                    "whatever period it covers",
                    "Bills the tenant pays on your behalf, which Publication 527 treats as rent (and which may "
                    "also be a deductible expense)",
                    "A security deposit is not income when you receive it if you plan to return it. The part "
                    "you keep, for example when a tenant breaks the lease, is income in the year you keep it. "
                    "A deposit that is to be used as the final month's rent is advance rent."]),
            "Write down each lease's tenant, dates, monthly rent and deposit held, so the deposit is never "
            "mistaken for rent."]),
        ("Repair, or improvement?", [
            "This is the question that matters most in a landlord's records. A repair keeps the property in "
            "the condition it was in, and is generally deducted in the year paid. An improvement is "
            "capitalized: Publication 527 calls an expense an improvement when it results in a betterment to "
            "the property, restores it, or adapts it to a new use. Improvements are depreciated instead, and "
            "a residential rental building is generally depreciated over 27.5 years.",
            "Fixing a broken window is usually a repair; replacing every window may not be. Keep the "
            "contractor's invoice with a note on what was wrong and what was done, and take the borderline "
            "ones to your preparer. Improvement costs stay in the records for as long as you own the "
            "property, because they matter again when you sell."]),
        ("The papers worth keeping", [
            ("ul", ["The lease for each unit, and any renewals",
                    "A record of rent received, by unit and month",
                    "Receipts and invoices for every expense, marked with the unit they belong to",
                    "Mortgage statements: the Schedule E line is for mortgage interest, so keep the statement "
                    "that separates interest from principal",
                    "Property tax bills and insurance declarations",
                    "A mileage log for trips to the property, kept to the rules in Publication 463",
                    "The closing statement from the purchase, kept until the limitation period ends for the "
                    "year you sell"])]),
     ]},
]

CLAIMS = [
    ("Add a receipt or a 1099 as a photo or PDF and it fills in the entry",
     "SoleLedger/app/(tabs)/add.tsx:204-208; SoleLedger/app/(tabs)/add.tsx:161-189; SoleLedger/lib/data.web.ts:125-155"),
    ("The entry is put on its numbered Schedule C line",
     "SoleLedger/app/(tabs)/add.tsx:305-311; SoleLedger/lib/scheduleC.ts:23-41"),
    ("Entries can also be typed by hand (implied by 'fills in the entry'; not stated separately)",
     "SoleLedger/app/(tabs)/add.tsx:236-242; SoleLedger/components/HandEntry.tsx:40-49"),
    ("You enter the yearly estimated tax figure from your preparer or your own return; the app does not work it out",
     "SoleLedger/app/(tabs)/quarterly.tsx:226-235; SoleLedger/lib/quarterly.ts:145-158"),
    ("It splits the figure across the four federal dates",
     "SoleLedger/lib/quarterly.ts:160-165; SoleLedger/lib/quarterly.ts:69-76"),
    ("It tracks what you have paid (payments logged against the year)",
     "SoleLedger/app/(tabs)/quarterly.tsx:146-155; SoleLedger/app/(tabs)/quarterly.tsx:377-407; SoleLedger/lib/quarterly.ts:184-219"),
    ("Each 1099 is set beside your own ledger (form amount, ledger total, difference)",
     "SoleLedger/lib/reconcile.ts:60-94; SoleLedger/app/(tabs)/year.tsx:359-404"),
    ("A Rentals section keeps each rental unit on its own Schedule E lines",
     "SoleLedger/app/(tabs)/rentals.tsx:117-122; SoleLedger/lib/rentals.ts:193-237; SoleLedger/components/rentals/UnitCard.tsx:67-77"),
    ("It applies no tax rule to you (FINE)",
     "SoleLedger/lib/quarterly.ts:26-36; SoleLedger/lib/links.ts:45-51"),
    ("It does not file a return (FINE)",
     "SoleLedger/lib/links.ts:45-51 ('it does not file')"),
]

SOURCES = [
    # Who must pay, 90/100/110%, $150,000/$75,000, 2026 due dates, Feb 1 2027 option,
    # weekend/holiday rule, payment methods, voucher and check wording, record table,
    # annualized method with Form 2210 Schedule AI, farming and fishing rules.
    "https://www.irs.gov/forms-pubs/about-form-1040-es",
    "https://www.irs.gov/pub/irs-pdf/f1040es.pdf",
    # Payment periods and due dates; next business day rule; Pub 505 January exception.
    "https://www.irs.gov/faqs/estimated-tax/individuals/individuals-2",
    # 90% / 100% penalty test, $1,000 rule, annualized method.
    "https://www.irs.gov/taxtopics/tc306",
    # Payments applied first to underpayment on an earlier installment.
    "https://www.irs.gov/instructions/i2210",
    # Self-employment tax 15.3%, $400 threshold, Schedule SE, estimated payments cover it.
    "https://www.irs.gov/businesses/small-businesses-self-employed/self-employment-tax-social-security-and-medicare-taxes",
    # What supporting documents should show; gross receipts and expense documents.
    "https://www.irs.gov/businesses/small-businesses-self-employed/what-kind-of-records-should-i-keep",
    # Retention: 3, 6, 7 years, indefinitely, employment tax 4 years, property records.
    "https://www.irs.gov/businesses/small-businesses-self-employed/how-long-should-i-keep-records",
    # Schedule C use; partly business, partly personal; separate business bank account.
    "https://www.irs.gov/publications/p334",
    # Schedule C Part II line numbers (8, 10, 11, 17, 18, 22, 24a, 24b), 2026 form.
    "https://www.irs.gov/pub/irs-pdf/f1040sc.pdf",
    # Depreciable property expected to last more than one year; section 179 election.
    "https://www.irs.gov/taxtopics/tc704",
    # Meals generally 50%; car records (mileage each use, total miles, date, destination,
    # purpose); records made at or near the time; commuting not deductible.
    "https://www.irs.gov/publications/p463",
    # 1099-NEC threshold: $600 before 2026, $2,000 in 2026, inflation-adjusted after.
    "https://www.irs.gov/businesses/small-businesses-self-employed/am-i-required-to-file-a-form-1099-or-other-information-return",
    # Card and third party network payments reported on 1099-K, not 1099-NEC/MISC;
    # furnish 1099-NEC by January 31.
    "https://www.irs.gov/instructions/i1099mec",
    # 1099-K: $20,000 and more than 200 transactions for apps and marketplaces, card
    # processors no threshold, may get one below, report all income without a form.
    "https://www.irs.gov/businesses/understanding-your-form-1099-k",
    "https://www.irs.gov/newsroom/form-1099-k-faqs-general-information",
    # 1099-K gross not reduced for fees, refunds, etc.; contact filer for correction; IRS
    # cannot correct; do not delay filing; keep forms and correspondence.
    "https://www.irs.gov/businesses/what-to-do-with-form-1099-k",
    # Advance rent, security deposits, tenant-paid expenses, improvements (betterment,
    # restoration, adaptation), 27.5 years GDS, keep improvement records.
    "https://www.irs.gov/publications/p527",
    # Schedule E Part I: properties A, B, C; line 3 rents, line 12 mortgage interest,
    # line 14 repairs, line 18 depreciation (2025 form).
    "https://www.irs.gov/pub/irs-pdf/f1040se.pdf",
]
