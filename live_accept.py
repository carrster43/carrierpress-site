"""Acceptance rules copied from the live Who Serves web bundle.

The live script is /whoserves/app/_expo/static/js/web/index-7c69467f16112c2855241a3e95b42f2c.js.
These functions follow that bundle's acceptPayload and acceptStatewide checks.
`now` is passed in so a calendar test can pin the clock; the live app uses Date.now().
"""
from __future__ import annotations

import re
from datetime import datetime, timezone

SEAT_KEY = re.compile(r"^(sen:[a-z]{2}|rep:[a-z]{2}:[0-9a-z_]+|sld[ul]:[a-z]{2}:[0-9a-z_]+)$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
OFFICE_KEY = re.compile(r"^[a-z][a-z0-9_]*$")
TWO_DAYS_MS = 2 * 86_400_000


def _parse_day(stamp: str) -> float:
    # JavaScript Date.parse("YYYY-MM-DD") is midnight UTC.
    return datetime.strptime(stamp, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000


def accept_payload(raw, current_retrieved_at: str, bundled_seats: int, now: datetime):
    if not isinstance(raw, dict):
        return None
    if raw.get("version") != 1:
        return None
    retrieved = raw.get("retrievedAt")
    if not isinstance(retrieved, str) or not DATE.match(retrieved):
        return None
    if retrieved <= current_retrieved_at:
        return None
    if _parse_day(retrieved) > now.timestamp() * 1000 + TWO_DAYS_MS:
        return None
    senate = raw.get("senateListReadAt")
    if senate is not None and (not isinstance(senate, str) or not DATE.match(senate) or senate > retrieved):
        return None
    congress = raw.get("congress")
    if congress is not None and not (isinstance(congress, int) and not isinstance(congress, bool) and 100 <= congress < 200):
        return None
    seats = raw.get("seats")
    if not isinstance(seats, dict):
        return None
    entries = list(seats.items())
    if len(entries) < bundled_seats * 0.9:
        return None
    for key, holders in entries:
        if not SEAT_KEY.match(key) or not isinstance(holders, list):
            return None
        for holder in holders:
            if not isinstance(holder, dict):
                return None
            if "name" in holder and holder["name"] is not None and not isinstance(holder["name"], str):
                return None
            if not holder.get("name") and not holder.get("vacant"):
                return None
            contact = holder.get("contact") if isinstance(holder.get("contact"), dict) else {}
            for link in (holder.get("url"), holder.get("photo"), contact.get("form")):
                if link is not None and not (isinstance(link, str) and link.startswith("https://")):
                    return None
    return raw


def accept_statewide(raw, current_updated_at: str, known_keys: dict, now: datetime):
    if not isinstance(raw, dict):
        return None
    if raw.get("version") != 1:
        return None
    updated = raw.get("updatedAt")
    if not isinstance(updated, str) or not DATE.match(updated):
        return None
    if updated <= current_updated_at:
        return None
    if _parse_day(updated) > now.timestamp() * 1000 + TWO_DAYS_MS:
        return None
    states = raw.get("states")
    if not isinstance(states, dict):
        return None
    if len(states) < len(known_keys) * 0.9:
        return None
    for usps, rows in states.items():
        known = known_keys.get(usps)
        if not known:
            continue
        if not isinstance(rows, list):
            return None
        if not any((row or {}).get("key") == "governor" or (usps == "dc" and (row or {}).get("key") == "mayor") for row in rows):
            return None
        for row in rows:
            if not isinstance(row, dict) or not OFFICE_KEY.match(str(row.get("key") or "")) or row.get("key") not in known:
                return None
            holder = row.get("holder") if isinstance(row.get("holder"), dict) else {}
            if not isinstance(holder.get("name"), str) or not holder.get("name").strip():
                return None
            if not isinstance(row.get("sourcePublisher"), str) or not row.get("sourcePublisher"):
                return None
            verified = row.get("verifiedAt")
            if not isinstance(verified, str) or not DATE.match(verified) or verified > updated:
                return None
            for link in (row.get("sourceUrl"), holder.get("url"), holder.get("photo")):
                if link is not None and not (isinstance(link, str) and link.startswith("https://")):
                    return None
            if not row.get("sourceUrl"):
                return None
    vacant = raw.get("vacant")
    if vacant is not None:
        if not isinstance(vacant, dict):
            return None
        for usps, rows in vacant.items():
            known = known_keys.get(usps)
            if not known or not isinstance(rows, list):
                return None
            for row in rows:
                if not isinstance(row, dict) or row.get("key") not in known:
                    return None
                if any((held or {}).get("key") == row.get("key") for held in states.get(usps) or []):
                    return None
                since = row.get("since")
                if not isinstance(since, str) or not DATE.match(since):
                    return None
                note = row.get("note")
                if not isinstance(note, str) or not note.strip() or len(note) > 300:
                    return None
                if not isinstance(row.get("sourceUrl"), str) or not row["sourceUrl"].startswith("https://"):
                    return None
                if not isinstance(row.get("sourcePublisher"), str) or not row.get("sourcePublisher"):
                    return None
                verified = row.get("verifiedAt")
                if not isinstance(verified, str) or not DATE.match(verified) or verified > updated:
                    return None
    return raw
