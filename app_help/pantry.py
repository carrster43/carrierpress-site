# Pantry help pages, drafted 2026-11-29 for make_app_help.py (same shape as
# CANCEL_PAGES). Every statement about what Pantry does is listed in CLAIMS with
# its evidence. Every food safety or date label point is from SOURCES.
# Nothing here says anything is free, and no other app is named.

HUB_LABEL = "How to keep track of food expiration dates at home"
HUB_PATH = "/apps/pantry/help/"
HUB_NAME = "Track food dates at home"

CTA = ("Pantry keeps this list for you. Type one line, such as milk fridge 7, or photograph a grocery "
       "receipt, and everything in the house sorts by what needs using first, with the undated things at "
       "the bottom. Its Tonight screen starts from what to use first.")
CTA_LABEL = "See Pantry"

FINE = ("Food safety points on these pages follow USDA and FDA consumer guidance. For any food, follow its "
        "label and USDA and FDA guidance, and when in doubt, throw it out. Dates Pantry takes from a receipt "
        "are typical shelf life for that kind of food, not the date on the package. Brand and store names are "
        "their owners' trademarks. Pantry is made by Carrier Labs LLC and is not affiliated with the USDA, the "
        "FDA or any store.")

PAGES = [
    {"slug": "", "kicker": "Pantry: free guide",
     "h1": "How to keep track of food expiration dates at home",
     "title": "How to Keep Track of Food Expiration Dates at Home | Pantry",
     "desc": "A simple way to track every date in your fridge, freezer and cupboard by hand, sorted so the "
             "food that needs eating first is always at the top.",
     "lede": "The date that matters is rarely where you can see it. It is on the bottom of a yogurt, behind "
             "the milk, or nowhere at all on Sunday's leftovers. This is a method you can keep by hand: one "
             "list, sorted by what needs eating first, checked twice a week.",
     "sections": [
        ("1. Take stock, one place at a time", [
            "Start with the fridge, then the freezer, then the cupboard. For each thing, write three facts on "
            "one line: what it is, where it lives, and its date.",
            ("ul", ["Fridge first, because that is where dates are shortest",
                    "Freezer next: anything without a label, write what you think it is and roughly when it "
                    "went in",
                    "Cupboard last: rice, flour and tins go on the list too, even with no date worth noting. "
                    "Put them at the bottom rather than leaving them off, or the list stops matching the "
                    "kitchen"])]),
        ("2. Give every perishable a date", [
            "Use the printed date where there is one. Where there is none, use a storage chart. These are "
            "the FDA's refrigerator times for some everyday foods:",
            ("ul", ["Leftover cooked meat and meat dishes: 3 to 4 days",
                    "Raw ground meat, and raw chicken or turkey: 1 to 2 days",
                    "Raw steaks, chops and roasts: 3 to 5 days",
                    "Opened lunch meat: 3 to 5 days",
                    "Eggs in the shell: 3 to 5 weeks"]),
            "For your own leftovers, write the day you cooked them on the container, then add the days. A "
            "strip of tape and a marker is enough."]),
        ("3. Sort by days left, not by day bought", [
            "A list in the order you bought things hides the problem. Spinach bought this morning can go off "
            "before cheese bought last week. Rewrite the list, or number it, so the thing with the fewest "
            "days left is on the top line. That line is tonight's dinner, or tomorrow's lunch."]),
        ("4. Give the soonest things their own spot", [
            "The FDA suggests a designated space in your fridge for foods you think will go bad within a few "
            "days. A front shelf or one clear bin works. When something reaches the top of your list, move it "
            "there, so it is the first thing you see when the door opens."]),
        ("5. Check the list twice a week", [
            "Look at it before you shop, so you do not buy what you already have, and before you plan dinner, "
            "so the meal starts from the top of the list. Cross each thing off as it is eaten or thrown away. "
            "Mark which, too: after a month, the thrown away column tells you what to buy less of."]),
        ("Keep it safe while you track it", [
            ("ul", ["Keep the fridge at 40 °F or below and the freezer at 0 °F or below. A fridge "
                    "thermometer tells you for sure",
                    "Do not leave perishable food out more than two hours, or one hour when it is above "
                    "90 °F",
                    "Anything obviously spoiled (abnormally soft, discolored, moldy or with a strong "
                    "unpleasant smell) goes in the bin, whatever its date says",
                    "A date only counts if the food was stored the way the label asks"])]),
     ]},
    {"slug": "best-by-vs-use-by", "kicker": "Pantry: free guide",
     "h1": "Best by, use by, sell by: what food date labels mean",
     "title": "Best By vs Use By vs Sell By: What Food Dates Mean | Pantry",
     "desc": "What best if used by, use by and sell by dates on food actually mean, which one federal rules "
             "require, and what to check when a date has passed.",
     "lede": "Most dates on food are not a countdown to danger, and treating them that way fills the bin. "
             "Some deserve to be taken at their word. Here is how to tell them apart, from the USDA's and "
             "the FDA's own guidance.",
     "sections": [
        ("Most dates are chosen by the maker", [
            "Except for infant formula, federal rules do not require a date on food. Makers add dates by "
            "choice, usually to say how long the food keeps its best quality, and there is no single "
            "wording, so you will see Best if Used By, Best Before, Sell By, Use By and Expires On. The USDA "
            "and FDA both encourage makers to use Best if Used By for quality dates."]),
        ("What each phrase means", [
            ("ul", ["Best if used by, or best before: the date the food is at its best flavor and quality. "
                    "It is not a purchase or safety date. After it, the FDA advises looking the food over for "
                    "spoilage, and skipping it if its color, consistency or texture has changed noticeably",
                    "Sell by: tells the store how long to display the product. Buy before it",
                    "Use by, or expires on: the last date the maker recommends using it. Treat it as your "
                    "deadline and plan to eat the food by then",
                    "Infant formula: the one date federal rules require. Never buy or use formula after its "
                    "use by date"])]),
        ("Every date assumes good storage", [
            "A date is set for food kept the way the label says. Food left out on the "
            "counter for an afternoon, or kept in a fridge running warmer than 40 °F, can spoil well "
            "before its date, so storage counts as much as the label does."]),
        ("When the date is not the whole story", [
            "If food is obviously spoiled (abnormally soft, discolored, moldy, or with a strong unpleasant "
            "smell), the FDA says to discard it, however well and however briefly it was stored. The reverse "
            "does not hold: you cannot see or taste harmful bacteria, so food that looks and smells fine is "
            "not proof that it is safe. Never taste food to test it. When in doubt, throw it out."]),
        ("Food with no date at all", [
            "Fresh meat from the counter, produce and leftovers often carry no date. Write one yourself, "
            "from a storage chart: leftovers keep 3 to 4 days in the fridge, raw ground meat and raw poultry "
            "1 to 2 days, raw steaks and chops 3 to 5 days. Frozen at 0 °F, food stays safe, and the "
            "freezer times on charts are about quality, so date what you freeze and use the oldest first.",
            "If you use Pantry, a date it takes from a receipt is the typical shelf life for that kind of "
            "food, counted from the day of the shop. It cannot read the package, so when the label says "
            "something different, change the item to match the label."]),
     ]},
    {"slug": "first-in-first-out", "kicker": "Pantry: free guide",
     "h1": "First in, first out at home: rotating the food you buy",
     "title": "First In, First Out at Home: How to Rotate Food | Pantry",
     "desc": "How to use first in, first out in your fridge, freezer and cupboard, and the one change that "
             "makes it work for fresh food: sort by date left, not date bought.",
     "lede": "Shops rotate stock this way: the oldest goes to the front and sells first. "
             "The same habit at home means the yogurt at the back stops turning up a month late, and it fits "
             "into unpacking the shopping.",
     "sections": [
        ("What first in, first out means", [
            "First in, first out, often written FIFO, means storing older food in front of or on top of "
            "newer food, so the older food gets used first. The USDA's research service suggests it as a "
            "simple way to use food up before it goes to waste."]),
        ("Set it up in the fridge", [
            ("ol", ["Before you unpack the shopping, pull what is already on each shelf to the front",
                    "Put the new food behind it, or underneath it",
                    "Where two of the same thing have different dates, the earlier date goes in front",
                    "Keep one shelf or bin for food that needs eating in the next few days, as the FDA "
                    "suggests",
                    "Do not pack the fridge solid: cold air has to move around the food to keep it cold"])]),
        ("The freezer and the cupboard", [
            "Write what it is and the date on everything that goes into the freezer. Food kept at 0 °F "
            "stays safe, but its quality fades, so the oldest bag should be the next one out. In the cupboard, "
            "turn tins and packets so the dates face you, and put new ones at the back of the row."]),
        ("Where first in, first out falls short", [
            "The rule assumes the oldest food goes off first. With fresh food it often does not. Salad leaves "
            "bought today can be gone before a hard cheese bought two weeks ago. So rotate by the date the "
            "food needs eating by, not the date it came home: first to expire, first out. For anything "
            "without a printed date, write one from a storage chart as you put it away.",
            "Pantry sorts this way for you: everything in the house in one list, soonest date first, with "
            "the undated things at the bottom rather than left off."]),
        ("Keep the habit going", [
            ("ul", ["Check the fridge before you write the shopping list, so you buy only what is missing",
                    "Be careful with bulk buys of food with a short shelf life",
                    "Plan the first meal of the week around whatever is at the front"])]),
     ]},
    {"slug": "cut-food-waste", "kicker": "Pantry: free guide",
     "h1": "How to cut food waste at home, one week at a time",
     "title": "How to Cut Food Waste at Home: A Weekly Routine | Pantry",
     "desc": "Weekly habits that cut the food a household throws away: shop from what you have, store it "
             "well, cook from the front of the fridge, count the bin.",
     "lede": "Most food thrown away at home was bought with good intentions and then forgotten. You do not "
             "need a new diet or a new kitchen to waste less, just a weekly routine that puts the food you "
             "already have first.",
     "sections": [
        ("How much goes to waste", [
            "The FDA puts it at 30 to 40 percent of food in the United States going uneaten, as much as 20 "
            "pounds per person per month. It estimates that confusion over date labels alone accounts for "
            "about 20 percent of the food consumers throw away, so knowing what the dates mean is the first "
            "saving."]),
        ("1. Shop from what you have", [
            ("ul", ["Check the fridge and the cupboard before you write the list, so you do not buy what you "
                    "already have",
                    "Plan the week's meals first, then shop for what they need",
                    "Stick to the list, and go easy on bulk buys and deals on fresh produce and dairy",
                    "Buy only what you can use before it spoils"])]),
        ("2. Store it so it lasts", [
            ("ul", ["Fridge at 40 °F or below, freezer at 0 °F or below, checked with a thermometer",
                    "Do not overpack the fridge: cold air has to circulate",
                    "Keep food covered, in sealed containers or bags",
                    "Refrigerate peeled or cut vegetables",
                    "Freeze what you will not get to: freezing keeps most foods from going bad until you are "
                    "ready for them"])]),
        ("3. Cook from the front of the fridge", [
            "Plan at least two dinners a week around whatever has the fewest days left. Before choosing a "
            "recipe, look at what needs using, then find a meal that uses it. Leftovers count as food on the "
            "list: refrigerate them within two hours of cooking (one hour when it is above 90 °F), and "
            "eat them within 3 to 4 days or freeze them."]),
        ("4. Count what goes in the bin", [
            "One of the FDA's tips is simply to be aware of how much you throw away. Keep a tally on the fridge "
            "for a month: one mark for each thing eaten, one for each thing binned. The binned column shows "
            "what to buy less of, and the tally shrinking is the proof the routine works.",
            "Pantry keeps that tally as you go. Each item is marked Used it or Binned it when it is finished, "
            "and its Account screen shows the last month as how many were used, how many binned, and the "
            "share that went in the bin."]),
        ("What not to save", [
            "Cutting waste never means eating food that has gone bad. Anything obviously spoiled, anything "
            "past its use by date, and anything left out too long goes in the bin. When in doubt, throw it "
            "out."]),
     ]},
]

CLAIMS = [
    ("Keeps one list of everything in the house, sorted soonest date first",
     "Pantry/lib/pantry.ts:59"),
    ("Undated things go at the bottom of the list rather than being left off",
     "Pantry/lib/pantry.ts:55"),
    ("The web build lists items still in the house through that sort",
     "Pantry/lib/localStore.ts:205"),
    ("Add an item by typing one line, such as milk fridge 7 (name, place, days)",
     "Pantry/lib/pantry.ts:177"),
    ("The add box suggests milk fridge 7 as its example line",
     "Pantry/app/(tabs)/add.tsx:140"),
    ("Places are fridge, freezer and cupboard; filter by each",
     "Pantry/app/(tabs)/pantry.tsx:22"),
    ("Photograph a grocery receipt to add a whole shop (web: Photograph a receipt / Choose a photo or PDF)",
     "Pantry/lib/capture.web.ts:15"),
    ("Receipt photo text on the add screen: turns till abbreviations back into food and guesses how long it keeps",
     "Pantry/app/(tabs)/add.tsx:189"),
    ("A receipt date is the typical shelf life for that kind of food added to the purchase date",
     "Pantry/lib/pantry.ts:119"),
    ("The typical shelf life asked for is days from purchase, an estimate about a category, not a date read off a packet",
     "AppGate/src/ai/pantry-vocabulary.mjs:22"),
    ("The app says receipt dates are typical shelf life, not the packet date, and can be changed",
     "Pantry/lib/links.ts:33"),
    ("Change an item (name, place, days left) from the list",
     "Pantry/app/(tabs)/pantry.tsx:213"),
    ("Mark each item Used it or Binned it",
     "Pantry/app/(tabs)/pantry.tsx:182"),
    ("Account shows the last month: how many used, how many binned, and the share binned",
     "Pantry/app/(tabs)/account.tsx:145"),
    ("The month is the last 30 days",
     "Pantry/app/(tabs)/account.tsx:49"),
    ("Used and binned counts and the binned share are computed from finished items",
     "Pantry/lib/pantry.ts:215"),
    ("The Tonight screen opens with a USE THESE FIRST list of what is due today or within two days",
     "Pantry/app/(tabs)/tonight.tsx:96"),
    ("A receipt date is an estimate; Pantry cannot see the package or the kitchen",
     "Pantry/lib/links.ts:27"),
    ("Today / soon buckets: 0 days is today, 1 to 2 days is soon",
     "Pantry/lib/pantry.ts:19"),
]

SOURCES = [
    # Read in full (text extracted from the PDF): FDA, How to Cut Food Waste and
    # Maintain Food Safety, Nov 2019. Spoilage warning; 30 to 40 percent and 20 lb
    # per person per month; 20 percent of consumer waste from date confusion;
    # infant formula exception; Best if Used By; plan meals, check fridge and
    # pantry, bulk buys; 40 F / 0 F; overpacking; covered containers; cut veg;
    # freeze; eat or freeze; 2 hour / 1 hour above 90 F rule; buy before sell by;
    # "product dates aren't a guide for safe use"; 0 F keeps food safe indefinitely,
    # freezer times for quality only; refrigerator chart (leftover meat 3 to 4 days,
    # ground meat and poultry 1 to 2 days, steaks/chops/roasts 3 to 5 days, opened
    # lunch meat 3 to 5 days, eggs in shell 3 to 5 weeks).
    "https://www.fda.gov/files/food/published/How-to-Cut-Food-Waste-and-Maintain-Food-Safety.pdf",
    # Read: designated space for foods going bad in a few days; check fridge often;
    # be aware of what you throw away; 40 F / 0 F; 2 hour rule; date label wording.
    "https://www.fda.gov/food/consumers/tips-reduce-food-waste",
    # Read: FSIS Food Product Dating notice (Federal Register, 2019): except for
    # infant formula, dating not required by federal regulation; Best if Used By
    # understood as quality, not safety.
    "https://www.govinfo.gov/content/pkg/FR-2019-04-09/html/2019-06988.htm",
    # Read: USDA Agricultural Research Service, First In, First Out definition.
    "https://scientificdiscoveries.ars.usda.gov/tellus/stories/articles/go-back-step-forward-earth-day-ways-fight-food-waste",
    # FSIS pages below return 403 to automated fetches; checked through search
    # excerpts only. Best if Used By not a purchase or safety date; Sell By for the
    # store; Use By last recommended date; infant formula use by required.
    "https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/food-product-dating",
    # Leftovers 3 to 4 days refrigerated; frozen food safe indefinitely, times for quality.
    "https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/leftovers-and-food-safety",
    "https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/freezing-and-food-safety",
    # When in doubt, throw it out; you cannot see or taste harmful bacteria; do not taste to test.
    "https://www.fsis.usda.gov/news-events/news-press-releases/10-smart-tips-keep-your-restaurant-leftovers-safe",
    "https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/safe-handling-take-out-foods",
]
