#!/usr/bin/env python3
"""
Write a machine-readable list of every Who Serves seat this site publishes,
plus the extra seats the app bundles (county, Mississippi bodies, President).

    python3 make_seat_inventory.py

The published lookup files are the source of truth for Congress, the state
legislatures and statewide executives. County and other curated names live in
the private HomeRule repo; pass --homerule PATH to include them. Term end is
recorded only when a source file actually stores it.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
from collections import Counter

STATES = {
    "al": "Alabama", "ak": "Alaska", "az": "Arizona", "ar": "Arkansas", "ca": "California",
    "co": "Colorado", "ct": "Connecticut", "de": "Delaware", "fl": "Florida", "ga": "Georgia",
    "hi": "Hawaii", "id": "Idaho", "il": "Illinois", "in": "Indiana", "ia": "Iowa",
    "ks": "Kansas", "ky": "Kentucky", "la": "Louisiana", "me": "Maine", "md": "Maryland",
    "ma": "Massachusetts", "mi": "Michigan", "mn": "Minnesota", "ms": "Mississippi",
    "mo": "Missouri", "mt": "Montana", "ne": "Nebraska", "nv": "Nevada", "nh": "New Hampshire",
    "nj": "New Jersey", "nm": "New Mexico", "ny": "New York", "nc": "North Carolina",
    "nd": "North Dakota", "oh": "Ohio", "ok": "Oklahoma", "or": "Oregon", "pa": "Pennsylvania",
    "ri": "Rhode Island", "sc": "South Carolina", "sd": "South Dakota", "tn": "Tennessee",
    "tx": "Texas", "ut": "Utah", "vt": "Vermont", "va": "Virginia", "wa": "Washington",
    "wv": "West Virginia", "wi": "Wisconsin", "wy": "Wyoming",
    "dc": "District of Columbia", "pr": "Puerto Rico", "gu": "Guam", "as": "American Samoa",
    "mp": "Northern Mariana Islands", "vi": "U.S. Virgin Islands",
}

OFFICE_TYPE = {
    "sen": "us_senator",
    "rep": "us_representative",
    "sldu": "state_legislature_upper",
    "sldl": "state_legislature_lower",
}

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "whoserves" / "data"
OUT = DATA / "seat-inventory.json"


def place_name(code: str) -> str:
    return STATES.get(code, code)


def _extract_object(text: str, start: int) -> str:
    """Return the JSON object that begins at text[start] == '{'."""
    depth = 0
    in_str = False
    escape = False
    for i, ch in enumerate(text[start:], start):
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    raise ValueError("unclosed object")


def site_rows() -> tuple[list[dict], dict]:
    oh = json.loads((DATA / "officeholders.json").read_text(encoding="utf-8"))
    sw = json.loads((DATA / "statewide.json").read_text(encoding="utf-8"))
    rows: list[dict] = []

    for key, holders in oh["seats"].items():
        parts = key.split(":")
        kind, st = parts[0], parts[1]
        district = parts[2] if len(parts) > 2 else None
        office_type = OFFICE_TYPE[kind]
        if not holders:
            rows.append({
                "seat": key,
                "officeType": office_type,
                "state": st,
                "place": place_name(st),
                "district": district,
                "name": None,
                "party": None,
                "vacant": True,
                "termEnd": None,
                "since": None,
                "sourceFile": "whoserves/data/officeholders.json",
                "holderIndex": None,
            })
            continue
        for i, holder in enumerate(holders):
            rows.append({
                "seat": key,
                "officeType": office_type,
                "state": st,
                "place": place_name(st),
                "district": district,
                "name": holder.get("name"),
                "party": holder.get("party"),
                "vacant": bool(holder.get("vacant")) or not holder.get("name"),
                "termEnd": holder.get("termEnd") or holder.get("term_end"),
                "since": holder.get("since"),
                "sourceFile": "whoserves/data/officeholders.json",
                "holderIndex": i,
                "bio": holder.get("bio"),
            })

    for st, offices in sw["states"].items():
        for row in offices:
            holder = row.get("holder") or {}
            rows.append({
                "seat": "statewide:%s:%s" % (st, row.get("key")),
                "officeType": row.get("key"),
                "state": st,
                "place": place_name(st),
                "district": None,
                "name": holder.get("name"),
                "party": holder.get("party"),
                "vacant": False,
                "termEnd": holder.get("termEnd") or row.get("termEnd"),
                "since": holder.get("since"),
                "interim": bool(holder.get("interim")),
                "sourceFile": "whoserves/data/statewide.json",
                "sourceUrl": row.get("sourceUrl"),
                "verifiedAt": row.get("verifiedAt"),
            })

    for st, offices in (sw.get("vacant") or {}).items():
        for row in offices:
            rows.append({
                "seat": "statewide:%s:%s" % (st, row.get("key")),
                "officeType": row.get("key"),
                "state": st,
                "place": place_name(st),
                "district": None,
                "name": None,
                "party": None,
                "vacant": True,
                "termEnd": None,
                "since": row.get("since"),
                "sourceFile": "whoserves/data/statewide.json",
                "sourceUrl": row.get("sourceUrl"),
                "verifiedAt": row.get("verifiedAt"),
                "note": row.get("note"),
            })

    meta = {
        "officeholdersRetrievedAt": oh.get("retrievedAt"),
        "statewideUpdatedAt": sw.get("updatedAt"),
        "congress": oh.get("congress"),
    }
    return rows, meta


def homerule_rows(homerule: pathlib.Path) -> list[dict]:
    rows: list[dict] = []
    county_dir = homerule / "data" / "us" / "county"
    if county_dir.is_dir():
        for path in sorted(county_dir.glob("*.json")):
            payload = json.loads(path.read_text(encoding="utf-8"))
            st = payload.get("state") or path.stem
            rel = "HomeRule/data/us/county/%s" % path.name
            for county, seats in (payload.get("counties") or {}).items():
                for i, seat in enumerate(seats):
                    rows.append({
                        "seat": "county:%s:%s:%s" % (st, county, seat.get("key")),
                        "officeType": "county_%s" % seat.get("key"),
                        "state": st,
                        "place": "%s County, %s" % (county.replace("_", " ").title(), place_name(st)),
                        "district": seat.get("seat"),
                        "name": seat.get("name"),
                        "party": seat.get("party"),
                        "vacant": not seat.get("name"),
                        "termEnd": None,
                        "nextElection": seat.get("next_election") or seat.get("nextElection"),
                        "since": seat.get("since"),
                        "interim": bool(seat.get("interim")),
                        "sourceFile": rel,
                        "holderIndex": i,
                    })

    ms_path = homerule / "data" / "mississippi" / "county-officials.ts"
    if ms_path.is_file():
        text = ms_path.read_text(encoding="utf-8")
        start = text.find("export const MS_COUNTY_OFFICIALS")
        brace = text.find("{", start)
        data = json.loads(_extract_object(text, brace))
        rel = "HomeRule/data/mississippi/county-officials.ts"
        for county, offices in data.items():
            for key, seats in offices.items():
                for i, seat in enumerate(seats):
                    rows.append({
                        "seat": "county:ms:%s:%s" % (county, key),
                        "officeType": "county_%s" % key,
                        "state": "ms",
                        "place": "%s County, Mississippi" % county.replace("_", " ").title(),
                        "district": seat.get("seat"),
                        "name": seat.get("name"),
                        "party": None,
                        "vacant": not seat.get("name"),
                        "termEnd": None,
                        "since": None,
                        "sourceFile": rel,
                        "holderIndex": i,
                    })

    bodies = homerule / "data" / "mississippi" / "state-bodies.ts"
    if bodies.is_file():
        text = bodies.read_text(encoding="utf-8")
        rel = "HomeRule/data/mississippi/state-bodies.ts"
        for office, block in re.findall(
            r'\[`\$\{MS\}/([a-z_]+)`\]: seats\([^,]+, \[([\s\S]*?)\]\)',
            text,
        ):
            for i, match in enumerate(re.finditer(
                r'\["([^"]+)",\s*"([^"]+)"(?:,\s*\{([^}]*)\})?\]',
                block,
            )):
                extra = match.group(3) or ""
                since = re.search(r'since:\s*"([^"]+)"', extra)
                nxt = re.search(r'nextElection:\s*"([^"]+)"', extra)
                rows.append({
                    "seat": "ms:%s" % office,
                    "officeType": office,
                    "state": "ms",
                    "place": "Mississippi",
                    "district": match.group(2),
                    "name": match.group(1),
                    "party": None,
                    "vacant": False,
                    "termEnd": None,
                    "nextElection": nxt.group(1) if nxt else None,
                    "since": since.group(1) if since else None,
                    "interim": "interim: true" in extra,
                    "sourceFile": rel,
                    "holderIndex": i,
                })

    executive = homerule / "data" / "us" / "executive.ts"
    if executive.is_file():
        text = executive.read_text(encoding="utf-8")
        rel = "HomeRule/data/us/executive.ts"
        for office, name in (
            ("president", re.search(r'/president`\]: \[\s*\{\s*name: "([^"]+)"', text)),
            ("vice_president", re.search(r'/vice_president`\]: \[\s*\{\s*name: "([^"]+)"', text)),
        ):
            if not name:
                continue
            rows.append({
                "seat": "us:%s" % office,
                "officeType": office,
                "state": "us",
                "place": "United States",
                "district": None,
                "name": name.group(1),
                "party": None,
                "vacant": False,
                "termEnd": "2029-01-20",
                "since": "2025-01-20",
                "sourceFile": rel,
                "holderIndex": 0,
            })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--homerule", type=pathlib.Path, default=None)
    args = parser.parse_args()

    rows, meta = site_rows()
    extra = []
    if args.homerule:
        extra = homerule_rows(args.homerule)
        rows.extend(extra)

    rows.sort(key=lambda r: (
        r["officeType"], r["state"], r["seat"],
        r.get("holderIndex") if r.get("holderIndex") is not None else -1,
        r.get("name") or "",
    ))
    counts = Counter(r["officeType"] for r in rows)
    out = {
        "generatedFrom": meta,
        "note": (
            "Term end is null wherever the source files do not record it. "
            "Seat keys match Who Serves published data, or HomeRule curated "
            "records when those rows are included. nextElection is kept "
            "separate from termEnd."
        ),
        "includesHomeRule": bool(args.homerule),
        "countsByOfficeType": dict(sorted(counts.items())),
        "total": len(rows),
        "seats": rows,
    }
    OUT.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
    print("seat inventory: %d row(s) -> %s" % (len(rows), OUT.relative_to(ROOT)))
    if extra:
        print("homerule rows: %d" % len(extra))


if __name__ == "__main__":
    main()
