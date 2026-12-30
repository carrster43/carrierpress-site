#!/usr/bin/env python3
"""
Regenerate data/us/officeholders.ts from official and open sources.

⚠️ A VERBATIM COPY RUNS WEEKLY ON THE WEBSITE. carrierpress-site carries this
file at vendor/whoserves/build-officeholders.py, and its scheduled workflow
(.github/workflows/whoserves-officeholders.yml) runs it with --json to publish
the list the app fetches at launch (lib/live.ts). It is a copy because this
repo is private and the site's workflow cannot read it. After changing this
file, copy it there; `npm run check:vendor` says whether the two still match.

Run:  npm run build:officeholders

Three sources, and the difference between them is recorded in the data so the
app can say where a name came from:

  senate.gov ............... the Senate's own contact list. Primary.
  clerk.house.gov .......... the Clerk of the House's member data, plus the
                             Clerk's own member photographs. Primary.
  data.openstates.org ...... Open States' current legislator files, one CSV per
                             state, carrying every state senator and
                             representative with the photograph and links from
                             the legislature's own site. Secondary: Open States
                             compiles it from the states, and the app says so.

Nothing below the state legislature has a national source of any kind. Those
names are read off a county or city's own site and typed one at a time, and
until that happens the app says nobody has recorded who holds the seat.
"""
import csv
import sys
import datetime as dt
import io
import json
import os
import re
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photo_host import official_photo  # noqa: E402

SENATE = "https://www.senate.gov/general/contact_information/senators_cfm.xml"
HOUSE = "https://clerk.house.gov/xml/lists/MemberData.xml"
STATE_CSV = "https://data.openstates.org/people/current/{}.csv"
HOUSE_PHOTO = "https://clerk.house.gov/content/assets/img/members/{}.jpg"
HOUSE_PAGE = "https://clerk.house.gov/members/{}"
# Congress's own Biographical Directory. senate.gov serves no usable portrait
# (every image path tried returns an HTML page), but the Directory publishes
# each senator's official photograph by bioguide id.
SENATE_PHOTO = "https://bioguide.congress.gov/bioguide/photo/{}/{}.jpg"
AGENT = {"User-Agent": "HomeRule/0.1 (civic reference app; contact via repository)"}

STATES = """al ak az ar ca co ct de fl ga hi id il in ia ks ky la me md ma mi mn ms mo mt
ne nv nh nj nm ny nc nd oh ok or pa ri sc sd tn tx ut vt va wa wv wi wy dc pr""".split()


def fetch(url, tries=3):
    """GET with a short backoff: senate.gov refuses a run now and then (403,
    2026-11-01) and answers the next, so one refusal is not an outage."""
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, headers=AGENT)
            with urllib.request.urlopen(request, timeout=45) as response:
                return response.read().decode("utf-8", "replace")
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            code = getattr(e, "code", None)
            if attempt == tries - 1 or (code is not None and code not in (403, 429) and code < 500):
                raise
            time.sleep(4 * (attempt + 1))


def tag(block, name):
    match = re.search(rf"<{name}[^>]*>(.*?)</{name}>", block, re.S)
    return re.sub(r"\s+", " ", match.group(1)).strip() if match else ""


def secure(url):
    """Upgrade http to https.

    659 of the Open States photograph URLs are plain http, and a browser
    silently blocks a mixed-content image on an https page: the portrait simply
    never appears and nothing in the console says why on a production build.
    Every host spot-checked serves the same file over https.
    """
    return re.sub(r"^http://", "https://", url) if url else url


def clean(holder):
    """Drop empty fields, upgrade links to https, and keep a portrait only
    from a government's own site (scripts/photo_host.py, R6 H9)."""
    out = {k: (secure(v) if k in ("photo", "url") and isinstance(v, str) else v)
           for k, v in holder.items() if v}
    if "photo" in out and not official_photo(out["photo"]):
        del out["photo"]
    return out


def contact(**fields):
    """A contact block with the empty fields dropped, or None if nothing is left.

    Every value comes from the same file as the name beside it, so a phone
    number is exactly as current as the membership list, and no more.
    """
    out = {k: re.sub(r"\s+", " ", v).strip() for k, v in fields.items() if v and v.strip()}
    return out or None


# The Clerk abbreviates the House office buildings. All sit in ZIP 20515.
HOUSE_BUILDINGS = {
    "CHOB": "Cannon House Office Building",
    "LHOB": "Longworth House Office Building",
    "RHOB": "Rayburn House Office Building",
}


def is_image(url):
    """True only if the URL answers with an actual picture.

    A broken image is worse than an absent one, so a portrait is kept only
    after the server has been seen to return image bytes for it.
    """
    try:
        request = urllib.request.Request(url, headers=AGENT)
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.headers.get("Content-Type", "").startswith("image/")
    except (urllib.error.URLError, OSError, ValueError):
        return False


def senate_photo(bioguide):
    if not re.fullmatch(r"[A-Z]\d{6}", bioguide or ""):
        return ""
    url = SENATE_PHOTO.format(bioguide[0], bioguide)
    return url if is_image(url) else ""


def senators():
    """Photographs from Congress's Biographical Directory, each one checked:
    senate.gov's own image paths return HTML pages, not pictures."""
    out = {}
    for block in re.findall(r"<member>(.*?)</member>", fetch(SENATE), re.S):
        state = tag(block, "state").lower()
        first, last = tag(block, "first_name"), tag(block, "last_name")
        if not state or not last:
            continue
        # The feed files a suffix under the first name ("Angus S., Jr."), so
        # joining the two printed "Angus S., Jr. King". It goes at the end.
        suffix = re.search(r",\s*(Jr\.?|Sr\.?|II|III|IV)\s*$", first)
        if suffix:
            first, last = first[: suffix.start()], f"{last}, {suffix.group(1)}"
        out.setdefault(f"sen:{state}", []).append(
            clean({
                "name": f"{first} {last}".strip(),
                "party": tag(block, "party"),
                "url": tag(block, "website"),
                "bio": tag(block, "bioguide_id"),
                "photo": senate_photo(tag(block, "bioguide_id")),
                "src": "senate",
                # <email> is the senator's web contact form, not an address.
                "contact": contact(
                    phone=tag(block, "phone"),
                    address=tag(block, "address"),
                    form=secure(tag(block, "email")) if tag(block, "email").startswith("http") else "",
                ),
            })
        )
    for holders in out.values():
        holders.sort(key=lambda h: h["name"].split(",")[0].split()[-1])
    return out


def clerk_congress(body):
    """The Congress the Clerk's member file belongs to, or None.

    Published with the list because the app reads the district map for the
    Congress these members sit in (lib/census.ts, R14 M22), not the map for
    today's date, so a list and a map can never disagree about who sits where.
    """
    match = re.search(r"<congress-num>\s*(\d+)\s*</congress-num>", body)
    return int(match.group(1)) if match else None


def representatives(body):
    out = {}
    for block in re.findall(r"<member>(.*?)</member>", body, re.S):
        sd = tag(block, "statedistrict")
        if len(sd) < 4:
            continue
        state, number = sd[:2].lower(), sd[2:]
        # The Clerk files American Samoa as "AQ", its old FIPS alpha code.
        # Every other file in this app, and the geocoder, calls it "as", so
        # its delegate was filed under a state that does not exist.
        state = CLERK_STATE.get(state, state)
        # At-large seats are 00 here and reach the app as a phrase from the
        # geocoder; both resolve to "0". See districtId() in lib/ocd.ts.
        district = str(int(number)) if number.isdigit() else number.lower()
        bioguide = tag(block, "bioguideID")
        sworn = re.search(r'<sworn-date date="(\d{8})"', block)
        name = tag(block, "official-name") or tag(block, "namelist")
        if not name:
            # The Clerk publishes a VACANT seat as an empty member record.
            # FL-20 and TX-23 were both empty on 2026-09-10. That is a fact
            # worth carrying rather than a row to drop: "this seat is vacant"
            # is a real answer, and dropping it would render as "nobody has
            # recorded who holds this seat", which says the opposite about us.
            out.setdefault(f"rep:{state}:{district}", []).append({"vacant": True, "src": "house"})
            continue
        holder = {
            "name": name,
            "party": tag(block, "party"),
            "bio": bioguide,
            "src": "house",
        }
        if bioguide:
            holder["photo"] = HOUSE_PHOTO.format(bioguide)
            holder["url"] = HOUSE_PAGE.format(bioguide)
        building = HOUSE_BUILDINGS.get(tag(block, "office-building"))
        room = tag(block, "office-room")
        holder["contact"] = contact(
            phone=tag(block, "phone"),
            address=f"{room} {building}, Washington, DC 20515" if building and room else "",
        )
        if sworn:
            d = sworn.group(1)
            holder["since"] = f"{d[:4]}-{d[4:6]}-{d[6:]}"
        out.setdefault(f"rep:{state}:{district}", []).append(clean(holder))
    return out


CLERK_STATE = {"aq": "as"}

# Open States files a unicameral body as one "legislature" chamber. Nebraska's
# Legislature and the Council of the District of Columbia are both modelled
# on the upper-chamber layer the geocoder returns (Nebraska's senate
# districts, DC's wards), and dropping the chamber left 49 Nebraska senators
# and every DC councilmember unnamed.
UNICAMERAL = {"ne", "dc"}


def district_key(raw):
    """Mirror of districtId() in lib/ocd.ts.

    Open States writes districts the way the legislature does — "Washington-4"
    in Vermont, "B" in Alaska, "30A" in Maryland — and the app slugs them from
    a geocoded name. Both have to land on the same string or a state's whole
    legislature attaches to nothing.
    """
    value = raw.strip()
    if value.isdigit():
        return str(int(value))
    match = re.fullmatch(r"(\d+)([A-Za-z]*)", value)
    if match:
        return str(int(match.group(1))) + match.group(2).lower()
    return re.sub(r"^_+|_+$", "", re.sub(r"[^a-z0-9]+", "_", value.lower()))


def legislators():
    """State senators and representatives, one CSV per state.

    ⛔ Do not fill a seat missing here from the Mississippi Legislature's roll
    (billstatus.ls.state.ms.us/members/ss_membs.xml, hr_membs.xml). On 4 November
    2026 ss_membs.xml was last modified 1 July 2025: it still listed David Parker
    in Senate 2 and vacancies in Senate 24 and 26, and hr_membs.xml still listed
    Jon Lancaster in House 22 and Orlando Paden in House 26. The seats this file
    lacked then (Senate 34, House 70 and 77) were real vacancies: Juan Barnett
    resigned on 31 August 2026, and Price Wallace and Bo Brown died in June 2026,
    and all three are still on those rolls.
    """
    out = {}
    missing = []
    for state in STATES:
        try:
            body = fetch(STATE_CSV.format(state))
        except (urllib.error.HTTPError, urllib.error.URLError):
            missing.append(state)
            continue
        for row in csv.DictReader(io.StringIO(body)):
            chamber = (row.get("current_chamber") or "").strip()
            district = (row.get("current_district") or "").strip()
            name = (row.get("name") or "").strip()
            if chamber == "legislature" and state in UNICAMERAL:
                chamber = "upper"
            if not name or not district or chamber not in ("upper", "lower"):
                continue
            # DC's wards arrive as "Ward 1" and the geocoder names them "1".
            # Its at-large members and chairman keep "at_large" and "chairman".
            key = district_key(re.sub(r"^Ward\s+", "", district) if state == "dc" else district)
            links = [l for l in (row.get("links") or "").split(";") if l.startswith("http")]
            out.setdefault(f"{'sldu' if chamber == 'upper' else 'sldl'}:{state}:{key}", []).append(
                clean({
                    "name": name,
                    "party": (row.get("current_party") or "").strip(),
                    "photo": (row.get("image") or "").strip(),
                    "url": links[0] if links else "",
                    "src": "openstates",
                    "contact": contact(
                        email=(row.get("email") or "").strip(),
                        phone=(row.get("capitol_voice") or "").strip(),
                        address=(row.get("capitol_address") or "").strip(),
                        districtPhone=(row.get("district_voice") or "").strip(),
                        districtAddress=(row.get("district_address") or "").strip(),
                    ),
                })
            )
    return out, missing


def recorded_change_seats(published_path):
    """Seats already named in changes.json, which a scheduled turnover may change."""
    here = os.path.dirname(os.path.abspath(published_path))
    for candidate in (os.path.join(here, "changes.json"), "whoserves/data/changes.json", "data/changes.json"):
        if os.path.exists(candidate):
            with open(candidate) as f:
                return {row.get("seat") for row in json.load(f).get("changes", []) if row.get("seat")}
    return set()


def guard_refusal(previous, seats, recorded):
    """Why this publish must be refused, or None.

    Both limits stay. A seat already recorded in changes.json is left out of
    the change count, so a turnover we have dated does not look like an outage.
    A seat that is not recorded still counts.
    """
    if len(seats) < len(previous) * 0.95:
        return f"REFUSED: {len(seats)} seats against {len(previous)} last time"
    names = lambda hs: sorted(h.get("name", "") for h in hs)
    changed = sum(
        1 for k in set(previous) | set(seats)
        if k not in recorded and names(previous.get(k, [])) != names(seats.get(k, []))
    )
    if changed > len(previous) * 0.10:
        return f"REFUSED: {changed} of {len(previous)} seats changed at once"
    return None


def publish_json(seats, today, path, senate_read=None, congress=None):
    """Write the payload the app fetches at launch (lib/live.ts), or refuse.

    The app accepts a newer file silently, so the refusal has to happen here:
    a partial upstream outage must never look like a wave of resignations.
    Compared against the file being replaced, it refuses when the seat count
    falls by more than 5% or more than 10% of seats change hands at once.
    Refusing exits non-zero, which fails the scheduled workflow and emails
    the repository owner instead of publishing.
    """
    previous = {}
    if os.path.exists(path):
        with open(path) as f:
            previous = json.load(f).get("seats", {})
    if previous:
        refusal = guard_refusal(previous, seats, recorded_change_seats(path))
        if refusal:
            sys.exit(refusal)
        names = lambda hs: sorted(h.get("name", "") for h in hs)
        changed = sum(1 for k in set(previous) | set(seats)
                      if names(previous.get(k, [])) != names(seats.get(k, [])))
        print(f"{changed} seats changed since the last published copy")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        payload = {"version": 1, "retrievedAt": today}
        if senate_read and senate_read < today:
            payload["senateListReadAt"] = senate_read
        if congress:
            payload["congress"] = congress
        payload["seats"] = dict(sorted(seats.items()))
        json.dump(payload, f, separators=(",", ":"))
    print(f"published {path}")


def chamber_portraits(seats):
    """Give every seat the portrait its legislature publishes for it.

    Connecticut serves one portrait per district at a fixed address
    (www.cga.ct.gov/legpics/001.png for House 1, S01.png for Senate 1), the
    same file Open States links for some members. Removing caucus-hosted
    portraits left 21 of 102 House Democrats and 27 of 49 Republicans with a
    face (R9 M12); the chamber's own set gives every member one.
    """
    for key, holders in seats.items():
        m = re.match(r"^(sldl|sldu):ct:(\d+)$", key)
        if not m:
            continue
        number = int(m.group(2))
        pic = (f"https://www.cga.ct.gov/legpics/{number:03d}.png" if m.group(1) == "sldl"
               else f"https://www.cga.ct.gov/legpics/S{number:02d}.png")
        for h in holders:
            if h.get("name"):
                h["photo"] = pic


def party_coverage(seats):
    """Per state chamber, compare the share of each party with a portrait. Where
    one party has faces far more often than the other, the whole chamber falls
    back to initials: in a civic app one side with photos and the other with
    initials reads as a bias the app does not hold (R10 M12). A chamber gets its
    faces back once a source covers both parties alike."""
    by = {}
    for key, holders in seats.items():
        if not key.startswith(("sldl:", "sldu:")):
            continue
        chamber = ":".join(key.split(":")[:2])
        for h in holders:
            party = (h.get("party") or "")[:1].upper()
            if party in ("D", "R"):
                c = by.setdefault(chamber, {"D": [0, 0], "R": [0, 0]})[party]
                c[1] += 1
                c[0] += 1 if h.get("photo") else 0
    for chamber, c in sorted(by.items()):
        d, r = c["D"], c["R"]
        if d[1] >= 5 and r[1] >= 5 and abs(d[0] / d[1] - r[0] / r[1]) > 0.20:
            print(f"  portrait gap {chamber}: D {d[0]}/{d[1]}, R {r[0]}/{r[1]}; initials for the whole chamber")
            for key, holders in seats.items():
                if key.startswith(chamber + ":"):
                    for h in holders:
                        h.pop("photo", None)


def main():
    seats = {}
    senate_read = None  # set only when the Senate list is carried from an older run
    try:
        seats.update(senators())
    except Exception as e:
        # senate.gov refused even after retries. Keep the senators last
        # published rather than fail the whole run, which also blocked the
        # House and state legislators (2026-11-01). Without a published copy
        # to carry, the error stands.
        previous = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else ""
        if not (previous and os.path.exists(previous)):
            raise
        with open(previous) as f:
            last = json.load(f)
        kept = {k: v for k, v in last.get("seats", {}).items() if k.startswith("sen:")}
        # The carried list keeps the date it was really read, so no senator card
        # says "Confirmed" today for a list nobody read today (R10 M18).
        senate_read = last.get("senateListReadAt") or last.get("retrievedAt")
        if len(kept) < 50:
            raise
        print(f"  WARNING: senate.gov unreachable ({e}); kept the {len(kept)} Senate seats last published")
        seats.update(kept)
    house_file = fetch(HOUSE)
    congress = clerk_congress(house_file)
    seats.update(representatives(house_file))
    state_seats, missing = legislators()
    seats.update(state_seats)
    chamber_portraits(seats)
    party_coverage(seats)
    today = dt.date.today().isoformat()

    body = ",\n".join(
        f"  {json.dumps(key)}: {json.dumps(holders)}" for key, holders in sorted(seats.items())
    )
    if "--json" in sys.argv:
        # Publishing mode, run weekly by carrierpress-site. Writes only the JSON.
        publish_json(seats, today, sys.argv[sys.argv.index("--json") + 1], senate_read, congress)
        return
    if not congress:
        sys.exit("REFUSED: the Clerk's file names no Congress, and the bundle needs one")
    path = os.path.join(os.path.dirname(__file__), "..", "data", "us", "officeholders.ts")
    with open(path, "w") as f:
        f.write(HEADER.replace("__DATE__", today).replace("__CONGRESS__", str(congress)) + body + "\n};\n")

    counts = {p: sum(len(v) for k, v in seats.items() if k.startswith(p)) for p in ("sen:", "rep:", "sldu:", "sldl:")}
    people = [h for v in seats.values() for h in v if h.get("name")]
    reach = sum(1 for h in people if h.get("contact"))
    print(f"contact details on {reach} of {len(people)} officeholders")
    print(
        f"{counts['sen:']} senators, {counts['rep:']} representatives, "
        f"{counts['sldu:'] + counts['sldl:']} state legislators, verified {today}"
        + (f" (no file for: {', '.join(missing)})" if missing else "")
    )


HEADER = '''/**
 * Sitting officeholders.
 *
 * ⚠️ GENERATED, and PERISHABLE. Run `npm run build:officeholders` to refresh.
 *
 *   senate.gov ........... the Senate's own contact list
 *   clerk.house.gov ...... the Clerk of the House's member data and photographs
 *   data.openstates.org .. Open States' current legislator files, per state
 *
 * The first two are an institution publishing its own membership, which is as
 * primary as sourcing gets. The third is a compilation from the states rather
 * than a state's own file, so it is marked `openstates` and the app cites it
 * as a secondary source. That distinction is in the data because the app makes
 * it visible: a reader is entitled to know whether a name came from the body
 * that seats the person or from somebody who collected it.
 *
 * Senators' photographs come from Congress's Biographical Directory
 * (bioguide.congress.gov), each checked to return an image before it is kept:
 * senate.gov's own image paths return HTML pages, and a broken image is worse
 * than an absent one.
 *
 * Nothing below the state legislature is here, because nothing below it has a
 * national source. Those names are read off a county or city's own site and
 * typed one at a time.
 *
 * RETRIEVED_AT is the date these files were READ, not the date anything was
 * published, and it is the honest answer to "how do you know this is still
 * true": we do not, we know when we last looked. lib/gate.ts turns that into
 * what the screen is allowed to say.
 */

export type HolderSource = "senate" | "house" | "openstates";

export interface FederalHolder {
  /** Absent only when the seat is vacant. */
  readonly name?: string;
  /** The body publishes this seat as vacant. */
  readonly vacant?: boolean;
  /** As the body records it. Never used to sort, filter or colour anything. */
  readonly party?: string;
  /** ISO date sworn in, where the source carries one. */
  readonly since?: string;
  /** Official portrait, from the body's own site. */
  readonly photo?: string;
  /** The officeholder's official page. Never a campaign site. */
  readonly url?: string;
  /** Bioguide id, which joins this person to data/us/record.ts. */
  readonly bio?: string;
  readonly src?: HolderSource;
  /** How to reach them, from the same file as the name. See Contact. */
  readonly contact?: Contact;
}

/**
 * Published contact details. Each field is present only where the source
 * publishes it: the Senate gives a DC office, phone and web form; the Clerk a
 * DC office and phone; Open States whatever each legislature publishes, which
 * ranges from everything to an email address alone.
 */
export interface Contact {
  readonly phone?: string;
  readonly email?: string;
  readonly address?: string;
  /** A web contact form, where the office uses one instead of email. */
  readonly form?: string;
  readonly districtPhone?: string;
  readonly districtAddress?: string;
}

/** The date these records were read from the sources above. */
export const RETRIEVED_AT = "__DATE__";

/** The Congress this House list belongs to, from the Clerk's file. */
export const CONGRESS = __CONGRESS__;

export const HOLDER_SOURCES: Readonly<Record<HolderSource, { url: string; publisher: string; kind: "primary" | "secondary" }>> = {
  senate: {
    url: "https://www.senate.gov/general/contact_information/senators_cfm.xml",
    publisher: "United States Senate",
    kind: "primary",
  },
  house: {
    url: "https://clerk.house.gov/xml/lists/MemberData.xml",
    publisher: "Clerk of the House of Representatives",
    kind: "primary",
  },
  openstates: {
    url: "https://data.openstates.org/people/current/",
    publisher: "Open States",
    kind: "secondary",
  },
};

export const FEDERAL_OFFICEHOLDERS: Readonly<Record<string, readonly FederalHolder[]>> = {
'''

if __name__ == "__main__":
    main()
