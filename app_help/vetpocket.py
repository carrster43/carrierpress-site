# Vet Pocket help pages, drafted 2026-11-29 for make_app_help.py (_guide shape).
# Every statement about the app is in CLAIMS with its file:line in ~/Projects/VetPocket.
# Every veterinary or legal point is in SOURCES. No prices, tiers or trials anywhere.
#
# Left out on purpose, because the code does not do it: storing a microchip
# number, the vet's or clinic's details, or a scan or photo of a certificate
# (lib/localStore.ts:224-225 always writes administered_by and document_path as
# null); a dose by dose history (lib/localStore.ts:238 overwrites given_on when a
# treatment is marked given); a printable or shareable summary for a kennel or
# groomer; reminders from the browser itself (lib/notifications.web.ts:1-5).

HUB_LABEL = "What pet health records to keep, and how to keep them"
HUB_PATH = "/apps/vetpocket/help/"
HUB_NAME = "Pet health records"

CTA = ("Vet Pocket keeps each pet's details, weights and the vaccinations, worming and flea treatments you "
       "record in one list, shows what is due and what is overdue, and can put each upcoming due date in "
       "your own calendar with a reminder a week before. When something is wrong, it helps you decide whether to go "
       "now, be seen today, book an appointment or watch closely, and what to ask the vet.")
CTA_LABEL = "See Vet Pocket"
FINE = ("This guide is general information, not veterinary advice. Your vet sets your pet's vaccines and "
        "their schedule, and your state, county or city sets the rabies rules, so ask your vet about your own "
        "animal. Vet Pocket is made by Carrier Labs LLC.")

PAGES = [
    {"slug": "", "kicker": "Vet Pocket: free guide",
     "h1": "What pet health records to keep, and how to keep them",
     "title": "What Pet Health Records to Keep, and How | Vet Pocket",
     "desc": "A short list of the pet health records worth keeping on hand, from the rabies certificate to "
             "the microchip number, and a simple way to keep them in order.",
     "lede": "Most of the time a pet's records sit in a clinic's computer and nobody needs them. Then a kennel "
             "asks for proof of vaccination, a new vet asks what the last one gave, or it is late at night "
             "and you are trying to remember a medication. A few minutes of gathering now makes each of those "
             "moments easy. Here is what to keep and how.",
     "sections": [
        ("1. Ask the clinic for a copy", [
            "Your vet already has most of what you need. Ask the front desk for a copy of your pet's "
            "vaccination history and a short medical summary, by email or on paper. Under the American Veterinary Medical Association's ethics "
            "principles, a vet is obliged to provide copies or summaries of records when the client asks.",
            "If your pet has seen more than one clinic, or came from a shelter or breeder, ask each one, and keep "
            "the adoption paperwork too, which can list the first shots."]),
        ("2. The short list worth having on hand", [
            "The CDC's list of documents for a pet emergency kit is a good model for everyday records too:",
            ("ul", ["The rabies certificate, the form your vet signs, not only the tag on the collar",
                    "A record of every other vaccination, with the date given and the date the next one is due",
                    "Medications and their doses, with any prescriptions",
                    "A medical summary: ongoing conditions, allergies, past surgeries",
                    "Recent test results, such as a dog's last heartworm test or a cat's FeLV/FIV test",
                    "The microchip number, and the name and phone number of the microchip company",
                    "A description: breed, sex, color and weight, plus a recent photo",
                    "Your vet's phone number and the nearest emergency clinic's"])]),
        ("3. Copy each vaccine exactly as written", [
            "When you copy a vaccination into your own list, use the name as it appears on the record, the "
            "date it was given, and the next due date your vet wrote down. Do not work the next date out "
            "yourself. Vaccines last different lengths of time, and a rabies vaccine can be good for one year "
            "or three depending on the product and local law, so the vet's date is the one that counts."]),
        ("4. Write down weights with the date", [
            "Weight is on the CDC's description list, and it is a number nobody can recall a year later. "
            "A bathroom scale works for most cats and small dogs (weigh yourself holding them, then "
            "without, and subtract). Write the date beside each reading, so that when someone asks whether "
            "she has lost weight, you can answer with numbers instead of a guess."]),
        ("5. Keep two copies", [
            "The CDC suggests a waterproof container for pet documents, and Ready.gov adds a copy kept "
            "electronically. A phone photo of each certificate takes a minute. Keep the microchip "
            "registration up to date with your current address and phone number, since a chip is only as "
            "useful as the details it points to."]),
     ]},
    {"slug": "track-vaccinations", "kicker": "Vet Pocket: free guide",
     "h1": "How to keep track of your pet's vaccinations",
     "title": "How to Keep Track of Your Pet's Vaccinations | Vet Pocket",
     "desc": "Which vaccines a dog or cat record usually shows, why your vet sets the schedule, and a simple "
             "way to keep every due date in view, by hand or in a calendar.",
     "lede": "Vaccination records are easy to lose track of because each vaccine runs on its own clock. One is "
             "yearly, another every few years, a third only for dogs that board. The fix is not to memorize a "
             "schedule. It is to write down what your vet gave and when they want to see your pet next, in "
             "one place you will actually look.",
     "sections": [
        ("Know what is on the record", [
            "Veterinary guidelines sort vaccines into core ones, recommended for nearly every dog or cat, and "
            "lifestyle ones, chosen for an animal's risks. The American Animal Hospital Association's dog "
            "guidelines list distemper, adenovirus, parvovirus and rabies as core, and added leptospirosis in "
            "2024. Bordetella (part of kennel cough protection), canine influenza and Lyme disease are among "
            "the lifestyle vaccines.",
            "For cats, the AAHA and AAFP guidelines list panleukopenia, feline herpesvirus 1, calicivirus and "
            "rabies as core, with feline leukemia (FeLV) core for kittens under a year. A cat's record often "
            "shows the first three together as one shot, FVRCP. Dog records also combine several vaccines "
            "into one shot named with a string of letters; if a line is unclear, ask the clinic what it "
            "covers."]),
        ("Your vet sets the schedule", [
            "There is no single schedule to copy from the internet. The dog guidelines themselves say an "
            "individual animal's core vaccines are the universal ones plus those that fit its lifestyle, and "
            "the timing depends on age, history, the vaccine used and the law where you live. Rabies is the "
            "clearest case: most states require it for dogs and cats, and some for ferrets, and whether a "
            "booster is due in one year or three depends on the vaccine and the local rules. Take the next due "
            "date from your vet."]),
        ("A simple system by hand", [
            ("ol", ["Give each pet one page or one note on your phone.",
                    "List each vaccine with three things: the name as written on the record, the date given, "
                    "and the next due date your vet gave.",
                    "Add worming and flea treatments the same way, since they run on their own clocks too.",
                    "Put each due date in your calendar with a reminder a week or two early, which leaves time "
                    "to book an appointment.",
                    "At each visit, update the page before you leave the parking lot, while the paperwork is "
                    "in your hand."])]),
        ("If a record is missing", [
            "Call the clinic that gave the vaccine; it keeps the record even if you lost the paper. If your "
            "pet has changed vets, the AVMA's ethics principles say the former vet should send the record to "
            "the new one once you consent. When a history truly cannot be found, your vet will decide what "
            "to give, and the AAHA dog guidelines lean toward vaccinating when the history is overdue or "
            "unknown."]),
     ]},
    {"slug": "boarding-groomer-new-vet", "kicker": "Vet Pocket: free guide",
     "h1": "What records a kennel, groomer or new vet will ask for",
     "title": "Records a Kennel, Groomer or New Vet Asks For | Vet Pocket",
     "desc": "What boarding kennels, groomers and a new vet usually want to see, why a rabies tag alone may "
             "not count as proof, and what travel across state lines needs.",
     "lede": "The request usually comes at a busy moment: the week before a trip, the morning of a grooming "
             "appointment, the first visit to a new clinic. Each place sets its own rules, so the reliable "
             "move is to ask early and have the papers ready. Here is what to expect and what to ask.",
     "sections": [
        ("Boarding kennels and daycare", [
            "Kennel cough spreads where dogs are close together, such as grooming salons, shelters and parks, "
            "and the Bordetella vaccine is recommended for dogs that board, visit a groomer or play at dog parks. "
            "A kennel or daycare may ask for proof of it, alongside rabies and the core vaccines, and some "
            "ask for canine influenza too. For a cat, ask the same questions. When you book, ask:",
            ("ul", ["Which vaccines they require, for dogs and for cats",
                    "How long before the stay each one must have been given",
                    "Whether they need the signed rabies certificate or will accept the tag",
                    "Whether the clinic can email the records to them directly"])]),
        ("Groomers", [
            "Groomers set their own rules too, and the question is the same: which vaccines, and what proof. "
            "Ask when you book rather than at the door, since a missing record can mean a rescheduled "
            "appointment."]),
        ("Why a rabies tag may not be enough", [
            "Most states require rabies vaccination for dogs and cats, and some for ferrets, and "
            "the state or local law says what counts as proof. Often that is the certificate signed by the "
            "vet, which records the animal, the vaccine and the dates. Massachusetts, for one, accepts only "
            "the certificate from the vet who gave the vaccine, and Michigan asks for a signed certificate to "
            "license a dog. Keep the certificate, and a photo of it, with your other records. If your pet ever "
            "bites someone, the CDC tells the person bitten to ask the owner for proof of current rabies "
            "vaccination."]),
        ("Starting with a new vet", [
            "Ask your old clinic to send your pet's records to the new one before the first visit; under the "
            "AVMA's ethics principles the former vet should do this once you consent, and the new vet is "
            "encouraged to ask for prior records. Bring your own short list as well: current medications and "
            "doses, ongoing conditions, recent weights with dates, and the vaccines with their dates. It "
            "fills the gaps while the files catch up."]),
        ("Traveling with a pet", [
            ("ul", ["Across state lines: the state you are going to sets the rules, not the federal "
                    "government, so check that state's animal health official. Airlines can add their own "
                    "requirements, such as a health certificate from a vet issued shortly before the trip.",
                    "Out of the country: the destination sets the rules, and the USDA's pet travel pages list "
                    "them country by country.",
                    "Bringing a dog into the United States, including home from a trip abroad: the CDC has its "
                    "own rules, which depend on where the dog has been in the past six months."])]),
     ]},
]

CLAIMS = [
    ("Keeps each pet's details: name, species, breed, rough age, sex, neutered or not, and anything ongoing "
     "and any medication",
     "VetPocket/app/(tabs)/pets.tsx:304-397"),
    ("Pet fields are stored on the record (species, breed, born_on, sex, neutered, conditions)",
     "VetPocket/lib/types.ts:21-35"),
    ("Keeps weights, typed in pounds or kilograms, logged by date",
     "VetPocket/app/(tabs)/pets.tsx:146-161"),
    ("Pounds and kilograms toggle on the weight entry",
     "VetPocket/app/(tabs)/pets.tsx:246-267"),
    ("Records vaccination, worming and flea treatments (also medication and other)",
     "VetPocket/app/(tabs)/due.tsx:22-30"),
    ("A treatment is recorded with the name as on the record, the date given and the next due date, both "
     "dates editable by the owner",
     "VetPocket/app/(tabs)/due.tsx:317-347"),
    ("Shows what is due and what is overdue (Overdue by N days, Due today, Due in N days), overdue cards "
     "flagged",
     "VetPocket/lib/triage.ts:98-107"),
    ("Overdue treatments flagged in the Due list",
     "VetPocket/app/(tabs)/due.tsx:200-223"),
    ("Every due date goes to the owner's own calendar, an all-day event with a reminder a week before at "
     "the hour chosen",
     "VetPocket/lib/data.web.ts:56-62"),
    ("Only upcoming due dates (not already gone) go to the calendar",
     "VetPocket/lib/calendar.ts:21-26"),
    ("Calendar file: one event per due date, alarm 7 days before",
     "VetPocket/lib/calendar.ts:18-19"),
    ("Calendar event and alarm built per treatment",
     "VetPocket/lib/calendar.ts:91-110"),
    ("Helps decide whether to go now, be seen today, book an appointment or watch closely",
     "VetPocket/lib/triage.ts:4-30"),
    ("The answer lists what to ask the vet",
     "VetPocket/app/(tabs)/ask.tsx:347-350"),
    ("Owner describes the problem in their own words",
     "VetPocket/app/(tabs)/ask.tsx:203"),
    ("Web triage runs through AppGate with the pet, its last three weights and the owner's words",
     "VetPocket/lib/data.web.ts:106-111"),
]

SOURCES = [
    # Records: what to keep, copies, waterproof + electronic
    "https://www.cdc.gov/healthy-pets/emergency-preparedness/preparedness-kit.html",
    "https://www.ready.gov/pets",
    # Copies of records on request, transfer to a new vet
    "https://www.avma.org/resources-tools/avma-policies/principles-veterinary-medical-ethics-avma",
    # Dog core and lifestyle vaccines, leptospirosis added 2024, individual core, when in doubt vaccinate
    "https://www.aaha.org/aaha-guidelines/2022-aaha-canine-vaccination-guidelines/",
    # Cat core vaccines, FeLV for kittens under a year
    "https://www.aaha.org/aaha-guidelines/2020-aahaaafp-feline-vaccination-guidelines/",
    # FVRCP combination
    "https://www.avma.org/resources-tools/pet-owners/petcare/feline-panleukopenia",
    "https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/feline-panleukopenia-virus",
    # Kennel cough, Bordetella for dogs that board, groom, dog parks; ask the vet
    "https://www.vet.cornell.edu/departments-centers-and-institutes/riney-canine-health-center/canine-health-information/risks-kennel-cough",
    "https://www.avma.org/resources-tools/pet-owners/petcare/canine-infectious-respiratory-disease-complex-kennel-cough",
    # Rabies: state laws, species, proof of vaccination varies
    "https://www.animallaw.info/topic/table-rabies-vaccination-laws",
    "https://regulations.justia.com/states/massachusetts/330-cmr/title-330-cmr-10-00/section-10-03",
    "https://content.govdelivery.com/attachments/MIDARD/2019/06/20/file_attachments/1234118/MDARD%20Rabies%20FAQ-2019%20-FINAL.pdf",
    # Rabies certificate form records animal, vaccine, dates; signed by vet
    "https://espanol.cdc.gov/rabies/pdf/nasphv_form51_1.pdf",
    # Keep pets up to date on rabies; bite victim asks for proof
    "https://www.cdc.gov/rabies/prevention/index.html",
    # Interstate and international pet travel
    "https://www.aphis.usda.gov/aphis/pet-travel/pet-travel-info-and-guidance-document/pet-travel-faq",
    "https://www.aphis.usda.gov/pet-travel/pet-travel-process-overview",
    # Bringing a dog into the United States
    "https://www.cdc.gov/importation/dogs/index.html",
]
