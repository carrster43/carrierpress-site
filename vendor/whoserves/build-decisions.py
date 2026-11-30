#!/usr/bin/env python3
"""Regenerate what is being decided now: data/us/decisions.ts and decisions.json.

Run:  npm run build:decisions
      python3 scripts/build-decisions.py --json out.json     (the daily job)

The record (build-record.py) says what was decided. This says what is still
open. Four readings, each from the body doing the deciding:

  comment ........ federalregister.gov. Proposed federal rules whose public
                   comment period is still open, with the closing date.
  floor .......... docs.house.gov. The House's own floor schedule, only for the
                   current week. A stale schedule is dropped, never shown.
  hearing ........ api.congress.gov. Committee meetings still scheduled. Needs
                   CONGRESS_API_KEY, so a run without one simply has none.
  agenda ......... a local government's own meetings page, where one has been
                   read and confirmed. See LOCAL_AGENDAS.

The same rule as the record: official wording, an official link, a date. Nothing
is summarised by this app, ranked by importance or described as good or bad.
Abstracts are the agency's own words, cut at a length and marked by the cut.
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

AGENT = {"User-Agent": "WhoServes/1.0 (civic reference app; contact support@carrierpress.com)"}
FR_API = "https://www.federalregister.gov/api/v1/documents.json"
FLOOR_PAGE = "https://docs.house.gov/floor/"
FLOOR_FILE = "https://docs.house.gov/floor/Download.aspx?file=/billsthisweek/{week}/{week}.xml"
CONGRESS_API = "https://api.congress.gov/v3"
CONGRESS = 119
# How far ahead a hearing is listed, and how far back a local agenda stays.
HEARING_DAYS = 21
AGENDA_BACK_DAYS = 21
# A build that finds fewer than this many open comment periods is a broken
# reading, not a quiet month. It fails rather than publish a thin file.
MIN_COMMENTS = 20
# The bundled floor in the app. The published file carries every open item.
BUNDLE_COMMENTS = 60

# Which topic a federal agency's rules are filed under. By agency and nothing
# else, because reading a rule's meaning into a topic would be a judgment, and
# the app says on screen that this is how they are sorted. Property tax and
# zoning have no row on purpose: neither is decided federally.
AGENCY_TOPICS = {
    "Federal Highway Administration": "roads",
    "National Highway Traffic Safety Administration": "roads",
    "Federal Motor Carrier Safety Administration": "roads",
    "Federal Transit Administration": "roads",
    "Education Department": "schools",
    "Justice Department": "safety",
    "Federal Emergency Management Agency": "safety",
    "Environmental Protection Agency": "utilities",
    "Federal Energy Regulatory Commission": "utilities",
    "Energy Department": "utilities",
    "Federal Communications Commission": "utilities",
    "Interior Department": "parks",
    "National Park Service": "parks",
    "Forest Service": "parks",
    "Fish and Wildlife Service": "parks",
}

# Aircraft type notices make up about a third of open proposed rules, and none
# concerns an address. Left out by this one title rule, and the screen says so.
LEFT_OUT = re.compile(r"^Airworthiness Directives", re.I)

# Local governments whose own meetings page has been read and confirmed, by OCD
# id. Add one only after a person has opened the page. Diamondhead publishes
# through Municode Meetings, whose links carry the meeting's name and date.
LOCAL_AGENDAS = [
    {
        "scope": "ocd-division/country:us/state:ms/place:diamondhead",
        "government": "Diamondhead",
        "page": "https://diamondhead.ms.gov/meetings",
        "publisher": "City of Diamondhead, Mississippi",
    },
]
AGENDA_LINK = re.compile(
    r'<a href="(https://[^"]+)" title="([^"]+?) - (\d{2})/(\d{2})/(\d{4}) - ([0-9:apm]+) Agenda"'
)


def fetch(url, tries=3):
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, headers=AGENT)
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as err:
            if err.code < 500 or attempt == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == tries - 1:
                raise
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"no answer from {url}")


def clean(text):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    # The app's copy carries no long dashes, and neither do the feed's cuts.
    return re.sub(r"\s+", " ", text).strip()


def clip(text, limit):
    text = clean(text)
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:")
    return cut + "..."


def topic_of(agencies):
    for name in agencies:
        topic = AGENCY_TOPICS.get(name)
        if topic:
            return topic
    return None


def comment_periods(today):
    params = [
        ("per_page", "100"),
        ("order", "newest"),
        ("conditions[type][]", "PRORULE"),
        ("conditions[comment_date][gte]", today.isoformat()),
    ]
    for field in ("title", "agency_names", "comments_close_on", "html_url", "abstract", "document_number"):
        params.append(("fields[]", field))
    url = f"{FR_API}?{urllib.parse.urlencode(params)}"
    items = []
    while url:
        page = json.loads(fetch(url))
        for doc in page.get("results", []):
            closes = doc.get("comments_close_on")
            if not closes or closes < today.isoformat():
                continue
            if LEFT_OUT.match(doc.get("title") or ""):
                continue
            agencies = doc.get("agency_names") or []
            item = {
                "id": f"fr-{doc['document_number']}",
                "kind": "comment",
                "level": "federal",
                "title": clip(doc.get("title"), 240),
                "body": clip(agencies[0] if agencies else "Federal agency", 120),
                "date": closes,
                "url": doc["html_url"],
                "publisher": "Federal Register",
            }
            abstract = clip(doc.get("abstract"), 280)
            if abstract:
                item["abstract"] = abstract
            topic = topic_of(agencies)
            if topic:
                item["topic"] = topic
            items.append(item)
        url = page.get("next_page_url")
    if len(items) < MIN_COMMENTS:
        raise SystemExit(f"Only {len(items)} open comment periods read: refusing a thin file")
    items.sort(key=lambda i: (i["date"], i["id"]))
    return items


def latest_floor_week():
    page = fetch(FLOOR_PAGE).decode("utf-8", "replace")
    weeks = re.findall(r"billsthisweek/(\d{8})/\1\.xml", page)
    return max(weeks) if weeks else None


def floor_weeks_to_try(today):
    """This week's Monday, and next Monday from Friday on, newest first."""
    monday = today - dt.timedelta(days=today.weekday())
    weeks = [monday]
    if today.weekday() >= 4:
        weeks.insert(0, monday + dt.timedelta(days=7))
    return weeks


def floor_week_direct(start):
    """The week's own schedule file, asked for by name. None when not posted."""
    week = start.strftime("%Y%m%d")
    try:
        items = floor_items(fetch(FLOOR_FILE.format(week=week)), start, f"{FLOOR_PAGE}Default.aspx?date={start}")
    except (urllib.error.URLError, ET.ParseError, RuntimeError, TimeoutError):
        return None
    return items or None


def house_floor(today):
    week = latest_floor_week()
    if week:
        start = dt.date(int(week[:4]), int(week[4:6]), int(week[6:]))
        # The Clerk leaves the last schedule up through a recess. A schedule for
        # a week already over says nothing about what is being decided now.
        if today <= start + dt.timedelta(days=6):
            url = FLOOR_FILE.format(week=week)
            return floor_items(fetch(url), start, f"{FLOOR_PAGE}Default.aspx?date={start}")
        print(f"House floor: newest linked schedule is the week of {start}, over.")
    # The front page can lag the posted file (review R16 H17: on Sunday evening,
    # 29 November, it still linked 16 November while the 30 November week was
    # being posted). Ask for this week's file, and next week's from Friday on,
    # before saying none is listed.
    for start in floor_weeks_to_try(today):
        items = floor_week_direct(start)
        if items:
            print(f"House floor: read the week of {start} by name, {len(items)} items.")
            return items
    print("House floor: no current schedule found; none listed (the app says what its copy shows and links the House's page).")
    return []


def floor_items(xml_bytes, start, page_url):
    root = ET.fromstring(xml_bytes)
    items = []
    for category in root.iter("category"):
        for row in category.iter("floor-item"):
            if row.get("remove-date"):
                continue
            number = clean(row.findtext("legis-num"))
            text = clean(row.findtext("floor-text"))
            if not text:
                continue
            doc = row.find(".//file")
            link = (doc.get("doc-url") if doc is not None else "") or page_url
            link = link.replace("http://", "https://", 1)
            items.append({
                "id": f"floor-{row.get('id')}",
                "kind": "floor",
                "level": "federal",
                "title": clip(text, 240),
                "bill": number,
                "body": "House of Representatives",
                "date": start.isoformat(),
                "url": link,
                "publisher": "Office of the Majority Leader, docs.house.gov",
                "note": clip(category.get("type"), 120),
            })
    return items


def hearings(today, key):
    if not key:
        print("No CONGRESS_API_KEY: hearings not read.")
        return []
    end = today + dt.timedelta(days=HEARING_DAYS)
    items = []
    offset = 0
    seen_old = 0
    while True:
        query = urllib.parse.urlencode({"format": "json", "limit": 250, "offset": offset, "api_key": key})
        page = json.loads(fetch(f"{CONGRESS_API}/committee-meeting/{CONGRESS}?{query}"))
        rows = page.get("committeeMeetings", [])
        if not rows:
            break
        for row in rows:
            detail_query = urllib.parse.urlencode({"format": "json", "api_key": key})
            detail = json.loads(fetch(
                f"{CONGRESS_API}/committee-meeting/{CONGRESS}/{row['chamber'].lower()}/{row['eventId']}?{detail_query}"
            )).get("committeeMeeting", {})
            when = (detail.get("date") or "")[:10]
            if detail.get("meetingStatus") != "Scheduled" or not when:
                seen_old += 1
                continue
            if not today.isoformat() <= when <= end.isoformat():
                seen_old += 1
                continue
            seen_old = 0
            committees = [clean(c.get("name")) for c in detail.get("committees") or [] if c.get("name")]
            item = {
                "id": f"hearing-{row['eventId']}",
                "kind": "hearing",
                "level": "federal",
                "title": clip(detail.get("title") or detail.get("type") or "Committee meeting", 240),
                "body": clip(committees[0], 120) if committees else f"{row['chamber']} committee",
                "chamber": row["chamber"],
                "date": when,
                "url": f"https://www.congress.gov/event/{CONGRESS}th-Congress/{row['chamber'].lower()}-event/{row['eventId']}",
                "publisher": "Congress.gov",
            }
            if committees:
                item["committees"] = committees
            items.append(item)
        # The list is newest change first. 120 finished meetings in a row means
        # the walk has passed everything still scheduled.
        if seen_old >= 120:
            break
        offset += len(rows)
    items.sort(key=lambda i: (i["date"], i["id"]))
    return items


def local_agendas(today):
    items = []
    for place in LOCAL_AGENDAS:
        try:
            page = fetch(place["page"]).decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError) as err:
            # One city's site being down never costs the rest of the file.
            print(f"{place['government']}: not read ({err}).", file=sys.stderr)
            continue
        floor = today - dt.timedelta(days=AGENDA_BACK_DAYS)
        for url, name, month, day, year, at in AGENDA_LINK.findall(page):
            when = dt.date(int(year), int(month), int(day))
            if when < floor:
                continue
            items.append({
                "id": "agenda-" + re.sub(r"[^A-Za-z0-9]+", "", url.rsplit("/", 1)[-1])[-24:],
                "kind": "agenda",
                "level": "municipal",
                "scope": place["scope"],
                "title": clip(name, 160),
                "body": place["government"],
                "date": when.isoformat(),
                "time": at,
                "url": url,
                "page": place["page"],
                "publisher": place["publisher"],
            })
    items.sort(key=lambda i: (i["date"], i["id"]))
    return items


HEADER = '''/**
 * What is being decided now, as bundled with the app.
 *
 * Generated by scripts/build-decisions.py. Do not edit. Run: npm run build:decisions
 *
 * A floor, like every bundled list: lib/live.ts replaces it with the published
 * file when a newer one exists, and lib/decisions.ts drops anything whose date
 * has passed, so an old bundle shows less rather than showing something wrong.
 */
export type DecisionKind = "comment" | "floor" | "hearing" | "agenda";

export interface Decision {
  readonly id: string;
  readonly kind: DecisionKind;
  readonly level: "federal" | "municipal";
  /** OCD id, for a decision belonging to one government rather than the nation. */
  readonly scope?: string;
  /** The body's own wording. */
  readonly title: string;
  /** The body deciding it. */
  readonly body: string;
  /** Comment close, meeting day, or the Monday of a floor week. */
  readonly date: string;
  readonly time?: string;
  readonly url: string;
  /** The government's page this link was read from, where it differs. */
  readonly page?: string;
  readonly publisher: string;
  readonly abstract?: string;
  readonly bill?: string;
  readonly note?: string;
  readonly chamber?: string;
  readonly committees?: readonly string[];
  /** Filed by agency, never by reading the rule. Comment periods only. */
  readonly topic?: string;
}

'''


def write_bundle(path, retrieved, items):
    kept = []
    comments = 0
    for item in items:
        if item["kind"] == "comment":
            comments += 1
            if comments > BUNDLE_COMMENTS:
                continue
        kept.append(item)
    body = json.dumps(kept, indent=1, ensure_ascii=False)
    with open(path, "w", encoding="utf-8") as out:
        out.write(HEADER)
        out.write(f'export const DECISIONS_RETRIEVED_AT = "{retrieved}";\n\n')
        out.write(f"export const DECISIONS: readonly Decision[] = {body} as const;\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", help="write the published feed here, and leave the bundle alone")
    args = parser.parse_args()

    today = dt.date.today()
    key = os.environ.get("CONGRESS_API_KEY", "")
    comments = comment_periods(today)
    floor = house_floor(today)
    meetings = hearings(today, key)
    agendas = local_agendas(today)
    items = agendas + floor + meetings + comments
    print(f"{len(comments)} comment periods, {len(floor)} floor items, {len(meetings)} hearings, {len(agendas)} local agendas")

    if args.json:
        payload = {"version": 1, "retrievedAt": today.isoformat(), "items": items}
        with open(args.json, "w", encoding="utf-8") as out:
            json.dump(payload, out, ensure_ascii=False, separators=(",", ":"))
        return
    bundle = os.path.join(os.path.dirname(__file__), "..", "data", "us", "decisions.ts")
    write_bundle(bundle, today.isoformat(), items)


if __name__ == "__main__":
    main()
